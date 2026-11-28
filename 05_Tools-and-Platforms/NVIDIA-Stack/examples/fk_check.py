# Forward kinematics check: our own DH-based FK of the Franka Panda vs. the pose Isaac Lab reports.
#
#   1. put the arm in random joint configurations
#   2. read panda_hand pose from the simulator (world frame) and convert it to the base frame
#   3. compute FK by hand with the official Franka DH table (Craig / modified DH convention)
#   4. compare position [mm] and orientation [deg]; also print quaternion (x,y,z,w) and Euler angles
#
# Run (Ubuntu, Isaac Lab 3.0):   ./run_isaaclab.sh fk_check.py --headless
# Expected: position error well below 1 mm, orientation error well below 0.1 deg.

"""Parse the command-line arguments first."""

import argparse

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description="Franka FK check.")
parser.add_argument("--num_samples", type=int, default=5)
add_launcher_args(parser)
args_cli = parser.parse_args()

"""Rest everything follows."""

import math

import torch

import isaaclab.sim as sim_utils
from isaaclab.assets import AssetBaseCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.utils import configclass, instantiate, replace
from isaaclab.utils.math import euler_xyz_from_quat, matrix_from_quat, subtract_frame_transforms

from isaaclab_assets.robots.franka import FRANKA_PANDA_HIGH_PD_CFG  # isort: skip

# Franka Panda DH parameters (modified DH, from the official Franka documentation)
#        a_{i-1}   d_i     alpha_{i-1}
DH = [
    (0.0, 0.333, 0.0),
    (0.0, 0.0, -math.pi / 2),
    (0.0, 0.316, math.pi / 2),
    (0.0825, 0.0, math.pi / 2),
    (-0.0825, 0.384, -math.pi / 2),
    (0.0, 0.0, math.pi / 2),
    (0.088, 0.0, math.pi / 2),
]
FLANGE_D = 0.107            # joint 7 -> flange (panda_link8)
HAND_YAW = -math.pi / 4     # panda_hand is the flange rotated -45 deg about z (same origin)
# joint limits [rad] for random sampling (slightly inside the real limits)
LOW = [-2.8, -1.7, -2.8, -3.0, -2.8, 0.0, -2.8]
HIGH = [2.8, 1.7, 2.8, -0.1, 2.8, 3.7, 2.8]


def mdh(a, d, alpha, theta):
    """Modified DH: T = RotX(alpha) * TransX(a) * RotZ(theta) * TransZ(d)."""
    ca, sa, ct, st = math.cos(alpha), math.sin(alpha), math.cos(theta), math.sin(theta)
    return torch.tensor([
        [ct, -st, 0.0, a],
        [st * ca, ct * ca, -sa, -d * sa],
        [st * sa, ct * sa, ca, d * ca],
        [0.0, 0.0, 0.0, 1.0],
    ], dtype=torch.float64)


def franka_fk(q):
    T = torch.eye(4, dtype=torch.float64)
    for (a, d, alpha), th in zip(DH, q):
        T = T @ mdh(a, d, alpha, float(th))
    T = T @ mdh(0.0, FLANGE_D, 0.0, 0.0)   # flange
    T = T @ mdh(0.0, 0.0, 0.0, HAND_YAW)   # hand frame
    return T


@configclass
class SceneCfg(InteractiveSceneCfg):
    ground = AssetBaseCfg(prim_path="/World/defaultGroundPlane", spawn=sim_utils.GroundPlaneCfg())
    light = AssetBaseCfg(prim_path="/World/Light", spawn=sim_utils.DomeLightCfg(intensity=3000.0))
    robot = replace(FRANKA_PANDA_HIGH_PD_CFG, prim_path="{ENV_REGEX_NS}/Robot")


def main():
    sim_cfg = sim_utils.SimulationCfg(dt=0.01, device=args_cli.device)
    with launch_simulation(sim_cfg, args_cli):
        sim = sim_utils.SimulationContext(sim_cfg)
        sim.set_camera_view([2.0, 2.0, 1.5], [0.0, 0.0, 0.4])
        scene_cfg = SceneCfg(num_envs=1, env_spacing=2.0)
        scene_cfg.robot.spawn.variants["Physics"] = "physx"
        scene = instantiate(scene_cfg)
        sim.reset()
        robot = scene["robot"]
        arm_ids, arm_names = robot.find_joints("panda_joint[1-7]")
        hand_id = robot.find_bodies("panda_hand")[0][0]
        print(f"[INFO] arm joints: {arm_names}")

        g = torch.Generator().manual_seed(0)
        for k in range(args_cli.num_samples):
            q_cmd = torch.tensor([lo + (hi - lo) * torch.rand(1, generator=g).item() for lo, hi in zip(LOW, HIGH)])
            jp = robot.data.default_joint_pos.torch.clone()
            jp[0, arm_ids] = q_cmd.to(jp.device)
            robot.write_joint_position_to_sim_index(position=jp)
            robot.write_joint_velocity_to_sim_index(velocity=torch.zeros_like(jp))
            robot.set_joint_position_target_index(target=jp)
            for _ in range(3):
                scene.write_data_to_sim()
                sim.step()
                scene.update(sim.get_physics_dt())

            # simulator: hand pose in world -> in robot base frame
            root = robot.data.root_pose_w.torch[0:1]
            hand = robot.data.body_pose_w.torch[0:1, hand_id]
            p_b, q_b = subtract_frame_transforms(root[:, :3], root[:, 3:7], hand[:, :3], hand[:, 3:7])
            R_sim = matrix_from_quat(q_b)[0].double().cpu()
            # our FK with the joint angles the simulator actually has
            q_meas = robot.data.joint_pos.torch[0, arm_ids].double().cpu()
            T = franka_fk(q_meas)
            dp = torch.linalg.norm(T[:3, 3] - p_b[0].double().cpu()).item() * 1000
            R_err = T[:3, :3].T @ R_sim
            ang = math.degrees(math.acos(max(-1.0, min(1.0, (torch.trace(R_err).item() - 1) / 2))))
            roll, pitch, yaw = euler_xyz_from_quat(q_b)
            print(f"--- sample {k}  q = {[round(v, 2) for v in q_meas.tolist()]}")
            print(f"  sim  pos  = {[round(v, 4) for v in p_b[0].tolist()]}  quat(xyzw) = {[round(v, 3) for v in q_b[0].tolist()]}")
            print(f"  sim  euler xyz [deg] = {[round(math.degrees(v.item()), 1) for v in (roll[0], pitch[0], yaw[0])]}")
            print(f"  ours pos  = {[round(v, 4) for v in T[:3, 3].tolist()]}")
            print(f"  error: position {dp:.3f} mm, orientation {ang:.4f} deg")


if __name__ == "__main__":
    main()
