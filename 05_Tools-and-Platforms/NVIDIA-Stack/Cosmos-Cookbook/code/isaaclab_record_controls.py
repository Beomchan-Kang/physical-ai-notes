# Isaac Lab 3.0: record RGB + depth + semantic segmentation from one camera -> Cosmos Transfer 2.5 inputs.
#
# Scene: warehouse aisle (2 shelves, pallet) and a box "robot" driving forward. One fixed camera
# watches it. Every frame we keep rgb / distance_to_image_plane / semantic_segmentation and save
# them to a single .npz. The .npz is converted to mp4 + spec.json by control_tools.py (no GPU needed):
#
#   1) Isaac Lab (GPU):  ./run_isaaclab.sh ../Cosmos-Cookbook/code/isaaclab_record_controls.py --headless
#        -> examples/outputs/cosmos_controls.npz
#   2) notes venv:       .venv/bin/python 05_Tools-and-Platforms/NVIDIA-Stack/Cosmos-Cookbook/code/control_tools.py \
#                            from-npz --npz 05_Tools-and-Platforms/NVIDIA-Stack/examples/outputs/cosmos_controls.npz \
#                            --out ~/cosmos_inputs/warehouse
#   3) GPU + Cosmos Transfer 2.5 repo:  python examples/inference.py --params_file ~/cosmos_inputs/warehouse/spec.json ...
#
# NOTE: written for Isaac Lab release/3.0.0 API (launch_simulation, .torch). Not executed in the note-writing
#       environment (no GPU there) -> check the field names against your Isaac Lab version if it errors.

"""Parse the command-line arguments first."""

import argparse

from isaaclab.app import add_launcher_args, launch_simulation

parser = argparse.ArgumentParser(description="Record control videos for Cosmos Transfer.")
parser.add_argument("--frames", type=int, default=121, help="Frames to record (Transfer 2.5 likes ~93-121 frames).")
parser.add_argument("--fps", type=float, default=30.0, help="Camera rate = video fps.")
parser.add_argument("--width", type=int, default=1280)
parser.add_argument("--height", type=int, default=720)
add_launcher_args(parser)
args_cli = parser.parse_args()
args_cli.enable_cameras = True  # rendering cameras need the RTX renderer

"""Rest everything follows."""

import os

import numpy as np
import torch

import isaaclab.sim as sim_utils
from isaaclab.assets import AssetBaseCfg, RigidObjectCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.sensors import CameraCfg
from isaaclab.utils import configclass, instantiate


def box(path, size, pos, color, tag):
    """Static box with a semantic class label -> shows up in semantic_segmentation."""
    return AssetBaseCfg(
        prim_path=path,
        spawn=sim_utils.CuboidCfg(
            size=size,
            visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=color),
            collision_props=sim_utils.UsdPhysicsCollisionCfg(),
            semantic_tags=[("class", tag)],
        ),
        init_state=AssetBaseCfg.InitialStateCfg(pos=pos),
    )


@configclass
class RecordSceneCfg(InteractiveSceneCfg):
    ground = AssetBaseCfg(
        prim_path="/World/defaultGroundPlane",
        spawn=sim_utils.GroundPlaneCfg(semantic_tags=[("class", "floor")]),
    )
    light = AssetBaseCfg(prim_path="/World/Light", spawn=sim_utils.DomeLightCfg(intensity=2500.0))
    shelf_l = box("/World/Shelf_L", (6.0, 1.0, 2.2), (4.0, 1.8, 1.1), (0.25, 0.35, 0.6), "shelf")
    shelf_r = box("/World/Shelf_R", (6.0, 1.0, 2.2), (4.0, -1.8, 1.1), (0.25, 0.35, 0.6), "shelf")
    pallet = box("/World/Pallet", (1.2, 0.8, 0.15), (6.0, 0.6, 0.075), (0.6, 0.4, 0.2), "pallet")

    robot = RigidObjectCfg(
        prim_path="/World/Robot",
        spawn=sim_utils.CuboidCfg(
            size=(0.9, 0.6, 0.35),
            rigid_props=sim_utils.UsdPhysicsRigidBodyCfg(),
            mass_props=sim_utils.MassCfg(mass=80.0),
            collision_props=sim_utils.UsdPhysicsCollisionCfg(),
            visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(0.08, 0.08, 0.08)),
            semantic_tags=[("class", "robot")],
        ),
        init_state=RigidObjectCfg.InitialStateCfg(pos=(0.5, -0.4, 0.2)),
    )

    # fixed "CCTV" camera at the aisle entrance, looking down the aisle (+x)
    cam = CameraCfg(
        prim_path="/World/Cam",
        update_period=0.0,  # every render step
        height=args_cli.height,
        width=args_cli.width,
        data_types=["rgb", "distance_to_image_plane", "semantic_segmentation"],
        colorize_semantic_segmentation=False,  # integer ids -> easy masks; mapping is in info["idToLabels"]
        spawn=sim_utils.PinholeCameraCfg(focal_length=18.0, clipping_range=(0.1, 30.0)),
        offset=CameraCfg.OffsetCfg(pos=(-2.0, 0.0, 2.0), rot=(0.9763, 0.0, 0.2164, 0.0), convention="world"),
    )


def main():
    sim_cfg = sim_utils.SimulationCfg(dt=1.0 / args_cli.fps, device=args_cli.device)
    with launch_simulation(sim_cfg, args_cli):
        sim = sim_utils.SimulationContext(sim_cfg)
        sim.set_camera_view(eye=[-4.0, -4.0, 4.0], target=[4.0, 0.0, 0.0])
        scene = instantiate(RecordSceneCfg(num_envs=1, env_spacing=30.0))
        sim.reset()
        robot, cam = scene["robot"], scene["cam"]
        dt = sim.get_physics_dt()

        rgb, depth, seg = [], [], []
        id_to_labels = {}
        for i in range(args_cli.frames + 10):  # first 10 frames: let the renderer warm up
            vel = torch.zeros(1, 6, device=sim.device)
            vel[0, 0] = 1.2  # drive forward 1.2 m/s
            robot.write_root_velocity_to_sim_index(root_velocity=vel)
            scene.write_data_to_sim()
            sim.step()
            scene.update(dt)
            if i < 10:
                continue
            out = cam.data.output
            rgb.append(out["rgb"].torch[0, ..., :3].cpu().numpy().astype(np.uint8))
            depth.append(out["distance_to_image_plane"].torch[0, ..., 0].cpu().numpy().astype(np.float32))
            seg.append(out["semantic_segmentation"].torch[0, ..., 0].cpu().numpy().astype(np.int32))
            if not id_to_labels:
                info = cam.data.info[0].get("semantic_segmentation", {}) if cam.data.info else {}
                id_to_labels = info.get("idToLabels", {})
            if (i - 10) % 30 == 0:
                print(f"[frame {i - 10:4d}] robot x = {robot.data.root_pos_w.torch[0, 0].item():.2f} m")

        outdir = os.environ.get("EXAMPLES_OUTDIR", "outputs")
        os.makedirs(outdir, exist_ok=True)
        path = os.path.join(outdir, "cosmos_controls.npz")
        np.savez_compressed(
            path, rgb=np.stack(rgb), depth=np.stack(depth), seg=np.stack(seg),
            fps=args_cli.fps, id_to_labels=str(id_to_labels),
        )
        print(f"[OK] saved {path}  rgb{np.stack(rgb).shape}  labels={id_to_labels}")


if __name__ == "__main__":
    main()
