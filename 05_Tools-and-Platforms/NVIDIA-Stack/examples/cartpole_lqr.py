# LQR balancing of the Isaac Lab cart-pole (no learning) - compare with the RL task Isaac-Cartpole.
#
# Steps the script does (each one is a classic control step):
#   1. read the cart / pole masses from the simulator          (model parameters)
#   2. probe the sign convention of the pole joint              (tiny system identification)
#   3. linearize the cart-pole and solve the Riccati equation   (LQR gain K)
#   4. start with the pole tilted and apply u = -K x            (state feedback)
#   5. save the trajectory to outputs/cartpole_lqr.csv / .png
#
# Run (Ubuntu, Isaac Lab 3.0):
#   ./run_isaaclab.sh cartpole_lqr.py                      # LQR
#   ./run_isaaclab.sh cartpole_lqr.py --controller none    # no control: the pole falls
#   ./run_isaaclab.sh cartpole_lqr.py --q_theta 100 --r 0.1 # more aggressive gains
#
# NOTE: pole COM distance (--pole_com) is an approximation; LQR tolerates moderate model error.

"""Parse the command-line arguments first."""

import argparse

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description="LQR on the Isaac Lab cart-pole.")
parser.add_argument("--controller", choices=["lqr", "none"], default="lqr")
parser.add_argument("--init_angle", type=float, default=0.15, help="Initial pole angle [rad].")
parser.add_argument("--pole_com", type=float, default=0.5, help="Pole hinge-to-COM distance [m] (approx.).")
parser.add_argument("--q_x", type=float, default=1.0)
parser.add_argument("--q_theta", type=float, default=10.0)
parser.add_argument("--r", type=float, default=1.0)
parser.add_argument("--duration", type=float, default=6.0)
add_launcher_args(parser)
args_cli = parser.parse_args()

"""Rest everything follows."""

import csv
import os

import numpy as np
import torch
from scipy.linalg import solve_continuous_are

import isaaclab.sim as sim_utils
from isaaclab.assets import AssetBaseCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.utils import configclass, instantiate, replace

from isaaclab_assets.robots.cartpole import CARTPOLE_CFG  # isort: skip

CART_DAMPING = 10.0  # CARTPOLE_CFG sets damping=10 on the slider joint (viscous friction on the cart)


@configclass
class CartpoleSceneCfg(InteractiveSceneCfg):
    ground = AssetBaseCfg(prim_path="/World/defaultGroundPlane", spawn=sim_utils.GroundPlaneCfg())
    light = AssetBaseCfg(prim_path="/World/Light", spawn=sim_utils.DomeLightCfg(intensity=3000.0))
    robot = replace(CARTPOLE_CFG, prim_path="{ENV_REGEX_NS}/Robot")


def lqr_gain(M, m, l, b, q_x, q_th, r, g=9.81):
    # state x = [cart_pos, cart_vel, pole_angle, pole_ang_vel], pole_angle > 0 = leaning toward +x
    A = np.array([
        [0, 1, 0, 0],
        [0, -b / M, -m * g / M, 0],
        [0, 0, 0, 1],
        [0, b / (M * l), (M + m) * g / (M * l), 0],
    ])
    B = np.array([[0], [1 / M], [0], [-1 / (M * l)]])
    Q = np.diag([q_x, 1.0, q_th, 1.0])
    R = np.array([[r]])
    P = solve_continuous_are(A, B, Q, R)
    return np.linalg.solve(R, B.T @ P)  # (1, 4)


