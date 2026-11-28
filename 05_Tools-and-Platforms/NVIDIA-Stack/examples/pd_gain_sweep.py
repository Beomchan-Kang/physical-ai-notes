# PD gain sweep on a real robot model: three Franka arms with different joint stiffness/damping
# receive the same step command on panda_joint4. The joint trajectories are saved to CSV + PNG.
#
# This is how "PID/PD control" shows up in Isaac Lab: the ImplicitActuator is a PD controller
#   tau = Kp * (q_target - q) + Kd * (qd_target - qd)
# solved inside the physics engine. Kp = stiffness, Kd = damping.
#
# Run (Ubuntu, Isaac Lab 3.0):   ./run_isaaclab.sh pd_gain_sweep.py            (add --headless over SSH)
# Output: outputs/pd_gain_sweep.csv, outputs/pd_gain_sweep.png

"""Parse the command-line arguments first."""

import argparse

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description="PD gain sweep on Franka joint 4.")
parser.add_argument("--duration", type=float, default=3.0, help="Simulated seconds.")
parser.add_argument("--step_size", type=float, default=0.5, help="Step size of the joint command [rad].")
add_launcher_args(parser)
args_cli = parser.parse_args()

"""Rest everything follows."""

import csv
import os

import torch

import isaaclab.sim as sim_utils
from isaaclab.assets import AssetBaseCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.utils import clone, configclass, instantiate

from isaaclab_assets.robots.franka import FRANKA_PANDA_CFG  # isort: skip

# (name, stiffness Kp [N m/rad], damping Kd [N m s/rad])
GAINS = [("low", 50.0, 5.0), ("medium", 400.0, 40.0), ("high_underdamped", 1500.0, 10.0)]


def franka_with_gains(name: str, kp: float, kd: float, y: float):
    cfg = clone(FRANKA_PANDA_CFG)
    cfg.prim_path = f"/World/Franka_{name}"
    cfg.init_state.pos = (0.0, y, 0.0)
    cfg.spawn.rigid_props.disable_gravity = True  # isolate the PD behaviour from gravity
    cfg.actuators["panda_arm"].stiffness = kp
    cfg.actuators["panda_arm"].damping = kd
    return cfg


@configclass
class GainSweepSceneCfg(InteractiveSceneCfg):
    ground = AssetBaseCfg(prim_path="/World/defaultGroundPlane", spawn=sim_utils.GroundPlaneCfg())
    light = AssetBaseCfg(prim_path="/World/Light", spawn=sim_utils.DomeLightCfg(intensity=3000.0))
    robot_low = franka_with_gains(*GAINS[0], y=-1.0)
    robot_medium = franka_with_gains(*GAINS[1], y=0.0)
    robot_high_underdamped = franka_with_gains(*GAINS[2], y=1.0)


def main():
    sim_cfg = sim_utils.SimulationCfg(dt=0.005, device=args_cli.device)
    with launch_simulation(sim_cfg, args_cli):
        sim = sim_utils.SimulationContext(sim_cfg)
        sim.set_camera_view(eye=[2.5, 0.0, 1.8], target=[0.0, 0.0, 0.5])
        scene = instantiate(GainSweepSceneCfg(num_envs=1, env_spacing=3.0))
        sim.reset()

        robots = {name: scene[f"robot_{name}"] for name, _, _ in GAINS}
        j4 = {}
        targets = {}
        for name, r in robots.items():
            ids, _ = r.find_joints("panda_joint4")
            j4[name] = ids[0]
            targets[name] = r.data.default_joint_pos.torch.clone()

        rows = []
        t, dt = 0.0, sim.get_physics_dt()
        while sim.is_running() and t < args_cli.duration:
            for name, r in robots.items():
                tgt = targets[name].clone()
                if t >= 0.5:  # step command at t = 0.5 s
                    tgt[:, j4[name]] += args_cli.step_size
                r.set_joint_position_target_index(target=tgt)
            scene.write_data_to_sim()
            sim.step()
            scene.update(dt)
            t += dt
            row = [round(t, 4)]
            for name, r in robots.items():
                row.append(float(r.data.joint_pos.torch[0, j4[name]] - targets[name][0, j4[name]]))
            rows.append(row)

        out = os.environ.get("EXAMPLES_OUTDIR", "outputs")
        os.makedirs(out, exist_ok=True)
        with open(f"{out}/pd_gain_sweep.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["time"] + [f"{n}(Kp={kp},Kd={kd})" for n, kp, kd in GAINS])
            w.writerows(rows)
        try:
            import matplotlib

            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            data = torch.tensor(rows)
            fig, ax = plt.subplots(figsize=(8, 4))
            for i, (n, kp, kd) in enumerate(GAINS):
                ax.plot(data[:, 0], data[:, i + 1], label=f"{n}: Kp={kp}, Kd={kd}")
            ax.axhline(args_cli.step_size, ls="--", c="k", lw=1)
            ax.set(xlabel="time [s]", ylabel="panda_joint4 change [rad]", title="Franka joint 4 step response (Isaac Lab)")
            ax.legend()
            fig.savefig(f"{out}/pd_gain_sweep.png", dpi=110, bbox_inches="tight")
        except ImportError:
            print("[WARN] matplotlib not available in the Isaac Lab env; CSV only.")
        print(f"[INFO] saved {out}/pd_gain_sweep.csv")


if __name__ == "__main__":
    main()
