# Humanoid (Unitree G1) with a typical humanoid sensor suite in Isaac Lab 3.0.
#
# Based on the official tutorial scripts/tutorials/04_sensors/add_sensors_on_robot.py
# (Isaac Lab release/3.0.0, BSD-3-Clause), adapted from ANYmal-C to the Unitree G1 humanoid.
#
# Sensors attached:
#   * head_camera     : RGB-D camera on the head          (real G1: depth camera in the head)
#   * head_lidar      : 3D LiDAR-like ray caster           (real G1: Livox MID-360 class, FOV 360 x -7..52 deg)
#   * height_scanner  : grid ray caster looking down        (used by locomotion policies for terrain height)
#   * imu             : IMU on the torso                    (angular velocity + linear acceleration)
#   * foot_contact    : contact sensors on both feet        (contact force + air time)
#
# Run (Ubuntu, from the Isaac Lab repository root):
#   uv run python /path/to/humanoid_sensors.py --viz kit
# or use the helper script next to this file:
#   ./run_isaaclab.sh humanoid_sensors.py      (or ./run_humanoid_sensors.sh)
#
# NOTE: The head offsets below are approximate. Check the link frames of your robot USD
#       (Isaac Sim > Stage panel) and adjust `pos` / `rot` for your robot model.

"""Parse the command-line arguments first."""

import argparse
from typing import TYPE_CHECKING

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description="Humanoid (G1) sensor suite demo.")
parser.add_argument("--num_envs", type=int, default=1, help="Number of environments to spawn.")
parser.add_argument("--print_every", type=int, default=50, help="Print sensor summary every N steps.")
parser.add_argument("--save_images", action="store_true", help="Save head camera RGB/depth images to ./outputs.")
add_launcher_args(parser)
args_cli = parser.parse_args()
args_cli.enable_cameras = True  # cameras need the renderer

"""Rest everything follows."""

import os

import torch

import isaaclab.sim as sim_utils
from isaaclab.assets import ArticulationCfg, AssetBaseCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.sensors import CameraCfg, ContactSensorCfg, ImuCfg, RayCasterCfg, patterns
from isaaclab.utils import configclass, instantiate, replace

if TYPE_CHECKING:
    from isaaclab.scene import InteractiveScene

from isaaclab_assets.robots.unitree import G1_MINIMAL_CFG  # isort: skip

# G1 has no separate head link: the head is rigidly attached to `torso_link`.
HEAD_LINK = "{ENV_REGEX_NS}/Robot/torso_link"


@configclass
class HumanoidSensorsSceneCfg(InteractiveSceneCfg):
    """Ground + light + G1 humanoid + sensors."""

    ground = AssetBaseCfg(prim_path="/World/defaultGroundPlane", spawn=sim_utils.GroundPlaneCfg())
    dome_light = AssetBaseCfg(
        prim_path="/World/Light", spawn=sim_utils.DomeLightCfg(intensity=3000.0, color=(0.75, 0.75, 0.75))
    )
    # a few boxes in front of the robot so the camera / lidar have something to see
    box_near = AssetBaseCfg(
        prim_path="{ENV_REGEX_NS}/BoxNear",
        spawn=sim_utils.CuboidCfg(size=(0.4, 0.4, 0.4), visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(0.8, 0.3, 0.1))),
        init_state=AssetBaseCfg.InitialStateCfg(pos=(1.2, 0.3, 0.2)),
    )
    box_far = AssetBaseCfg(
        prim_path="{ENV_REGEX_NS}/BoxFar",
        spawn=sim_utils.CuboidCfg(size=(0.5, 0.5, 1.0), visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(0.1, 0.4, 0.8))),
        init_state=AssetBaseCfg.InitialStateCfg(pos=(2.5, -0.6, 0.5)),
    )

    # robot (G1_MINIMAL_CFG already sets activate_contact_sensors=True)
    robot: ArticulationCfg = replace(G1_MINIMAL_CFG, prim_path="{ENV_REGEX_NS}/Robot")

    # 1) Head RGB-D camera (RealSense-like: 640x480, ~87 deg HFOV)
    head_camera = CameraCfg(
        prim_path=f"{HEAD_LINK}/head_cam",
        update_period=1.0 / 30.0,  # 30 Hz
        height=480,
        width=640,
        data_types=["rgb", "distance_to_image_plane"],
        spawn=sim_utils.PinholeCameraCfg(
            focal_length=1.93, horizontal_aperture=3.68, clipping_range=(0.1, 10.0)  # depth-camera-like range
        ),
        # same forward-looking orientation as the official tutorial (ROS optical convention)
        offset=CameraCfg.OffsetCfg(pos=(0.08, 0.0, 0.43), rot=(0.5, -0.5, 0.5, -0.5), convention="ros"),
    )

    # 2) Head 3D LiDAR (MID-360-like pattern). RayCaster only hits meshes listed in mesh_prim_paths.
    head_lidar = RayCasterCfg(
        prim_path=HEAD_LINK,
        update_period=0.1,  # 10 Hz
        offset=RayCasterCfg.OffsetCfg(pos=(0.0, 0.0, 0.50)),
        ray_alignment="base",
        pattern_cfg=patterns.LidarPatternCfg(
            channels=32, vertical_fov_range=(-7.0, 52.0), horizontal_fov_range=(-180.0, 180.0), horizontal_res=1.0
        ),
        max_distance=40.0,
        debug_vis=True,
        mesh_prim_paths=["/World/defaultGroundPlane"],
    )

    # 3) Height scanner (as used by Isaac Lab G1 locomotion tasks)
    height_scanner = RayCasterCfg(
        prim_path="{ENV_REGEX_NS}/Robot/torso_link",
        update_period=0.02,
        offset=RayCasterCfg.OffsetCfg(pos=(0.0, 0.0, 20.0)),
        ray_alignment="yaw",
        pattern_cfg=patterns.GridPatternCfg(resolution=0.1, size=[1.6, 1.0]),
        debug_vis=False,
        mesh_prim_paths=["/World/defaultGroundPlane"],
    )

    # 4) IMU on the torso
    imu = ImuCfg(prim_path="{ENV_REGEX_NS}/Robot/torso_link", update_period=0.0)

    # 5) Foot contact sensors
    foot_contact = ContactSensorCfg(
        prim_path="{ENV_REGEX_NS}/Robot/.*_ankle_roll_link", update_period=0.0, history_length=3, track_air_time=True
    )


