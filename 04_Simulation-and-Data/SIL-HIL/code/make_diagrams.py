#!/usr/bin/env python3
"""
make_diagrams.py  —  SIL / HIL / 실제 시험 구조를 한 장의 그림으로 그립니다.

실행 (Ubuntu, 저장소 최상위):
  .venv/bin/python 04_Simulation-and-Data/SIL-HIL/code/make_diagrams.py
결과: ../images/sil_00_architecture.png
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUT, exist_ok=True)

REAL, SIM, PC, HW = "#2ca02c", "#9467bd", "#dbe9f6", "#fde2c8"


def box(ax, x, y, w, h, text, fc, ec="k", fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", fc=fc, ec=ec, lw=1.5))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")


def arrow(ax, x0, y0, x1, y1, text="", color="k"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=14, color=color, lw=1.5))
    if text:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 0.04, text, ha="center", fontsize=8, color=color)


fig, axs = plt.subplots(1, 3, figsize=(18, 6.2))
titles = ["SIL: Software-in-the-Loop", "HIL: Hardware-in-the-Loop", "Real-world test"]
for ax, title in zip(axs, titles):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title(title, fontsize=14, weight="bold")

# ---- SIL: one PC contains both ----
ax = axs[0]
ax.add_patch(FancyBboxPatch((0.03, 0.12), 0.94, 0.74, boxstyle="round,pad=0.01", fc=PC, ec="#1f77b4", lw=2))
ax.text(0.5, 0.82, "Development PC (one computer)", ha="center", fontsize=10, color="#1f77b4", weight="bold")
box(ax, 0.07, 0.35, 0.36, 0.3, "REAL software\n(ROS 2 nodes:\ndriving, AI)", "white", ec=REAL, fs=10, bold=True)
box(ax, 0.57, 0.35, 0.36, 0.3, "SIMULATED\nrobot + world\n(Isaac Sim)", "white", ec=SIM, fs=10, bold=True)
arrow(ax, 0.43, 0.56, 0.57, 0.56, "/cmd_vel", "k")
arrow(ax, 0.57, 0.44, 0.43, 0.44, "/odom, /image", "k")
ax.text(0.5, 0.04, "checks: is the LOGIC right? (bugs, corner cases)\nnot visible: real speed, memory, network delay", ha="center", fontsize=9)

# ---- HIL: two machines over network ----
ax = axs[1]
ax.add_patch(FancyBboxPatch((0.02, 0.25), 0.42, 0.55, boxstyle="round,pad=0.01", fc=PC, ec="#1f77b4", lw=2))
ax.text(0.23, 0.76, "Simulator PC", ha="center", fontsize=10, color="#1f77b4", weight="bold")
box(ax, 0.05, 0.36, 0.36, 0.3, "SIMULATED\nrobot + world\n(Isaac Sim)", "white", ec=SIM, fs=10, bold=True)
ax.add_patch(FancyBboxPatch((0.56, 0.25), 0.42, 0.55, boxstyle="round,pad=0.01", fc=HW, ec="#d35400", lw=2))
ax.text(0.77, 0.72, "REAL robot computer (Jetson)", ha="center", fontsize=10, color="#d35400", weight="bold")
box(ax, 0.59, 0.36, 0.36, 0.3, "REAL software\n(same ROS 2 nodes)", "white", ec=REAL, fs=10, bold=True)
arrow(ax, 0.41, 0.58, 0.59, 0.58, "sensor data", "k")
arrow(ax, 0.59, 0.44, 0.41, 0.44, "commands", "k")
ax.text(0.5, 0.2, "connected by wired LAN (ROS 2 topics)", ha="center", fontsize=9, color="gray")
ax.text(0.5, 0.06, "checks: does it run ON THE REAL HARDWARE?\nFPS, memory, power, heat, network latency", ha="center", fontsize=9)

# ---- Real ----
ax = axs[2]
ax.add_patch(FancyBboxPatch((0.15, 0.2), 0.7, 0.62, boxstyle="round,pad=0.01", fc="#e8f5e9", ec=REAL, lw=2))
ax.text(0.5, 0.78, "Real robot", ha="center", fontsize=10, color=REAL, weight="bold")
box(ax, 0.22, 0.5, 0.56, 0.18, "REAL software on REAL computer (Jetson)", "white", ec=REAL, fs=9, bold=True)
box(ax, 0.22, 0.26, 0.56, 0.18, "REAL motors, sensors, floor, people", "white", ec=REAL, fs=9, bold=True)
arrow(ax, 0.42, 0.5, 0.42, 0.44)
arrow(ax, 0.58, 0.44, 0.58, 0.5)
ax.text(0.5, 0.06, "checks: everything (final)\nmost expensive, slowest, risky", ha="center", fontsize=9)

fig.text(0.5, 0.005, "left -> right: closer to reality, but more expensive / slower / riskier. Catch as many problems as possible on the left.",
         ha="center", fontsize=10, style="italic")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(os.path.join(OUT, "sil_00_architecture.png"), dpi=110)
print("saved", os.path.join(OUT, "sil_00_architecture.png"))
