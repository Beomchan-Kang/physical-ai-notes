#!/usr/bin/env python3
"""
make_figures.py — 이 실습 노트의 그림을 만든다 (ROS 2 필요 없음, numpy + matplotlib 만 필요)

  ../images/psc_01_pipeline.png         : 전체 구조 (카메라 → UNet → mask_counter → speed_controller → 로봇)
  ../images/psc_02_ratio_vs_distance.png: 거리에 따른 사람 비율 (핀홀 카메라 가정) + 5 % / 15 % 문턱
  ../images/psc_03_closed_loop_run.png  : fake_robot_world 로 실제 ROS 2 에서 돌린 기록 (sample_run.csv)
  ../images/psc_04_hysteresis.png       : 문턱 근처에서 흔들리는 값 — 단순 비교 vs 히스테리시스+연속 프레임
  ../images/psc_05_stopping_distance.png: 속도 · 지연에 따른 정지 거리

실행 (Ubuntu, 저장소 최상위 폴더에서):
  .venv/bin/python 08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/code/make_figures.py
"""
import ast
import csv
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "images")
os.makedirs(OUT, exist_ok=True)


def load_pure(filename, names):
    """ROS 없이도 쓸 수 있게, 파이썬 파일에서 순수 계산 부분(클래스·함수)만 꺼내 온다."""
    src = open(os.path.join(HERE, filename), encoding="utf-8").read()
    tree = ast.parse(src)
    ns = {"GO": 0, "SLOW": 1, "STOP": 2}
    for node in tree.body:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name in names:
            exec(compile(ast.Module([node], []), filename, "exec"), ns)
    return ns


HintDecider = load_pure("mask_counter.py", ["HintDecider"])["HintDecider"]
ramp = load_pure("speed_controller.py", ["ramp"])["ramp"]

W, H = 960, 544


def person_ratio(d, hfov_deg=90.0, cam_h=0.5, person_h=1.7, person_w=0.35):
    """fake_robot_world.py 의 person_box 와 같은 공식."""
    d = max(d, 0.05)
    f = (W / 2) / math.tan(math.radians(hfov_deg) / 2)
    half_w = f * (person_w / 2) / d
    x0, x1 = max(0, W / 2 - half_w), min(W, W / 2 + half_w)
    y0, y1 = max(0, H / 2 - f * (person_h - cam_h) / d), min(H, H / 2 + f * cam_h / d)
    return max(0, x1 - x0) * max(0, y1 - y0) / (W * H)


# ---------------------------------------------------------------- 1. pipeline
fig, ax = plt.subplots(figsize=(17, 4.6))
ax.set_xlim(0, 17)
ax.set_ylim(0, 4.6)
ax.axis("off")
boxes = [
    (0.1, "Isaac Sim camera", "Nova Carter front camera\n/front_stereo_camera/left/\nimage_rect_color", "#eeeeee"),
    (3.5, "Isaac ROS U-Net\n(terminal 2)", "PeopleSemSegNet\nvanilla or shuffleseg\n-> /unet/raw_segmentation_mask", "#dbe9f6"),
    (6.9, "mask_counter.py\n(terminal 3)", "person pixel ratio\n>5% SLOW, >15% STOP\n-> /speed_hint, /person_ratio", "#dff0d8"),
    (10.3, "speed_controller.py\n(terminal 4)", "GO 0.5 / SLOW 0.2 / STOP 0 m/s\naccel limit, 1 s watchdog\n-> /cmd_vel (20 Hz)", "#fcf3cf"),
    (13.7, "Nova Carter\n(OmniGraph, day 5)", "ROS2 Subscribe Twist\n-> Differential Controller\n-> wheels", "#f9d6d5"),
]
for x, title, body, c in boxes:
    ax.add_patch(FancyBboxPatch((x, 1.0), 3.0, 2.6, boxstyle="round,pad=0.05", fc=c, ec="k", lw=1.3))
    ax.text(x + 1.5, 3.1, title, ha="center", va="center", fontsize=10.5, weight="bold")
    ax.text(x + 1.5, 1.9, body, ha="center", va="center", fontsize=8.8)
for x in [3.1, 6.5, 9.9, 13.3]:
    ax.add_patch(FancyArrowPatch((x, 2.3), (x + 0.4, 2.3), arrowstyle="-|>", mutation_scale=16, lw=1.8))
ax.annotate("", xy=(1.6, 0.85), xytext=(15.2, 0.85),
            arrowprops=dict(arrowstyle="-|>", lw=1.4, ls="--", color="#555"))
ax.text(8.4, 0.45, "robot moves -> person looks bigger in the camera -> ratio goes up (closed loop)",
        ha="center", fontsize=9.5, color="#333")
ax.text(8.5, 4.25, "Person-aware speed control: camera -> segmentation -> decision -> speed command",
        ha="center", fontsize=12, weight="bold")
