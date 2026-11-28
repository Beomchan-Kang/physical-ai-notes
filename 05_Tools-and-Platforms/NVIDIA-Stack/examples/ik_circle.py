# Differential IK: the Franka end-effector draws a circle while keeping the gripper pointing down.
# Logs target vs. actual position and the manipulability w = sqrt(det(J J^T)) along the path.
#
# Based on scripts/tutorials/05_controllers/run_diff_ik.py (Isaac Lab release/3.0.0, BSD-3-Clause).
#
# Run (Ubuntu, Isaac Lab 3.0):
#   ./run_isaaclab.sh ik_circle.py                          # radius 0.15 m: easy, small error
#   ./run_isaaclab.sh ik_circle.py --radius 0.45            # reaches the workspace edge: error + low manipulability
#   ./run_isaaclab.sh ik_circle.py --ik_method pinv         # compare with pseudo-inverse
# Output: outputs/ik_circle_<method>_r<radius>.csv / .png

"""Parse the command-line arguments first."""

import argparse

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description="Differential IK circle tracking.")
parser.add_argument("--radius", type=float, default=0.15)
parser.add_argument("--center", type=float, nargs=3, default=[0.5, 0.0, 0.4])
parser.add_argument("--period", type=float, default=4.0, help="Seconds per circle.")
parser.add_argument("--laps", type=int, default=2)
parser.add_argument("--ik_method", choices=["dls", "pinv", "svd", "trans"], default="dls")
add_launcher_args(parser)
args_cli = parser.parse_args()

"""Rest everything follows."""

import csv
import math
import os

import torch

import isaaclab.sim as sim_utils
from isaaclab.assets import AssetBaseCfg
from isaaclab.controllers import DifferentialIKController, DifferentialIKControllerCfg
from isaaclab.managers import SceneEntityCfg
from isaaclab.markers import VisualizationMarkers
from isaaclab.markers.config import FRAME_MARKER_CFG
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.utils import clone, configclass, instantiate, replace
from isaaclab.utils.math import subtract_frame_transforms

from isaaclab_assets.robots.franka import FRANKA_PANDA_HIGH_PD_CFG  # isort: skip

DOWN = [1.0, 0.0, 0.0, 0.0]  # quaternion (x, y, z, w): 180 deg about x -> gripper points down


@configclass
class SceneCfg(InteractiveSceneCfg):
    ground = AssetBaseCfg(prim_path="/World/defaultGroundPlane", spawn=sim_utils.GroundPlaneCfg())
    light = AssetBaseCfg(prim_path="/World/Light", spawn=sim_utils.DomeLightCfg(intensity=3000.0))
    robot = replace(FRANKA_PANDA_HIGH_PD_CFG, prim_path="{ENV_REGEX_NS}/Robot")


