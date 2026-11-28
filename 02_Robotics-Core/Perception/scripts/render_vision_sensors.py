"""
Toy ray-caster that renders ONE street scene as seen by different robot vision sensors.

The images are illustrative simulations (not real sensor captures):
RGB, 2D detection, semantic segmentation, stereo disparity, depth (ToF-like),
LiDAR point cloud, thermal (LWIR), event camera, and RGB at night.

Usage:
    python render_vision_sensors.py [output_dir]
Requires: numpy, matplotlib
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(0)

# --------------------------------------------------------------------------------------
# Scene: x forward, y left, z up (meters)
# Each primitive: (kind, params, object_id)
# --------------------------------------------------------------------------------------
SKY, GROUND, WALL, BUILD, CAR, PERSON, CONE, BOX = 0, 1, 2, 3, 4, 5, 6, 7
NAMES = {CAR: "car", PERSON: "person", CONE: "traffic cone", BOX: "box"}
BASE_RGB = {
    GROUND: (0.42, 0.42, 0.44), WALL: (0.80, 0.74, 0.62), BUILD: (0.62, 0.65, 0.70),
    CAR: (0.75, 0.12, 0.12), PERSON: (0.15, 0.35, 0.80), CONE: (0.98, 0.45, 0.05), BOX: (0.65, 0.48, 0.28),
}
SEM_RGB = {
    SKY: (0.53, 0.81, 0.92), GROUND: (0.50, 0.25, 0.50), WALL: (0.45, 0.45, 0.45), BUILD: (0.30, 0.30, 0.30),
    CAR: (0.0, 0.0, 0.56), PERSON: (0.86, 0.08, 0.24), CONE: (1.0, 0.65, 0.0), BOX: (0.9, 0.85, 0.1),
}


def make_scene(person_y=-1.2):
    return [
        ("box", ((12.0, 1.4, 0.35), (16.5, 3.3, 1.15)), CAR),     # car body
        ("box", ((13.0, 1.5, 1.15), (15.6, 3.2, 1.70)), CAR),     # car cabin
        ("box", ((12.3, 1.3, 0.0), (13.0, 3.4, 0.45)), CAR),      # front wheels (as block)
        ("box", ((15.4, 1.3, 0.0), (16.1, 3.4, 0.45)), CAR),      # rear wheels
        ("cyl", ((8.5, person_y), 0.24, 0.0, 1.45), PERSON),     # body
        ("sph", ((8.5, person_y, 1.62), 0.14), PERSON),          # head
        ("cone", ((6.5, 0.9), 0.20, 0.75), CONE),
        ("box", ((5.5, -3.4, 0.0), (6.2, -2.7, 0.6)), BOX),
        ("box", ((4.0, -7.0, 0.0), (32.0, -6.5, 5.0)), WALL),    # wall on the right
        ("box", ((32.0, -20.0, 0.0), (33.0, 20.0, 9.0)), BUILD),  # building far ahead
        ("plane", 0.0, GROUND),
    ]


def intersect(scene, o, d):
    """o, d: (N,3). Returns t (N,), id (N,), normal (N,3), part (N,) primitive index."""
    n = d.shape[0]
    t_best = np.full(n, np.inf)
    ids = np.zeros(n, int)
    nrm = np.zeros((n, 3))
    part = np.full(n, -1)
    eps = 1e-6
    for pi, (kind, p, oid) in enumerate(scene):
        if kind == "plane":
            with np.errstate(divide="ignore", invalid="ignore"):
                t = (p - o[:, 2]) / d[:, 2]
            t[(t <= eps) | ~np.isfinite(t)] = np.inf
            nn = np.tile([0, 0, 1.0], (n, 1))
        elif kind == "box":
            lo, hi = np.array(p[0]), np.array(p[1])
            with np.errstate(divide="ignore", invalid="ignore"):
                inv = 1.0 / d
                t1, t2 = (lo - o) * inv, (hi - o) * inv
            tmin, tmax = np.minimum(t1, t2), np.maximum(t1, t2)
            tn, tf = np.nanmax(tmin, 1), np.nanmin(tmax, 1)
            t = np.where((tf >= tn) & (tf > eps), np.where(tn > eps, tn, tf), np.inf)
            axis = np.nanargmax(tmin, 1)
            nn = np.zeros((n, 3))
            nn[np.arange(n), axis] = -np.sign(d[np.arange(n), axis])
        elif kind in ("cyl", "cone"):
            (cx, cy) = p[0]
            r = p[1]
            z0, z1 = (p[2], p[3]) if kind == "cyl" else (0.0, p[2])
            ox, oy = o[:, 0] - cx, o[:, 1] - cy
            a = d[:, 0] ** 2 + d[:, 1] ** 2
            if kind == "cyl":
                b = 2 * (ox * d[:, 0] + oy * d[:, 1])
                c = ox ** 2 + oy ** 2 - r ** 2
            else:  # cone: radius shrinks linearly with height
                k = r / (z1 - z0)
                oz = o[:, 2] - z1
                a = a - (k * d[:, 2]) ** 2
                b = 2 * (ox * d[:, 0] + oy * d[:, 1] - k * k * oz * d[:, 2])
                c = ox ** 2 + oy ** 2 - (k * oz) ** 2
            disc = b * b - 4 * a * c
            with np.errstate(invalid="ignore", divide="ignore"):
                sq = np.sqrt(np.maximum(disc, 0))
                ta, tb = (-b - sq) / (2 * a), (-b + sq) / (2 * a)
            t = np.full(n, np.inf)
            for tc in (tb, ta):
                z = o[:, 2] + tc * d[:, 2]
                ok = (disc >= 0) & (tc > eps) & (z >= z0) & (z <= z1)
                t = np.where(ok & (tc < t), tc, t)
            hp = o + t[:, None] * d
            nn = np.stack([hp[:, 0] - cx, hp[:, 1] - cy, np.zeros(n) + (0.3 if kind == "cone" else 0)], 1)
            with np.errstate(invalid="ignore", divide="ignore"):
                nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
        elif kind == "sph":
            cc, r = np.array(p[0]), p[1]
            oc = o - cc
            b = 2 * np.sum(oc * d, 1)
            c = np.sum(oc * oc, 1) - r * r
            disc = b * b - 4 * c
            with np.errstate(invalid="ignore"):
                tc = (-b - np.sqrt(np.maximum(disc, 0))) / 2
            t = np.where((disc >= 0) & (tc > eps), tc, np.inf)
            hp = o + t[:, None] * d
            nn = (hp - cc) / r
        closer = t < t_best
        t_best = np.where(closer, t, t_best)
        ids = np.where(closer, oid, ids)
        part = np.where(closer, pi, part)
        nrm[closer] = nn[closer]
    return t_best, ids, nrm, part


# --------------------------------------------------------------------------------------
# Camera
# --------------------------------------------------------------------------------------
W, H, FOV = 640, 400, 75.0
FX = (W / 2) / np.tan(np.radians(FOV / 2))
CAM_Z, PITCH = 1.5, np.radians(6)


def camera_rays(cam_y=0.0, w=W, h=H):
    fx = (w / 2) / np.tan(np.radians(FOV / 2))
    u, v = np.meshgrid(np.arange(w) + 0.5, np.arange(h) + 0.5)
    x = np.ones_like(u)
    y = -(u - w / 2) / fx
    z = -(v - h / 2) / fx
    d = np.stack([x, y, z], -1).reshape(-1, 3)
    cp, sp = np.cos(PITCH), np.sin(PITCH)  # pitch down
    d = np.stack([d[:, 0] * cp + d[:, 2] * sp, d[:, 1], -d[:, 0] * sp + d[:, 2] * cp], 1)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    o = np.tile([0.0, cam_y, CAM_Z], (d.shape[0], 1))
    return o, d


def shade(scene, o, d, night=False, w=W, h=H):
    t, ids, nrm, part = intersect(scene, o, d)
    hp = o + np.where(np.isfinite(t), t, 0)[:, None] * d
    sun = np.array([-0.4, 0.5, 0.75])
    sun /= np.linalg.norm(sun)
    lam = np.clip(nrm @ sun, 0, 1)
    rgb = np.zeros((len(t), 3))
    for oid, col in BASE_RGB.items():
        m = ids == oid
        rgb[m] = np.array(col) * (0.35 + 0.65 * lam[m, None])
    # road markings + subtle texture
    g = ids == GROUND
    lane = g & (np.abs(hp[:, 1] - 0.0) < 0.08) & ((hp[:, 0] % 4) < 2)
    rgb[lane] = 0.92
    side = g & (hp[:, 1] < -4.5)
    rgb[side] = rgb[side] * 1.25
    rgb[g] *= (0.95 + 0.05 * np.sin(hp[g, 0] * 7) * np.sin(hp[g, 1] * 9))[:, None]
    # windows on car cabin / building
    cab = part == 1
    rgb[cab] = (0.20, 0.28, 0.35)
    bw = (ids == BUILD) & ((hp[:, 1] % 3) < 1.6) & ((hp[:, 2] % 3) > 1.2)
    rgb[bw] = (0.35, 0.45, 0.6)
    # skin on head
    rgb[part == 5] = (0.93, 0.76, 0.62)
    # sky gradient
    sky = ~np.isfinite(t)
    rgb[sky] = np.array([0.55, 0.75, 0.95]) * (0.8 + 0.2 * d[sky, 2:3] * 3)
    ids[sky] = SKY
    rgb = np.clip(rgb, 0, 1)
    if night:
        rgb = rgb * 0.05 + rng.normal(0, 0.02, rgb.shape)
        # headlights glare from oncoming car
        u, v = np.meshgrid(np.arange(w), np.arange(h))
        for cx, cy in [(int(w * 0.30), int(h * 0.55)), (int(w * 0.40), int(h * 0.55))]:
            r2 = (u - cx) ** 2 + (v - cy) ** 2
            rgb += np.exp(-r2 / (2 * 30 ** 2)).reshape(-1, 1) * np.array([1.0, 0.95, 0.8]) * 1.2
        rgb = np.clip(rgb, 0, 1)
    return (rgb.reshape(h, w, 3), t.reshape(h, w), ids.reshape(h, w), part.reshape(h, w))


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=110, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def imshow_fig(img, title, cmap=None, vmin=None, vmax=None, cbar=None, facecolor="white"):
    fig, ax = plt.subplots(figsize=(6.4, 4.3), facecolor=facecolor)
    im = ax.imshow(img, cmap=cmap, vmin=vmin, vmax=vmax)
    ax.set_title(title, fontsize=11, color="black" if facecolor == "white" else "white")
    ax.axis("off")
    if cbar:
        cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
        cb.set_label(cbar)
    return fig, ax


scene = make_scene()
o, d = camera_rays()
rgb, depth, ids, part = shade(scene, o, d)
panels = {}

# 1. RGB --------------------------------------------------------------------------------
fig, _ = imshow_fig(rgb, "RGB camera (monocular)")
save(fig, "01_rgb.png")
panels["RGB"] = ("img", rgb)

# 2. Detection (2D bounding boxes from ground-truth instance masks) ----------------------
fig, ax = imshow_fig(rgb, "2D object detection (bounding boxes)")
colors = {CAR: "#1f77ff", PERSON: "#ff2a2a", CONE: "#ffb000", BOX: "#18c018"}
boxes = []
for oid, name in NAMES.items():
    vv, uu = np.nonzero(ids == oid)
    if len(uu) == 0:
        continue
    x0, x1, y0, y1 = uu.min(), uu.max(), vv.min(), vv.max()
    boxes.append((oid, x0, y0, x1, y1))
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=colors[oid], lw=2))
    ax.text(x0, y0 - 3, name, color="white", fontsize=8, bbox=dict(fc=colors[oid], ec="none", pad=1.5))
save(fig, "02_rgb_detection.png")

# 3. Semantic segmentation ---------------------------------------------------------------
sem = np.zeros((H, W, 3))
for oid, col in SEM_RGB.items():
    sem[ids == oid] = col
fig, _ = imshow_fig(0.35 * rgb + 0.65 * sem, "Semantic segmentation (per-pixel class)")
save(fig, "03_segmentation.png")
panels["Segmentation"] = ("img", 0.35 * rgb + 0.65 * sem)

# 4. Stereo: left/right pair + disparity -------------------------------------------------
B = 0.12  # baseline [m]
o_r, d_r = camera_rays(cam_y=-B)
rgb_r = shade(scene, o_r, d_r)[0]
z_cam = depth * (d[:, 0].reshape(H, W) * np.cos(PITCH) + 0 * d[:, 2].reshape(H, W))  # approx optical-axis depth
disp = np.where(np.isfinite(depth), FX * B / np.maximum(depth, 1e-3), 0)
disp_noisy = disp + rng.normal(0, 0.25, disp.shape) * (disp > 0)
disp_noisy[(ids == SKY)] = np.nan  # no texture / infinitely far
fig, axs = plt.subplots(1, 3, figsize=(15, 3.6))
axs[0].imshow(rgb); axs[0].set_title("Left camera")
axs[1].imshow(rgb_r); axs[1].set_title(f"Right camera (baseline {B*100:.0f} cm)")
im = axs[2].imshow(disp_noisy, cmap="magma", vmin=0, vmax=np.nanpercentile(disp_noisy, 99))
axs[2].set_title("Disparity map (near = bright)")
fig.colorbar(im, ax=axs[2], fraction=0.035, label="disparity [px]")
for a in axs:
    a.axis("off")
save(fig, "04_stereo_disparity.png")
panels["Stereo disparity"] = ("map", disp_noisy, "magma")

# 5. Depth camera (ToF / structured light) ----------------------------------------------
MAX_RANGE = 10.0
dep = depth.copy()
dep[(dep > MAX_RANGE) | ~np.isfinite(dep)] = np.nan          # out of range -> invalid
dep = dep + rng.normal(0, 0.01, dep.shape) * dep               # noise grows with distance
edge = np.zeros_like(ids, bool)
edge[:, 1:] |= ids[:, 1:] != ids[:, :-1]
edge[1:, :] |= ids[1:, :] != ids[:-1, :]
dep[edge & (rng.random(edge.shape) < 0.6)] = np.nan            # flying pixels / holes at edges
fig, ax = imshow_fig(np.ma.masked_invalid(dep), f"Depth map (ToF-like, max {MAX_RANGE:.0f} m; black = no data)",
                     cmap="turbo_r", vmin=0, vmax=MAX_RANGE, cbar="distance [m]")
ax.set_facecolor("black")
ax.images[0].cmap.set_bad("black")
save(fig, "05_depth.png")
panels["Depth (ToF)"] = ("map", dep, "turbo_r")

# 6. LiDAR -------------------------------------------------------------------------------
L_Z = 1.9
elev = np.radians(np.linspace(-25, 10, 32))
azim = np.radians(np.arange(-180, 180, 0.35))
E, A = np.meshgrid(elev, azim)
ld = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], -1).reshape(-1, 3)
lo = np.tile([0.0, 0.0, L_Z], (ld.shape[0], 1))
lt, lid, _, _ = intersect(scene, lo, ld)
keep = np.isfinite(lt) & (lt < 45)
pts = lo[keep] + lt[keep, None] * ld[keep]
pts += rng.normal(0, 0.02, pts.shape)
pid = lid[keep]
fig = plt.figure(figsize=(15, 6.2), facecolor="black")
ax1 = fig.add_subplot(1, 2, 1, projection="3d", facecolor="black")
sel = (pts[:, 0] > -5) & (pts[:, 0] < 30) & (np.abs(pts[:, 1]) < 12)
p3 = pts[sel]
ax1.scatter(p3[:, 0], p3[:, 1], p3[:, 2], c=np.clip(p3[:, 2], 0, 2.0), cmap="turbo", s=1.0)
ax1.view_init(elev=22, azim=-160)
ax1.set_box_aspect((35, 24, 6))
ax1.set_axis_off()
ax1.set_title("LiDAR point cloud (3D view, color = height)", color="white")
ax2 = fig.add_subplot(1, 2, 2, facecolor="black")
ax2.scatter(pts[:, 1] * -1, pts[:, 0], c=np.clip(pts[:, 2], 0, 2.0), cmap="turbo", s=1.2)
for oid, name in NAMES.items():
    q = pts[pid == oid]
    if len(q) == 0:
        continue
    x0, x1, y0, y1 = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()
    ax2.add_patch(Rectangle((-y1 - 0.2, x0 - 0.2), (y1 - y0) + 0.4, (x1 - x0) + 0.4, fill=False, ec=colors[oid], lw=1.5))
    ax2.text(-y1, x1 + 0.5, name, color=colors[oid], fontsize=8)
ax2.add_patch(Rectangle((-0.9, -2.2), 1.8, 4.4, fc="white", ec="white"))
ax2.text(1.2, -1.5, "ego", color="white", fontsize=8)
ax2.set_xlim(-10, 10); ax2.set_ylim(-6, 22); ax2.set_aspect("equal")
ax2.set_title("Bird's-eye view + 3D boxes from clusters", color="white")
ax2.tick_params(colors="gray"); ax2.set_xlabel("lateral [m]", color="gray"); ax2.set_ylabel("forward [m]", color="gray")
save(fig, "06_lidar.png")
panels["LiDAR (BEV)"] = ("lidar", pts)

# 7. Thermal (LWIR) ----------------------------------------------------------------------
temp = np.full((H, W), 12.0)
temp[ids == SKY] = -20
temp[ids == GROUND] = 8
temp[ids == WALL] = 11
temp[ids == BUILD] = 7
temp[ids == CAR] = 18
temp[part == 2] = 42  # front wheels / brakes warm
temp[part == 3] = 38
hpx = (o + np.where(np.isfinite(depth.ravel()), depth.ravel(), 0)[:, None] * d).reshape(H, W, 3)
temp[(part == 0) & (hpx[..., 0] < 13.2)] = 65  # engine hood (front of car)
temp[ids == PERSON] = 31
temp[part == 5] = 36  # face
temp[ids == CONE] = 7
temp[ids == BOX] = 10
th = temp.copy()
# low resolution + optical blur
th = th[::4, ::4]
k = np.ones((3, 3)) / 9
pad = np.pad(th, 1, mode="edge")
th = sum(pad[i:i + th.shape[0], j:j + th.shape[1]] * k[i, j] for i in range(3) for j in range(3))
th += rng.normal(0, 0.4, th.shape)
th = np.kron(th, np.ones((4, 4)))
fig, _ = imshow_fig(th, "Thermal camera (LWIR, low-res; bright = hot)", cmap="inferno", vmin=-5, vmax=40,
                    cbar="temperature [°C]")
save(fig, "07_thermal.png")
panels["Thermal (LWIR)"] = ("map", th, "inferno")

# 8. Event camera (person walking, camera static) ---------------------------------------
def lum(img):
    return 0.299 * img[..., 0] + 0.587 * img[..., 1] + 0.114 * img[..., 2]

frames = []
for py in (-1.2, -0.98):
    frames.append(lum(shade(make_scene(person_y=py), o, d)[0]))
dl = np.log(frames[1] + 1e-3) - np.log(frames[0] + 1e-3)
C = 0.15
ev = np.ones((H, W, 3))
ev[dl > C] = (0.1, 0.3, 1.0)    # ON  (brighter) = blue
ev[dl < -C] = (1.0, 0.15, 0.1)  # OFF (darker)   = red
fig, _ = imshow_fig(ev, "Event camera (only moving edges; blue=ON, red=OFF)")
save(fig, "08_event.png")
panels["Event camera"] = ("img", ev)

# 9. Night: RGB vs thermal --------------------------------------------------------------
rgb_n = shade(scene, o, d, night=True)[0]
fig, axs = plt.subplots(1, 2, figsize=(12.5, 4))
axs[0].imshow(rgb_n); axs[0].set_title("RGB at night with headlight glare")
axs[1].imshow(th, cmap="inferno", vmin=-5, vmax=40); axs[1].set_title("Thermal at night (same scene)")
for a in axs:
    a.axis("off")
save(fig, "09_night_rgb_vs_thermal.png")

# 10. Overview grid ----------------------------------------------------------------------
fig, axs = plt.subplots(2, 4, figsize=(18, 7.4))
order = ["RGB", "Detection", "Segmentation", "Stereo disparity", "Depth (ToF)", "LiDAR (BEV)", "Thermal (LWIR)",
         "Event camera"]
panels["Detection"] = ("det", rgb)
for a, key in zip(axs.ravel(), order):
    kind = panels[key][0]
    if kind == "img":
        a.imshow(panels[key][1])
    elif kind == "det":
        a.imshow(panels[key][1])
        for oid, x0, y0, x1, y1 in boxes:
            a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=colors[oid], lw=1.5))
            a.text(x0, y0 - 3, NAMES[oid], color="white", fontsize=6, bbox=dict(fc=colors[oid], ec="none", pad=1))
    elif kind == "map":
        vmax = {"Thermal (LWIR)": 40, "Depth (ToF)": MAX_RANGE}.get(key)
        vmin = -5 if key == "Thermal (LWIR)" else 0
        im = a.imshow(np.ma.masked_invalid(panels[key][1]), cmap=panels[key][2], vmin=vmin, vmax=vmax)
        im.cmap.set_bad("black")
    else:
        p = panels[key][1]
        a.set_facecolor("black")
        a.scatter(-p[:, 1], p[:, 0], c=np.clip(p[:, 2], 0, 2.0), cmap="turbo", s=0.6)
        a.set_xlim(-10, 10); a.set_ylim(-4, 22); a.set_aspect("equal")
        a.set_xticks([]); a.set_yticks([])
    a.set_title(key, fontsize=12)
    if kind != "lidar":
        a.axis("off")
fig.suptitle("Same scene, different robot vision sensors (simulated illustration)", fontsize=14)
fig.tight_layout()
save(fig, "00_overview.png")
print("saved to", os.path.abspath(OUT))