def save_camera_images(scene: "InteractiveScene", step: int):
    """Save the head camera RGB and depth of env 0 as PNG (needs matplotlib)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out = os.environ.get("EXAMPLES_OUTDIR", "outputs")
    os.makedirs(out, exist_ok=True)
    rgb = scene["head_camera"].data.output["rgb"].torch[0].detach().cpu().numpy()
    depth = scene["head_camera"].data.output["distance_to_image_plane"].torch[0, ..., 0].detach().cpu().numpy()
    plt.imsave(f"{out}/head_rgb_{step:05d}.png", rgb[..., :3].astype("uint8"))
    plt.imsave(f"{out}/head_depth_{step:05d}.png", depth, cmap="turbo_r", vmin=0.0, vmax=10.0)


def run_simulator(sim: sim_utils.SimulationContext, scene: "InteractiveScene"):
    sim_dt = sim.get_physics_dt()
    count = 0
    robot = scene["robot"]
    while sim.is_running():
        if count % 500 == 0:
            count = 0
            root_pose = robot.data.default_root_pose.torch.clone()
            root_pose[:, :3] += scene.env_origins
            robot.write_root_pose_to_sim_index(root_pose=root_pose)
            robot.write_root_velocity_to_sim_index(root_velocity=robot.data.default_root_vel.torch.clone())
            robot.write_joint_position_to_sim_index(position=robot.data.default_joint_pos.torch.clone())
            robot.write_joint_velocity_to_sim_index(velocity=robot.data.default_joint_vel.torch.clone())
            scene.reset()
            print("[INFO]: Resetting robot state...")

        # hold the default pose (no locomotion policy here; the robot will eventually fall)
        robot.set_joint_position_target_index(target=robot.data.default_joint_pos.torch)
        scene.write_data_to_sim()
        sim.step()
        count += 1
        scene.update(sim_dt)

        if count % args_cli.print_every == 0:
            cam = scene["head_camera"].data.output
            lidar_hits = scene["head_lidar"].data.ray_hits_w.torch[0]  # (num_rays, 3)
            valid = torch.isfinite(lidar_hits).all(dim=-1)
            imu = scene["imu"].data
            contact = scene["foot_contact"].data.net_normal_forces_w.torch[0]  # (2 feet, 3)
            print("------------------------------------------------------------")
            print(f"[step {count}]")
            print(f"  head_camera  rgb {tuple(cam['rgb'].shape)}  depth {tuple(cam['distance_to_image_plane'].shape)}")
            print(f"  head_lidar   rays {lidar_hits.shape[0]}  hits {int(valid.sum())}")
            print(f"  imu          ang_vel_b {imu.ang_vel_b.torch[0].tolist()}")
            print(f"               lin_acc_b {imu.lin_acc_b.torch[0].tolist()}")
            print(f"  foot_contact |F| per foot {contact.norm(dim=-1).tolist()}")
            if args_cli.save_images:
                save_camera_images(scene, count)


def main():
    sim_cfg = sim_utils.SimulationCfg(dt=0.005, device=args_cli.device)
    with launch_simulation(sim_cfg, args_cli):
        sim = sim_utils.SimulationContext(sim_cfg)
        sim.set_camera_view(eye=[2.5, 2.5, 1.8], target=[0.0, 0.0, 0.8])
        scene_cfg = HumanoidSensorsSceneCfg(num_envs=args_cli.num_envs, env_spacing=4.0)
        scene = instantiate(scene_cfg)
        sim.reset()
        print("[INFO]: Setup complete...")
        run_simulator(sim, scene)


if __name__ == "__main__":
    main()