def main():
    sim_cfg = sim_utils.SimulationCfg(dt=0.01, device=args_cli.device)
    with launch_simulation(sim_cfg, args_cli):
        sim = sim_utils.SimulationContext(sim_cfg)
        sim.set_camera_view([1.8, 1.8, 1.4], [0.4, 0.0, 0.4])
        scene_cfg = SceneCfg(num_envs=1, env_spacing=2.0)
        scene_cfg.robot.spawn.variants["Physics"] = "physx"
        scene = instantiate(scene_cfg)
        sim.reset()
        robot = scene["robot"]

        ik = DifferentialIKController(
            DifferentialIKControllerCfg(command_type="pose", use_relative_mode=False, ik_method=args_cli.ik_method),
            num_envs=1, device=sim.device,
        )
        marker_cfg = clone(FRAME_MARKER_CFG)
        marker_cfg.markers["frame"].scale = (0.08, 0.08, 0.08)
        goal_marker = VisualizationMarkers(replace(marker_cfg, prim_path="/Visuals/ee_goal"))

        ent = SceneEntityCfg("robot", joint_names=["panda_joint.*"], body_names=["panda_hand"])
        ent.resolve(scene)
        ee_jac_idx = ent.body_ids[0] - 1 if robot.is_fixed_base else ent.body_ids[0]
        jac_joint_ids = [j + robot.num_base_dofs for j in ent.joint_ids]

        cx, cy, cz = args_cli.center
        r, T = args_cli.radius, args_cli.period
        dt = sim.get_physics_dt()
        rows, t = [], 0.0
        while sim.is_running() and t < args_cli.laps * T:
            # 1. desired pose on the circle (in the robot base frame)
            a = 2 * math.pi * t / T
            cmd = torch.tensor([[cx + r * math.cos(a), cy + r * math.sin(a), cz] + DOWN], device=sim.device)
            ik.set_command(cmd)
            # 2. current state from the simulator
            jac = robot.data.body_link_jacobian_w.torch[:, ee_jac_idx, :, jac_joint_ids]
            ee_w = robot.data.body_pose_w.torch[:, ent.body_ids[0]]
            root_w = robot.data.root_pose_w.torch
            ee_pos_b, ee_quat_b = subtract_frame_transforms(root_w[:, :3], root_w[:, 3:7], ee_w[:, :3], ee_w[:, 3:7])
            q = robot.data.joint_pos.torch[:, ent.joint_ids]
            # 3. IK step: joint position targets
            q_des = ik.compute(ee_pos_b, ee_quat_b, jac, q)
            robot.set_joint_position_target_index(target=q_des, joint_ids=ent.joint_ids)
            scene.write_data_to_sim()
            sim.step()
            scene.update(dt)
            t += dt
            goal_marker.visualize(cmd[:, :3] + scene.env_origins, cmd[:, 3:7])

            Jp = jac[0, :3].double()
            w = torch.sqrt(torch.clamp(torch.det(Jp @ Jp.T), min=0.0)).item()
            err = torch.linalg.norm(cmd[0, :3] - ee_pos_b[0]).item()
            rows.append([t, *cmd[0, :3].tolist(), *ee_pos_b[0].tolist(), err, w])

        out = os.environ.get("EXAMPLES_OUTDIR", "outputs")
        os.makedirs(out, exist_ok=True)
        tag = f"{args_cli.ik_method}_r{args_cli.radius:.2f}"
        with open(f"{out}/ik_circle_{tag}.csv", "w", newline="") as f:
            csv.writer(f).writerows([["t", "x_des", "y_des", "z_des", "x", "y", "z", "err", "manipulability"]] + rows)
        d = torch.tensor(rows)
        start = int(T / dt) if args_cli.laps > 1 else 0  # skip the first lap (start-up transient)
        print(f"[INFO] mean error {d[start:, 7].mean():.4f} m, "
              f"min manipulability {d[:, 8].min():.4f}")
        try:
            import matplotlib

            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            fig, axs = plt.subplots(1, 3, figsize=(15, 4.2))
            axs[0].plot(d[:, 1], d[:, 2], "k--", label="target")
            axs[0].plot(d[:, 4], d[:, 5], label="end-effector")
            axs[0].set(aspect="equal", xlabel="x [m]", ylabel="y [m]", title="Path (top view, base frame)")
            axs[0].legend()
            axs[1].plot(d[:, 0], d[:, 7] * 1000)
            axs[1].set(xlabel="time [s]", ylabel="error [mm]", title="Tracking error")
            axs[2].plot(d[:, 0], d[:, 8])
            axs[2].set(xlabel="time [s]", ylabel="sqrt(det(J J^T))", title="Manipulability (position Jacobian)")
            for a_ in axs:
                a_.grid(alpha=0.3)
            fig.suptitle(f"Differential IK ({args_cli.ik_method}), radius {args_cli.radius} m")
            fig.savefig(f"{out}/ik_circle_{tag}.png", dpi=110, bbox_inches="tight")
        except ImportError:
            print("[WARN] matplotlib not available; CSV only.")


if __name__ == "__main__":
    main()
