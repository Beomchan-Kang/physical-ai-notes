"""
Illustrations for the logistics AMR sensor note (top-down 2D warehouse simulation).

Outputs (../images):
  amr_01_layout_scan.png     AMR in a warehouse: 2 corner safety LiDARs (270 deg), 3D camera FOV, safety fields
  amr_02_safety_fields.png   protective/warning field length switching with speed
  amr_03_odometry_drift.png  ground truth vs wheel odometry vs LiDAR-corrected localization
  amr_04_occupancy_map.png   occupancy grid built from 2D scans using drifting odometry vs corrected poses
  amr_05_overhang_side.png   side view: 2D LiDAR plane misses an overhanging obstacle, 3D camera sees it

Usage (Ubuntu, from the repo root):
    ./tools/setup_linux.sh          # once
    .venv/bin/python 02_Robotics-Core/Perception/scripts/render_amr_sensors.py
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, Rectangle, Wedge

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1)

# ---------------------------------------------------------------------------------------
# Warehouse map: rectangles (x0, y0, x1, y1). Units: meters.
# ---------------------------------------------------------------------------------------
W, H = 24.0, 14.0
RECTS = [(0, 0, W, 0.2), (0, H - 0.2, W, H), (0, 0, 0.2, H), (W - 0.2, 0, W, H)]  # walls
for i in range(4):  # shelf rows
    x0 = 3.0 + i * 5.0
    RECTS.append((x0, 2.0, x0 + 1.2, 6.0))
    RECTS.append((x0, 8.0, x0 + 1.2, 12.0))
PERSON = (11.2, 6.9, 11.6, 7.3)  # a worker standing in the aisle
PALLET = (17.0, 6.6, 18.2, 7.4)
DYNAMIC = [PERSON, PALLET]


def segments(rects):
    segs = []
    for (x0, y0, x1, y1) in rects:
        segs += [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    return np.array(segs)  # (S, 2, 2)


SEGS = segments(RECTS + DYNAMIC)


def raycast(origin, angles, max_r=25.0, segs=SEGS):
    """2D ray casting against segments. Returns ranges (inf if no hit)."""
    o = np.asarray(origin)
    d = np.stack([np.cos(angles), np.sin(angles)], 1)  # (R,2)
    p, q = segs[:, 0], segs[:, 1]
    s = q - p  # (S,2)
    # solve o + t d = p + u s
    denom = d[:, None, 0] * s[None, :, 1] - d[:, None, 1] * s[None, :, 0]
    w = p[None] - o[None, None]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (w[..., 0] * s[None, :, 1] - w[..., 1] * s[None, :, 0]) / denom
        u = (w[..., 0] * d[:, None, 1] - w[..., 1] * d[:, None, 0]) / denom
    ok = (np.abs(denom) > 1e-12) & (t > 0) & (u >= 0) & (u <= 1)
    t = np.where(ok, t, np.inf).min(1)
    t[t > max_r] = np.inf
    return t


def draw_map(ax, show_dynamic=True):
    for (x0, y0, x1, y1) in RECTS:
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#8d8d8d", ec="none"))
    if show_dynamic:
        ax.add_patch(Rectangle(PERSON[:2], PERSON[2] - PERSON[0], PERSON[3] - PERSON[1], fc="#ff7f0e"))
        ax.text(PERSON[0] - 0.3, PERSON[3] + 0.25, "worker", fontsize=8, color="#d35400")
        ax.add_patch(Rectangle(PALLET[:2], PALLET[2] - PALLET[0], PALLET[3] - PALLET[1], fc="#a0522d"))
        ax.text(PALLET[0], PALLET[3] + 0.25, "pallet", fontsize=8, color="#a0522d")
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.set_aspect("equal")


def amr_corners(x, y, th, L=1.2, Wd=0.8):
    c, s = np.cos(th), np.sin(th)
    R = np.array([[c, -s], [s, c]])
    pts = np.array([[L / 2, Wd / 2], [-L / 2, Wd / 2], [-L / 2, -Wd / 2], [L / 2, -Wd / 2]])
    return pts @ R.T + [x, y]


def field_polygon(x, y, th, length, width=1.0, L=1.2):
    c, s = np.cos(th), np.sin(th)
    R = np.array([[c, -s], [s, c]])
    pts = np.array([[L / 2, width / 2], [L / 2 + length, width / 2], [L / 2 + length, -width / 2], [L / 2, -width / 2]])
    return pts @ R.T + [x, y]


def stopping_distance(v, t_resp=0.3, a_brake=1.0, margin=0.2):
    return v * t_resp + v * v / (2 * a_brake) + margin


# ---------------------------------------------------------------------------------------
# 1. Layout + scans + safety fields
# ---------------------------------------------------------------------------------------
X, Y, TH, V = 8.0, 7.0, 0.0, 1.2
fig, ax = plt.subplots(figsize=(12, 7.2))
draw_map(ax)
corners = amr_corners(X, Y, TH)
lidars = [(corners[0], TH + np.pi / 4), (corners[2], TH + np.pi + np.pi / 4)]  # front-left & rear-right corners
for k, (pos, center) in enumerate(lidars):
    ang = center + np.radians(np.linspace(-135, 135, 541))
    r = raycast(pos, ang)
    hit = np.isfinite(r)
    hx, hy = pos[0] + r[hit] * np.cos(ang[hit]), pos[1] + r[hit] * np.sin(ang[hit])
    for a_, r_ in zip(ang[::12], r[::12]):
        rr = r_ if np.isfinite(r_) else 25
        ax.plot([pos[0], pos[0] + rr * np.cos(a_)], [pos[1], pos[1] + rr * np.sin(a_)], c=["#1f77b4", "#2ca02c"][k], lw=0.3, alpha=0.5)
    ax.scatter(hx, hy, s=3, c=["#1f77b4", "#2ca02c"][k], label=f"2D safety LiDAR #{k+1} (270°) hits")
# safety fields
d_stop = stopping_distance(V)
ax.add_patch(Polygon(field_polygon(X, Y, TH, d_stop + 1.5, 1.3), fc="yellow", alpha=0.35, ec="goldenrod", label="warning field (slow down)"))
ax.add_patch(Polygon(field_polygon(X, Y, TH, d_stop, 1.1), fc="red", alpha=0.35, ec="red", label=f"protective field (stop), {d_stop:.2f} m @ {V} m/s"))
# 3D camera FOV
ax.add_patch(Wedge((X + 0.6, Y), 4.0, -43, 43, fc="purple", alpha=0.12, ec="purple", label="3D camera FOV (~86°, ~4 m)"))
ax.add_patch(Polygon(corners, fc="#222", ec="k"))
ax.annotate("", xy=(X + 0.9, Y), xytext=(X - 0.2, Y), arrowprops=dict(arrowstyle="->", color="white", lw=2))
ax.text(X - 0.7, Y - 1.0, "AMR", fontsize=9)
ax.set_title("Logistics AMR in a warehouse (top view): corner safety LiDARs, 3D camera, safety fields")
ax.legend(loc="upper right", fontsize=8, framealpha=0.9)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "amr_01_layout_scan.png"), dpi=110)
plt.close(fig)

# ---------------------------------------------------------------------------------------
# 2. Safety field switching with speed
# ---------------------------------------------------------------------------------------
fig, axs = plt.subplots(1, 3, figsize=(15, 3.6))
for ax, v in zip(axs, [0.3, 1.0, 2.0]):
    ax.set_facecolor("#f4f4f4")
    d = stopping_distance(v)
    ax.add_patch(Polygon(field_polygon(0, 0, 0, d + 0.5 + v, 1.3), fc="yellow", alpha=0.45, ec="goldenrod"))
    ax.add_patch(Polygon(field_polygon(0, 0, 0, d, 1.1), fc="red", alpha=0.45, ec="red"))
    ax.add_patch(Polygon(amr_corners(0, 0, 0), fc="#222"))
    ax.set_xlim(-1, 7.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_aspect("equal")
    ax.set_title(f"v = {v} m/s → protective {d:.2f} m")
    ax.set_xlabel("forward [m]")
fig.suptitle("Field switching: stop distance = v·t_response + v²/(2·a_brake) + margin   (t=0.3 s, a=1.0 m/s², margin 0.2 m)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "amr_02_safety_fields.png"), dpi=110)
plt.close(fig)

# ---------------------------------------------------------------------------------------
# 3. Odometry drift vs corrected localization along a loop path
# ---------------------------------------------------------------------------------------
waypts = np.array([[2.0, 7.0], [21.5, 7.0], [21.5, 1.0], [2.0, 1.0], [2.0, 7.0], [21.5, 7.0], [21.5, 13.0], [2.0, 13.0], [2.0, 7.0]])
path = []
for a, b in zip(waypts[:-1], waypts[1:]):
    n = int(np.linalg.norm(b - a) / 0.1)
    path += list(a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None])
path = np.array(path + [waypts[-1]])
headings = np.arctan2(np.gradient(path[:, 1]), np.gradient(path[:, 0]))
# wheel odometry: integrate noisy increments with small heading bias (wheel radius mismatch / slip)
odo = [path[0].copy()]
th_odo = headings[0]
for k in range(1, len(path)):
    ds = np.linalg.norm(path[k] - path[k - 1]) * (1 + rng.normal(0, 0.01))
    dth = np.arctan2(np.sin(headings[k] - headings[k - 1]), np.cos(headings[k] - headings[k - 1]))
    th_odo += dth * 1.005 + 0.0002 + rng.normal(0, 0.001)
    odo.append(odo[-1] + ds * np.array([np.cos(th_odo), np.sin(th_odo)]))
odo = np.array(odo)
corrected = path + rng.normal(0, 0.04, path.shape)  # scan matching / AMCL: bounded small error
fig, ax = plt.subplots(figsize=(12, 7))
draw_map(ax, show_dynamic=False)
ax.plot(path[:, 0], path[:, 1], "k-", lw=2, label="ground truth")
ax.plot(odo[:, 0], odo[:, 1], "r--", lw=1.5, label="wheel odometry + IMU only (drift grows)")
ax.plot(corrected[:, 0], corrected[:, 1], "-", c="#1f77b4", lw=1, alpha=0.8, label="LiDAR localization (AMCL / scan matching)")
err_end = np.linalg.norm(odo[-1] - path[-1])
ax.set_title(f"Localization: odometry drift after {len(path) * 0.1:.0f} m driven = {err_end:.2f} m;  LiDAR-corrected stays ≈ cm level")
ax.legend(loc="upper right", fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "amr_03_odometry_drift.png"), dpi=110)
plt.close(fig)

# ---------------------------------------------------------------------------------------
# 4. Occupancy grid mapping with odometry poses vs corrected poses
# ---------------------------------------------------------------------------------------
RES = 0.1
NX, NY = int(W / RES), int(H / RES)
STATIC = segments(RECTS)


def build_map(poses_est, poses_true, ths_est, ths_true):
    logodds = np.zeros((NY, NX))
    ang_rel = np.radians(np.linspace(-135, 135, 271))
    for k in range(0, len(poses_true), 8):
        r = raycast(poses_true[k], ths_true[k] + ang_rel, max_r=12, segs=STATIC)  # measured from the true pose
        r = r + rng.normal(0, 0.02, r.shape)
        for a, rr in zip(ths_est[k] + ang_rel, r):  # but drawn at the estimated pose
            hit = np.isfinite(rr)
            rr = rr if hit else 12.0
            n = int(rr / RES)
            xs = poses_est[k][0] + np.arange(n) * RES * np.cos(a)
            ys = poses_est[k][1] + np.arange(n) * RES * np.sin(a)
            ix, iy = (xs / RES).astype(int), (ys / RES).astype(int)
            m = (ix >= 0) & (ix < NX) & (iy >= 0) & (iy < NY)
            logodds[iy[m], ix[m]] -= 0.4  # free
            if hit:
                hx = int((poses_est[k][0] + rr * np.cos(a)) / RES)
                hy = int((poses_est[k][1] + rr * np.sin(a)) / RES)
                if 0 <= hx < NX and 0 <= hy < NY:
                    logodds[hy, hx] += 0.9  # occupied
    return 1 / (1 + np.exp(-logodds))


th_odo_arr = np.arctan2(np.gradient(odo[:, 1]), np.gradient(odo[:, 0]))
m_odo = build_map(odo, path, th_odo_arr, headings)
m_cor = build_map(corrected, path, headings, headings)
fig, axs = plt.subplots(1, 2, figsize=(15, 5))
for ax, mm, t in [(axs[0], m_odo, "Map built with drifting odometry poses (walls double, shelves smeared)"),
                  (axs[1], m_cor, "Map built with corrected poses (SLAM): clean occupancy grid")]:
    ax.imshow(1 - mm, origin="lower", cmap="gray", extent=(0, W, 0, H), vmin=0, vmax=1)
    ax.set_title(t, fontsize=10)
    ax.set_xlabel("x [m]")
fig.suptitle("Occupancy grid mapping (white = free, black = occupied, gray = unknown)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "amr_04_occupancy_map.png"), dpi=110)
plt.close(fig)

# ---------------------------------------------------------------------------------------
# 5. Side view: overhanging obstacle
# ---------------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 4))
ax.add_patch(Rectangle((0, 0.05), 1.2, 0.35, fc="#222"))  # AMR body
ax.add_patch(Rectangle((0.15, 0), 0.15, 0.1, fc="k"))
ax.add_patch(Rectangle((0.9, 0), 0.15, 0.1, fc="k"))
ax.add_patch(Rectangle((0.0, 0.4), 1.2, 0.3, fc="#c8a165", ec="k"))  # load on top
# forklift forks / table edge sticking out at 0.9 m height
ax.add_patch(Rectangle((3.0, 0.85), 1.5, 0.08, fc="#555"))
ax.add_patch(Rectangle((4.5, 0.0), 0.15, 1.6, fc="#555"))
ax.text(3.1, 1.0, "overhanging obstacle\n(table top / raised forks, 0.85 m)", fontsize=8)
# 2D lidar plane
ax.plot([1.2, 6.0], [0.2, 0.2], c="#1f77b4", lw=2)
ax.text(1.4, 0.25, "2D LiDAR scan plane (0.2 m)", color="#1f77b4", fontsize=8)
ax.scatter([4.5], [0.2], c="#1f77b4", s=30, zorder=5)
ax.text(4.7, 0.05, "2D LiDAR hits only the leg", color="#1f77b4", fontsize=8)
# 3D camera frustum
cam = (1.15, 0.55)
for ang in np.radians(np.linspace(-30, 30, 9)):
    ax.plot([cam[0], cam[0] + 4 * np.cos(ang)], [cam[1], cam[1] + 4 * np.sin(ang)], c="purple", lw=0.5, alpha=0.6)
ax.scatter([3.0, 3.2, 3.4], [0.85, 0.85, 0.85], c="purple", s=25, zorder=5)
ax.text(1.6, 1.55, "3D camera (ToF / stereo) sees the overhang → AMR with a tall load must stop", color="purple", fontsize=8)
ax.set_xlim(-0.2, 6.2)
ax.set_ylim(0, 2.0)
ax.set_aspect("equal")
ax.set_xlabel("forward [m]")
ax.set_ylabel("height [m]")
ax.set_title("Side view: why AMRs add 3D cameras on top of 2D safety LiDARs")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "amr_05_overhang_side.png"), dpi=110)
plt.close(fig)
print("saved to", os.path.abspath(OUT))
