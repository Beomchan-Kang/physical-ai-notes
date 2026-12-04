"""
Print the "anatomy" of a robot USD file: links (rigid bodies), joints, articulation root, mass,
sensors (cameras) - without starting Isaac Sim (only the OpenUSD python package is needed).

Output format (see --demo):
  ROBOT: /World/arm   [ArticulationRoot]
  LINKS (rigid bodies): 4          name + mass
  JOINTS: 4                        type, parent -> child, axis, limits, drive Kp / Kd / max force
  SENSORS (cameras): 1
  SUMMARY: actuated DoF, fixed / floating base, total mass

Usage (Ubuntu, repo root):
    .venv/bin/pip install usd-core            # once (plain OpenUSD, no GPU needed)
    .venv/bin/python 02_Robotics-Core/Robot-Anatomy/scripts/usd_anatomy_tree.py <robot.usd>
    .venv/bin/python 02_Robotics-Core/Robot-Anatomy/scripts/usd_anatomy_tree.py --demo   # tiny 2-link arm built in memory

Robot USD files: export one from Isaac Sim (File > Save As), convert a URDF with the Isaac Sim URDF importer,
or use the Isaac Sim python:  ~/nvidia_dli/isaacsim/python.sh usd_anatomy_tree.py <robot.usd>
Note: many Isaac assets reference other files (payloads) on the asset server; open those with the Isaac Sim python.
"""
import argparse
import math

from pxr import Gf, Usd, UsdGeom, UsdPhysics

JOINT_TYPES = [
    (UsdPhysics.RevoluteJoint, "Revolute"),
    (UsdPhysics.PrismaticJoint, "Prismatic"),
    (UsdPhysics.SphericalJoint, "Spherical"),
    (UsdPhysics.FixedJoint, "Fixed"),
]


def build_demo_stage():
    """A 2-link planar arm (base fixed to the world, 2 revolute joints, 1 fixed camera mount)."""
    stage = Usd.Stage.CreateInMemory()
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdPhysics.Scene.Define(stage, "/World/physicsScene")
    root = UsdGeom.Xform.Define(stage, "/World/arm")
    UsdPhysics.ArticulationRootAPI.Apply(root.GetPrim())
    specs = [("base", 3.0, 0.0), ("link1", 2.0, 0.1), ("link2", 2.0, 0.5), ("camera_mount", 0.1, 0.9)]
    for name, mass, x in specs:
        xf = UsdGeom.Xform.Define(stage, f"/World/arm/{name}")
        xf.AddTranslateOp().Set(Gf.Vec3d(x, 0, 0.1))
        UsdPhysics.RigidBodyAPI.Apply(xf.GetPrim())
        UsdPhysics.MassAPI.Apply(xf.GetPrim()).CreateMassAttr(mass)
    fixed = UsdPhysics.FixedJoint.Define(stage, "/World/arm/joints/world_to_base")
    fixed.CreateBody1Rel().SetTargets(["/World/arm/base"])
    for jname, b0, b1, lim in [("shoulder", "base", "link1", 150), ("elbow", "link1", "link2", 135)]:
        j = UsdPhysics.RevoluteJoint.Define(stage, f"/World/arm/joints/{jname}")
        j.CreateBody0Rel().SetTargets([f"/World/arm/{b0}"])
        j.CreateBody1Rel().SetTargets([f"/World/arm/{b1}"])
        j.CreateAxisAttr("Z")
        j.CreateLowerLimitAttr(-lim)
        j.CreateUpperLimitAttr(lim)
        drive = UsdPhysics.DriveAPI.Apply(j.GetPrim(), "angular")
        drive.CreateStiffnessAttr(400.0)
        drive.CreateDampingAttr(40.0)
        drive.CreateMaxForceAttr(60.0)
    cam = UsdPhysics.FixedJoint.Define(stage, "/World/arm/joints/camera_fixed")
    cam.CreateBody0Rel().SetTargets(["/World/arm/link2"])
    cam.CreateBody1Rel().SetTargets(["/World/arm/camera_mount"])
    UsdGeom.Camera.Define(stage, "/World/arm/camera_mount/wrist_cam")
    return stage


