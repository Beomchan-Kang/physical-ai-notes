# Logistics AMR sensor demo in Isaac Lab 3.0 (no RTX rendering needed for the sensors).
#
# A box-shaped AMR drives along a warehouse aisle between shelves and a pallet. Attached sensors:
#   * front_lidar   : 2D safety-LiDAR-like ray caster, 270 deg, 0.5 deg, mounted 0.2 m high
#   * depth_cam     : 3D depth camera (ray-cast, 160x120, ~86 deg HFOV, max 4 m) looking forward
#   * imu           : IMU on the AMR body
# A simple safety-field logic slows down / stops the AMR from the LiDAR ranges (protective / warning field).
#
# Run (Ubuntu):   ./run_isaaclab.sh amr_sensors.py          (add --headless over SSH)
# Output: outputs/amr_scan_XXXX.png (polar plot of the LiDAR scan + depth image), printed speeds/fields.

"""Parse the command-line arguments first."""

import argparse

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description="Logistics AMR sensor demo.")
parser.add_argument("--speed", type=float, default=1.0, help="Cruise speed [m/s].")
parser.add_argument("--duration", type=float, default=12.0, help="Simulated seconds.")
add_launcher_args(parser)
args_cli = parser.parse_args()

"""Rest everything follows."""

import math
import os

import torch

import isaaclab.sim as sim_utils
from isaaclab.assets import AssetBaseCfg, RigidObjectCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.sensors import ImuCfg, MultiMeshRayCasterCameraCfg, MultiMeshRayCasterCfg, patterns
from isaaclab.utils import configclass, instantiate

GREY = sim_utils.PreviewSurfaceCfg(diffuse_color=(0.5, 0.5, 0.5))
OBSTACLES = ["/World/Shelf.*", "/World/Pallet", "/World/Wall.*"]


def static_box(path, size, pos, color=GREY):
    return AssetBaseCfg(
        prim_path=path,
        spawn=sim_utils.CuboidCfg(size=size, visual_material=color, collision_props=sim_utils.UsdPhysicsCollisionCfg()),
        init_state=AssetBaseCfg.InitialStateCfg(pos=pos),
    )


@configclass
class WarehouseSceneCfg(InteractiveSceneCfg):
    ground = AssetBaseCfg(prim_path="/World/defaultGroundPlane", spawn=sim_utils.GroundPlaneCfg())
    light = AssetBaseCfg(prim_path="/World/Light", spawn=sim_utils.DomeLightCfg(intensity=3000.0))
    # two shelf rows forming an aisle along +x (aisle width 2.4 m)
    shelf_l1 = static_box("/World/Shelf_L1", (4.0, 1.0, 2.0), (4.0, 1.7, 1.0))
    shelf_l2 = static_box("/World/Shelf_L2", (4.0, 1.0, 2.0), (9.0, 1.7, 1.0))
    shelf_r1 = static_box("/World/Shelf_R1", (4.0, 1.0, 2.0), (4.0, -1.7, 1.0))
    shelf_r2 = static_box("/World/Shelf_R2", (4.0, 1.0, 2.0), (9.0, -1.7, 1.0))
    wall_end = static_box("/World/Wall_End", (0.2, 6.0, 2.0), (13.0, 0.0, 1.0))
    pallet = static_box("/World/Pallet", (1.2, 0.8, 0.15), (7.5, 0.3, 0.075),
                        sim_utils.PreviewSurfaceCfg(diffuse_color=(0.6, 0.4, 0.2)))

    amr = RigidObjectCfg(
        prim_path="/World/AMR",
        spawn=sim_utils.CuboidCfg(
            size=(1.2, 0.8, 0.35),
            rigid_props=sim_utils.UsdPhysicsRigidBodyCfg(),
            mass_props=sim_utils.MassCfg(mass=150.0),
            collision_props=sim_utils.UsdPhysicsCollisionCfg(),
            visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(0.1, 0.1, 0.1)),
        ),
        init_state=RigidObjectCfg.InitialStateCfg(pos=(0.0, 0.0, 0.2)),
    )

    front_lidar = MultiMeshRayCasterCfg(
        prim_path="/World/AMR",
        update_period=1.0 / 25.0,  # 25 Hz, typical safety scanner
        offset=MultiMeshRayCasterCfg.OffsetCfg(pos=(0.6, 0.0, 0.0)),  # front bumper, 0.2 m above floor
        ray_alignment="base",
        pattern_cfg=patterns.LidarPatternCfg(
            channels=1, vertical_fov_range=(0.0, 0.0), horizontal_fov_range=(-135.0, 135.0), horizontal_res=0.5
        ),
        max_distance=20.0,
        debug_vis=True,
        mesh_prim_paths=OBSTACLES,
    )
    depth_cam = MultiMeshRayCasterCameraCfg(
        prim_path="/World/AMR",
        update_period=0.1,
        offset=MultiMeshRayCasterCameraCfg.OffsetCfg(pos=(0.6, 0.0, 0.2), rot=(0.0, 0.0, 0.0, 1.0), convention="world"),
        data_types=["distance_to_image_plane"],
        pattern_cfg=patterns.PinholeCameraPatternCfg(focal_length=1.93, horizontal_aperture=3.68, width=160, height=120),
        max_distance=4.0,
        depth_clipping_behavior="max",
        mesh_prim_paths=OBSTACLES + ["/World/defaultGroundPlane"],
    )
    imu = ImuCfg(prim_path="/World/AMR")