fig.savefig(os.path.join(OUT, "psc_01_pipeline.png"), dpi=130, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- 2. ratio vs distance
d = np.linspace(0.6, 6.0, 300)
r = np.array([person_ratio(x) for x in d]) * 100
fig, ax = plt.subplots(figsize=(8.5, 4.6))
ax.plot(d, r, lw=2.2, color="#1f77b4", label="person pixel ratio (pinhole model)")
for th, name, col in [(5, "SLOW 5%", "#ff7f0e"), (15, "STOP 15%", "#d62728")]:
    ax.axhline(th, ls="--", color=col, lw=1.3)
    dd = d[np.argmin(np.abs(r - th))]
    ax.plot(dd, th, "o", color=col)
    ax.annotate(f"{name}  at about {dd:.2f} m", (dd, th), xytext=(dd + 0.5, th + 3),
                arrowprops=dict(arrowstyle="->", color=col), color=col, fontsize=10)
ax.set_xlabel("distance robot camera -> person (m)")
ax.set_ylabel("person pixels / all pixels (%)")
ax.set_title("Closer person = bigger ratio (area ~ 1/distance^2)\n"
             "assumed: HFOV 90 deg, camera height 0.5 m, person 1.7 m x 0.35 m, image 960x544", fontsize=10)
ax.grid(alpha=0.3)
ax.legend(loc="upper right")
fig.savefig(os.path.join(OUT, "psc_02_ratio_vs_distance.png"), dpi=130, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- 3. closed-loop run (real ROS 2 data)
rows = list(csv.DictReader(open(os.path.join(HERE, "sample_run.csv"))))
t = np.array([float(x["t"]) for x in rows])
gap = np.array([float(x["gap_m"]) for x in rows])
ratio = np.array([float(x["person_ratio"]) for x in rows]) * 100
v = np.array([float(x["v_mps"]) for x in rows])
hint = [x["hint"] for x in rows]
here = np.array([int(x["person_here"]) for x in rows])
colors = {"GO": "#d9f2d9", "SLOW": "#ffe8c2", "STOP": "#f7c6c6", "-": "#eeeeee"}

fig, axs = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
for a in axs:
    start = 0
    for i in range(1, len(t) + 1):
        if i == len(t) or hint[i] != hint[start]:
            a.axvspan(t[start], t[min(i, len(t) - 1)], color=colors.get(hint[start], "#eee"), lw=0)
            start = i
axs[0].plot(t, np.where(here == 1, gap, np.nan), lw=2, color="k")
axs[0].set_ylabel("distance to person (m)")
leave_t = t[np.argmax(here == 0)]
axs[0].axvline(leave_t, color="purple", ls=":", lw=1.5)
axs[0].text(leave_t + 0.2, 4.5, "person steps aside", color="purple")
axs[1].plot(t, ratio, lw=2, color="#1f77b4")
axs[1].axhline(5, ls="--", color="#ff7f0e")
axs[1].axhline(15, ls="--", color="#d62728")
axs[1].set_ylabel("person ratio (%)")
axs[2].plot(t, v, lw=2, color="#2ca02c")
axs[2].set_ylabel("/cmd_vel linear.x (m/s)")
axs[2].set_xlabel("time (s)")
for a in axs:
    a.grid(alpha=0.3)
axs[0].set_title("Real ROS 2 Jazzy run: fake_robot_world + mask_counter + speed_controller\n"
                 "background color = /speed_hint (green GO, orange SLOW, red STOP)", fontsize=10.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "psc_03_closed_loop_run.png"), dpi=130, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- 4. hysteresis
rng = np.random.default_rng(3)
base = np.concatenate([np.linspace(0.03, 0.052, 60), np.full(30, 0.052), np.linspace(0.052, 0.025, 30), np.full(30, 0.025)])
n = len(base)
noisy = base + rng.normal(0, 0.004, n)
simple = (noisy > 0.05).astype(int)
dec = HintDecider(0.05, 1.0, 0.01, 2, 10)
smart = np.array([dec.update(x) for x in noisy])
fig, axs = plt.subplots(3, 1, figsize=(10, 6.5), sharex=True)
axs[0].plot(noisy * 100, color="#1f77b4", lw=1.4)
axs[0].axhline(5, ls="--", color="#ff7f0e", label="SLOW threshold 5%")
axs[0].axhline(4, ls=":", color="#888", label="release level 4% (5% - hysteresis 1%p)")
axs[0].set_ylabel("ratio (%)")
axs[0].legend(fontsize=8, loc="upper left")
axs[1].step(range(n), simple, where="post", color="#d62728")
axs[1].set_ylabel("simple\n(1 = SLOW)")
axs[1].set_title(f"simple 'ratio > 5%': hint changes {int(np.sum(np.diff(simple) != 0))} times", fontsize=10)
axs[2].step(range(n), smart, where="post", color="#2ca02c")
axs[2].set_ylabel("hysteresis +\nframes (1 = SLOW)")
axs[2].set_title(f"hysteresis 1%p + up 2 / down 10 frames: hint changes {int(np.sum(np.diff(smart) != 0))} times",
                 fontsize=10)
axs[2].set_xlabel("frame number (about 20 frames per second)")
for a in axs:
    a.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "psc_04_hysteresis.png"), dpi=130, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- 5. stopping distance
lat = np.linspace(0, 0.5, 100)
fig, ax = plt.subplots(figsize=(8.5, 4.6))
for speed, col in [(0.2, "#2ca02c"), (0.5, "#ff7f0e"), (1.0, "#d62728")]:
    for brake, ls in [(1.5, "-"), (0.6, ":")]:
        dist = speed * lat + speed ** 2 / (2 * brake)
        ax.plot(lat * 1000, dist * 100, ls=ls, color=col, lw=2,
                label=f"v={speed} m/s, brake {brake} m/s^2")
ax.axvline(67, color="k", ls="--", lw=1)
ax.text(70, ax.get_ylim()[1] * 0.92, "67 ms\n(instructor PC,\nIsaac Sim)", fontsize=9)
ax.set_xlabel("total delay: camera -> /cmd_vel (ms)")
ax.set_ylabel("distance travelled after STOP decision (cm)")
ax.set_title("stopping distance = v x delay + v^2 / (2 x brake)", fontsize=11)
ax.grid(alpha=0.3)
ax.legend(fontsize=8, ncol=2)
fig.savefig(os.path.join(OUT, "psc_05_stopping_distance.png"), dpi=130, bbox_inches="tight")
plt.close(fig)

print("saved figures to", os.path.abspath(OUT))