def short(path):
    return str(path).rsplit("/", 1)[-1] if path else "WORLD"


def joint_info(prim):
    for cls, name in JOINT_TYPES:
        if prim.IsA(cls):
            j = cls(prim)
            b0 = j.GetBody0Rel().GetTargets()
            b1 = j.GetBody1Rel().GetTargets()
            info = {"type": name, "parent": short(b0[0] if b0 else None), "child": short(b1[0] if b1 else None)}
            if name in ("Revolute", "Prismatic"):
                info["axis"] = j.GetAxisAttr().Get()
                info["lo"], info["hi"] = j.GetLowerLimitAttr().Get(), j.GetUpperLimitAttr().Get()
                drive_name = "angular" if name == "Revolute" else "linear"
                if prim.HasAPI(UsdPhysics.DriveAPI, drive_name):
                    d = UsdPhysics.DriveAPI(prim, drive_name)
                    info["drive"] = (d.GetStiffnessAttr().Get(), d.GetDampingAttr().Get(), d.GetMaxForceAttr().Get())
            return info
    return None


def report(stage):
    roots, links, joints, cams = [], [], [], []
    for prim in stage.Traverse():
        if prim.HasAPI(UsdPhysics.ArticulationRootAPI):
            roots.append(prim)
        if prim.HasAPI(UsdPhysics.RigidBodyAPI):
            m = UsdPhysics.MassAPI(prim).GetMassAttr().Get() if prim.HasAPI(UsdPhysics.MassAPI) else None
            links.append((prim, m))
        ji = joint_info(prim)
        if ji:
            joints.append((prim, ji))
        if prim.IsA(UsdGeom.Camera):
            cams.append(prim)

    for r in roots:
        print(f"ROBOT: {r.GetPath()}   [ArticulationRoot]")
    print(f"LINKS (rigid bodies): {len(links)}")
    for prim, m in links:
        print(f"  {prim.GetName():<24} mass {'?' if m is None else f'{m:6.2f} kg'}")
    print(f"JOINTS: {len(joints)}")
    for prim, ji in joints:
        line = f"  {prim.GetName():<24} {ji['type']:<10} {ji['parent']:>14} -> {ji['child']:<14}"
        if "axis" in ji:
            unit = "deg" if ji["type"] == "Revolute" else "m"
            lo = "-inf" if ji["lo"] is None or math.isinf(ji["lo"]) else f"{ji['lo']:.1f}"
            hi = "inf" if ji["hi"] is None or math.isinf(ji["hi"]) else f"{ji['hi']:.1f}"
            line += f" axis {ji['axis']}  limit [{lo}, {hi}] {unit}"
        if "drive" in ji:
            kp, kd, fmax = ji["drive"]
            line += f"  drive Kp={kp}, Kd={kd}, maxForce={fmax}"
        print(line)
    if cams:
        print(f"SENSORS (cameras): {len(cams)}")
        for c in cams:
            print(f"  {c.GetPath()}")

    n_rev = sum(1 for _, j in joints if j["type"] == "Revolute")
    n_pri = sum(1 for _, j in joints if j["type"] == "Prismatic")
    n_fix = sum(1 for _, j in joints if j["type"] == "Fixed")
    world_fixed = any(j["type"] == "Fixed" and j["parent"] == "WORLD" for _, j in joints)
    masses = [m for _, m in links if m is not None]
    print("SUMMARY:")
    print(f"  actuated DoF = {n_rev + n_pri} ({n_rev} revolute + {n_pri} prismatic), fixed joints = {n_fix}")
    print(f"  base = {'FIXED to the world' if world_fixed else 'FLOATING (or fixed by the simulator setting)'}")
    if masses:
        print(f"  total mass (links with MassAPI) = {sum(masses):.2f} kg")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("usd", nargs="?", help="robot .usd / .usda / .usdc file")
    ap.add_argument("--demo", action="store_true", help="use a tiny 2-link arm built in memory")
    args = ap.parse_args()
    if args.demo or not args.usd:
        print("[demo] tiny 2-link arm built in memory\n")
        stage = build_demo_stage()
    else:
        stage = Usd.Stage.Open(args.usd)
    report(stage)


if __name__ == "__main__":
    main()