def safety_speed(ranges: torch.Tensor, angles: torch.Tensor, v_cmd: float) -> tuple[float, str]:
    """Protective / warning field check in front of the AMR (rectangle 1.0 m wide)."""
    stop = v_cmd * 0.3 + v_cmd**2 / (2 * 1.0) + 0.2  # t_resp=0.3 s, a_brake=1 m/s^2, margin 0.2 m
    warn = stop + 1.5
    x = ranges * torch.cos(angles)
    y = ranges * torch.sin(angles)
    in_lane = (x > 0) & (y.abs() < 0.5) & torch.isfinite(ranges)
    if in_lane.any():
        d = x[in_lane].min().item()
        if d < stop:
            return 0.0, f"PROTECTIVE (obstacle {d:.2f} m < {stop:.2f} m) -> STOP"
        if d < warn:
            return 0.3, f"WARNING (obstacle {d:.2f} m) -> slow 0.3 m/s"
    return v_cmd, "clear"


def save_plot(step, ranges, angles, depth):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out = os.environ.get("EXAMPLES_OUTDIR", "outputs")
    os.makedirs(out, exist_ok=True)
    fig = plt.figure(figsize=(11, 4.5))
    ax1 = fig.add_subplot(1, 2, 1, projection="polar")
    r = ranges.cpu().numpy()
    ax1.scatter(angles.cpu().numpy(), r, s=3)
    ax1.set_theta_zero_location("N")
    ax1.set_rmax(8)
    ax1.set_title("2D LiDAR scan (front = up)")
    ax2 = fig.add_subplot(1, 2, 2)
    im = ax2.imshow(depth.cpu().numpy(), cmap="turbo_r", vmin=0, vmax=4)
    fig.colorbar(im, ax=ax2, label="depth [m]")
    ax2.set_title("3D depth camera")
    ax2.axis("off")
    fig.savefig(f"{out}/amr_scan_{step:05d}.png", dpi=100, bbox_inches="tight")
    plt.close(fig)


def main():
    sim_cfg = sim_utils.SimulationCfg(dt=0.01, device=args_cli.device)
    with launch_simulation(sim_cfg, args_cli):
        sim = sim_utils.SimulationContext(sim_cfg)
        sim.set_camera_view(eye=[-3.0, -4.0, 4.0], target=[4.0, 0.0, 0.0])
        scene = instantiate(WarehouseSceneCfg(num_envs=1, env_spacing=20.0))
        sim.reset()
        amr, lidar = scene["amr"], scene["front_lidar"]
        n = lidar.data.ray_hits_w.torch.shape[1]
        angles = torch.deg2rad(torch.linspace(-135.0, 135.0, n, device=sim.device))

        t, step, dt = 0.0, 0, sim.get_physics_dt()
        while sim.is_running() and t < args_cli.duration:
            # ranges from the hit points (inf where nothing was hit)
            hits = lidar.data.ray_hits_w.torch[0]
            origin = lidar.data.pos_w.torch[0]
            ranges = torch.linalg.norm(hits - origin, dim=-1)
            ranges[~torch.isfinite(ranges)] = float("inf")
            v, state = safety_speed(ranges, angles, args_cli.speed)

            # drive straight along +x (simple velocity command on the rigid body)
            vel = torch.zeros(1, 6, device=sim.device)
            vel[0, 0] = v
            amr.write_root_velocity_to_sim_index(root_velocity=vel)
            scene.write_data_to_sim()
            sim.step()
            scene.update(dt)
            t += dt
            step += 1
            if step % 50 == 0:
                imu = scene["imu"].data
                print(f"[t={t:5.2f}s] x={amr.data.root_pos_w.torch[0, 0].item():5.2f} m  v_cmd={v:.2f}  {state}"
                      f"  imu_acc_x={imu.lin_acc_b.torch[0, 0].item():+.2f}")
                depth = scene["depth_cam"].data.output["distance_to_image_plane"].torch[0, ..., 0]
                save_plot(step, ranges, angles, depth)


if __name__ == "__main__":
    main()
