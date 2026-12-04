# Robot anatomy inspector: put three robot types side by side and print their "anatomy"
# (mechanism / actuation) the way 02_Robotics-Core/Robot-Anatomy describes it.
#
#   - Franka Panda   : fixed-base 7-axis arm + gripper
#   - ANYmal-D / Go2 : floating-base quadruped (12 joints)
#   - Unitree G1     : floating-base humanoid
#
# For each robot it prints:
#   1. mechanism  : fixed / floating base, number of bodies (links) and joints, joint limits, total mass
#   2. actuation  : actuator groups (Isaac Lab actuator model class, joints, Kp, Kd, effort / velocity limit)
#   3. load test  : after standing / holding for --hold_time seconds under gravity,
#                   |applied torque| / effort limit per joint  -> "which joint works hardest?"
#                   and the mechanical power sum(|tau * qd|) [W]
#
# Run (Ubuntu, Isaac Lab 3.0):   ./run_isaaclab.sh robot_anatomy_inspect.py            (GUI)
#                                ./run_isaaclab.sh robot_anatomy_inspect.py --headless
#                                ./run_isaaclab.sh robot_anatomy_inspect.py --quadruped go2 --hand_mass_kg 3.0
#                                ./run_isaaclab.sh robot_anatomy_inspect.py --keep_open     (keep the GUI running)
# Output: terminal tables + outputs/robot_anatomy_<robot>.csv

"""Parse the command-line arguments first."""

import argparse

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description="Print the anatomy (mechanism / actuation / load) of three robot types.")
parser.add_argument("--quadruped", choices=["anymal", "go2"], default="anymal", help="Which quadruped to load.")
parser.add_argument("--hold_time", type=float, default=1.0, help="Seconds to simulate before the load test.")
parser.add_argument("--hand_mass_kg", type=float, default=None,
                    help="Optional: set the Franka hand mass [kg] to emulate a payload (PhysX backend only).")
parser.add_argument("--keep_open", action="store_true", help="Keep simulating after the report (explore the GUI).")
add_launcher_args(parser)
args_cli = parser.parse_args()

"""Rest everything follows."""

import csv
import math
import os

import torch

import isaaclab.sim as sim_utils
from isaaclab.assets import AssetBaseCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.utils import clone, configclass, instantiate

from isaaclab_assets.robots.franka import FRANKA_PANDA_CFG  # isort: skip
from isaaclab_assets.robots.unitree import G1_MINIMAL_CFG, UNITREE_GO2_CFG  # isort: skip

if args_cli.quadruped == "anymal":
    from isaaclab_assets.robots.anymal import ANYMAL_D_CFG as QUAD_CFG  # isort: skip
else:
    QUAD_CFG = UNITREE_GO2_CFG


def placed(cfg, name: str, x: float):
    """Copy a robot config, give it its own prim path and place it along the x axis."""
    cfg = clone(cfg)
    cfg.prim_path = "{ENV_REGEX_NS}/" + name
    pos = list(cfg.init_state.pos)
    cfg.init_state.pos = (x, 0.0, pos[2])
    return cfg


@configclass
class AnatomySceneCfg(InteractiveSceneCfg):
    ground = AssetBaseCfg(prim_path="/World/defaultGroundPlane", spawn=sim_utils.GroundPlaneCfg())
    light = AssetBaseCfg(prim_path="/World/Light", spawn=sim_utils.DomeLightCfg(intensity=3000.0))
    franka = placed(FRANKA_PANDA_CFG, "Franka", -2.0)
    quadruped = placed(QUAD_CFG, "Quadruped", 0.0)
    humanoid = placed(G1_MINIMAL_CFG, "Humanoid", 2.0)


def T(x):
    """Isaac Lab 3.0 data buffers expose .torch; older ones are plain tensors."""
    return x.torch if hasattr(x, "torch") else x


def total_mass(robot):
    for getter in (lambda: T(robot.data.default_mass), lambda: robot.root_physx_view.get_masses()):
        try:
            return float(getter()[0].sum())
        except Exception:
            continue
    return float("nan")


def as_list(v, n):
    """Actuator gains/limits can be floats, dicts or tensors -> list of n floats (or None)."""
    try:
        v = T(v)
        if torch.is_tensor(v):
            v = v.flatten().tolist()
            return v[:n] if len(v) >= n else v + [v[-1]] * (n - len(v))
        if isinstance(v, (int, float)):
            return [float(v)] * n
    except Exception:
        pass
    return [None] * n


def fmt(v, nd=1):
    return "-" if v is None or (isinstance(v, float) and math.isnan(v)) else f"{v:.{nd}f}"


def print_mechanism(name, robot):
    print(f"\n==================== {name} ====================")
    print("[1] MECHANISM")
    print(f"  base        : {'FIXED (bolted to the world)' if robot.is_fixed_base else 'FLOATING (6 free DoF, no motor)'}")
    print(f"  bodies/links: {robot.num_bodies}   joints (actuated DoF): {robot.num_joints}")
    print(f"  total mass  : {fmt(total_mass(robot))} kg")
    lim = T(robot.data.joint_pos_limits)[0].cpu()
    print("  joint                         lower[deg]  upper[deg]")
    for j, jn in enumerate(robot.joint_names):
        print(f"  {jn:<28}  {math.degrees(lim[j, 0]):9.1f}  {math.degrees(lim[j, 1]):9.1f}")