def main():
    sim_cfg = sim_utils.SimulationCfg(dt=0.005, device=args_cli.device)
    with launch_simulation(sim_cfg, args_cli):
        sim = sim_utils.SimulationContext(sim_cfg)
        sim.set_camera_view(eye=[0.0, 5.0, 2.5], target=[0.0, 0.0, 2.0])
        scene = instantiate(CartpoleSceneCfg(num_envs=1, env_spacing=4.0))
        sim.reset()
        robot = scene["robot"]
        dt = sim.get_physics_dt()
        cart_id = robot.find_joints("slider_to_cart")[0][0]
        pole_id = robot.find_joints("cart_to_pole")[0][0]

        # 1. model parameters from the simulator
        masses = robot.data.body_mass.torch[0].cpu().numpy()
        names = robot.body_names
        m_pole = float(sum(mm for n, mm in zip(names, masses) if "pole" in n.lower()))
        m_cart = float(sum(mm for n, mm in zip(names, masses) if "cart" in n.lower()))
        print(f"[INFO] bodies={names} masses={np.round(masses, 3)} -> cart={m_cart:.3f} kg, pole={m_pole:.3f} kg")

        def read_state():
            q = robot.data.joint_pos.torch[0]
            qd = robot.data.joint_vel.torch[0]
            return np.array([q[cart_id].item(), qd[cart_id].item(), q[pole_id].item(), qd[pole_id].item()])

        def apply_force(f):
            eff = torch.zeros_like(robot.data.joint_pos.torch)
            eff[0, cart_id] = f
            robot.set_joint_effort_target_index(target=eff)
            scene.write_data_to_sim()
            sim.step()
            scene.update(dt)

        # 2. sign probe: push the cart +x briefly; in our model the pole angle must decrease
        apply_force(0.0)
        th0 = read_state()[2]
        for _ in range(4):
            apply_force(20.0)
        sign = 1.0 if read_state()[2] < th0 else -1.0
        print(f"[INFO] pole angle sign convention: {'+' if sign > 0 else '-'}1")

        # 3. LQR gain
        K = lqr_gain(m_cart, m_pole, args_cli.pole_com, CART_DAMPING, args_cli.q_x, args_cli.q_theta, args_cli.r)
        print(f"[INFO] LQR K = {np.round(K, 2)}")

        # 4. reset with a tilted pole
        jp = robot.data.default_joint_pos.torch.clone()
        jp[0, pole_id] = sign * args_cli.init_angle
        robot.write_joint_position_to_sim_index(position=jp)
        robot.write_joint_velocity_to_sim_index(velocity=torch.zeros_like(jp))
        scene.reset()

        rows, t = [], 0.0
        while sim.is_running() and t < args_cli.duration:
            s = read_state()
            x = np.array([s[0], s[1], sign * s[2], sign * s[3]])
            u = float(-(K @ x)[0]) if args_cli.controller == "lqr" else 0.0
            u = float(np.clip(u, -400.0, 400.0))  # joint effort limit of the asset
            apply_force(u)
            t += dt
            rows.append([t, x[0], x[2], u])

        # 5. save
        out = os.environ.get("EXAMPLES_OUTDIR", "outputs")
        os.makedirs(out, exist_ok=True)
        with open(f"{out}/cartpole_lqr.csv", "w", newline="") as f:
            csv.writer(f).writerows([["time", "cart_pos", "pole_angle", "force"]] + rows)
        try:
            import matplotlib

            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            d = np.array(rows)
            fig, axs = plt.subplots(1, 3, figsize=(14, 3.6))
            axs[0].plot(d[:, 0], np.degrees(d[:, 2])); axs[0].set_title("pole angle [deg]")
            axs[1].plot(d[:, 0], d[:, 1]); axs[1].set_title("cart position [m]")
            axs[2].plot(d[:, 0], d[:, 3]); axs[2].set_title("force [N]")
            for a in axs:
                a.set_xlabel("time [s]"); a.grid(alpha=0.3)
            fig.suptitle(f"Isaac Lab cart-pole, controller={args_cli.controller}")
            fig.savefig(f"{out}/cartpole_lqr.png", dpi=110, bbox_inches="tight")
        except ImportError:
            print("[WARN] matplotlib not installed in the Isaac Lab env; CSV only.")
        print(f"[INFO] saved {out}/cartpole_lqr.csv")


if __name__ == "__main__":
    main()