def print_actuation(robot):
    print("[2] ACTUATION  (Isaac Lab actuator model per joint group)")
    print("  group            model                    #joints   Kp[Nm/rad]  Kd[Nm s/rad]  effort[Nm]  vel[rad/s]")
    limits = {}
    for gname, act in robot.actuators.items():
        n = len(act.joint_names)
        kp, kd = as_list(act.stiffness, n), as_list(act.damping, n)
        eff, vel = as_list(act.effort_limit, n), as_list(act.velocity_limit, n)
        model = type(act).__name__
        print(f"  {gname:<16} {model:<24} {n:>6}   {fmt(kp[0]):>10}  {fmt(kd[0]):>12}  {fmt(eff[0]):>10}  {fmt(vel[0]):>10}")
        for jn, e in zip(act.joint_names, eff):
            limits[jn] = e
    return limits


def load_test(name, robot, limits, dt):
    tau = T(robot.data.applied_torque)[0].cpu()
    qd = T(robot.data.joint_vel)[0].cpu()
    power = float((tau * qd).abs().sum())
    base_z = float(T(robot.data.root_pose_w)[0, 2])
    print(f"[3] LOAD TEST after {args_cli.hold_time:.1f} s under gravity   base height = {base_z:.2f} m")
    rows = []
    for j, jn in enumerate(robot.joint_names):
        lim = limits.get(jn)
        ratio = abs(float(tau[j])) / lim if lim else None
        rows.append((jn, float(tau[j]), lim, ratio))
    rows_sorted = sorted(rows, key=lambda r: -(r[3] or 0.0))
    print("  hardest-working joints      |tau|[Nm]  limit[Nm]  usage")
    for jn, t, lim, ratio in rows_sorted[:6]:
        bar = "#" * int(round((ratio or 0) * 20))
        print(f"  {jn:<26} {abs(t):9.2f}  {fmt(lim):>9}  {fmt(None if ratio is None else ratio * 100, 0):>4}% {bar}")
    print(f"  mechanical power sum|tau*qd| = {power:.1f} W  (lower bound of motor electrical power)")
    out = os.environ.get("EXAMPLES_OUTDIR", "outputs")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, f"robot_anatomy_{name.lower()}.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["joint", "applied_torque_Nm", "effort_limit_Nm", "usage_ratio"])
        w.writerows(rows)
    print(f"  saved {path}")


def set_hand_mass(robot, kg):
    try:
        ids, _ = robot.find_bodies("panda_hand")
        masses = robot.root_physx_view.get_masses()
        masses[:, ids[0]] = kg
        robot.root_physx_view.set_masses(masses, torch.arange(masses.shape[0]))
        print(f"[INFO] panda_hand mass set to {kg} kg (payload emulation)")
    except Exception as e:  # e.g. a non-PhysX backend
        print(f"[WARN] could not change the hand mass on this backend: {e}")


def main():
    sim_cfg = sim_utils.SimulationCfg(dt=0.005, device=args_cli.device)
    with launch_simulation(sim_cfg, args_cli):
        sim = sim_utils.SimulationContext(sim_cfg)
        sim.set_camera_view([0.0, -5.5, 2.5], [0.0, 0.0, 0.6])
        scene_cfg = AnatomySceneCfg(num_envs=1, env_spacing=8.0)
        variants = getattr(scene_cfg.franka.spawn, "variants", None)
        if isinstance(variants, dict) and "Physics" in variants:
            variants["Physics"] = "physx"  # same as fk_check.py (Franka asset ships physics variants)
        scene = instantiate(scene_cfg)
        sim.reset()

        robots = {"Franka": scene["franka"], "Quadruped": scene["quadruped"], "Humanoid": scene["humanoid"]}
        if args_cli.hand_mass_kg is not None:
            set_hand_mass(robots["Franka"], args_cli.hand_mass_kg)

        # Franka: stretch the arm forward (near-horizontal) = worst case for the shoulder (joint 2)
        franka = robots["Franka"]
        arm_ids, _ = franka.find_joints("panda_joint[1-7]")
        stretch = torch.tensor([0.0, 1.3, 0.0, -0.3, 0.0, 1.6, 0.785], device=franka.device)

        targets = {}
        for name, r in robots.items():
            q = T(r.data.default_joint_pos).clone()
            if name == "Franka":
                q[0, arm_ids] = stretch
            r.write_joint_position_to_sim_index(position=q)
            r.write_joint_velocity_to_sim_index(velocity=torch.zeros_like(q))
            targets[name] = q

        limits = {}
        for name, r in robots.items():
            print_mechanism(name, r)
            limits[name] = print_actuation(r)

        t, dt = 0.0, sim.get_physics_dt()
        while sim.is_running() and t < args_cli.hold_time:
            for name, r in robots.items():
                r.set_joint_position_target_index(target=targets[name])
            scene.write_data_to_sim()
            sim.step()
            scene.update(dt)
            t += dt

        print("\n#################### LOAD TEST ####################")
        for name, r in robots.items():
            print(f"\n---- {name} ----")
            load_test(name, r, limits[name], dt)

        # --keep_open: keep the GUI running so you can explore the Stage tree (Ctrl+C to quit)
        while sim.is_running() and args_cli.keep_open:
            for name, r in robots.items():
                r.set_joint_position_target_index(target=targets[name])
            scene.write_data_to_sim()
            sim.step()
            scene.update(dt)


if __name__ == "__main__":
    main()
