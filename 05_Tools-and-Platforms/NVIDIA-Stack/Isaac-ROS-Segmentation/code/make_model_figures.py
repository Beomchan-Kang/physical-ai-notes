#!/usr/bin/env python3
"""
make_model_figures.py — vanilla U-Net vs ShuffleSeg 비교 노트(08)용 그림

  ../images/seg_03_conv_params.png    : 3x3 합성곱 한 층의 가중치 수 — 일반 / 그룹 / depthwise separable
  ../images/seg_04_channel_shuffle.png: 채널 셔플이 하는 일 (그룹끼리 정보 섞기)
  ../images/seg_05_unet_vs_shuffleseg.png: 두 구조를 블록으로 비교한 개념도

실행 (Ubuntu, 저장소 최상위):
  .venv/bin/python 05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/code/make_model_figures.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- 1. params per layer
C = 128
std = 3 * 3 * C * C
grp = std // 4
dw = 3 * 3 * C
pw = C * C
names = ["standard 3x3 conv", "group conv (g=4)", "depthwise 3x3\n+ pointwise 1x1"]
vals = [std, grp, dw + pw]
fig, ax = plt.subplots(figsize=(8.5, 4.4))
bars = ax.bar(names, vals, color=["#7f7f7f", "#1f77b4", "#2ca02c"])
ax.bar([names[2]], [dw], color="#98df8a", label=f"depthwise part {dw:,}")
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v * 1.02, f"{v:,}\n(x{std / v:.1f} fewer)" if v != std else f"{v:,}",
            ha="center", fontsize=10)
ax.set_ylabel("weights in one layer")
ax.set_ylim(0, std * 1.25)
ax.set_title(f"One layer, {C} -> {C} channels: how many weights?  (fewer weights = fewer multiplications)",
             fontsize=10.5)
ax.legend(loc="upper right", fontsize=9)
ax.grid(axis="y", alpha=0.3)
fig.savefig(os.path.join(OUT, "seg_03_conv_params.png"), dpi=130, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- 2. channel shuffle
fig, ax = plt.subplots(figsize=(10, 3.6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 3.6)
ax.axis("off")
cols = {"a": "#aec7e8", "b": "#ffbb78"}
before = ["a1", "a2", "a3", "b1", "b2", "b3"]
after = ["a1", "b1", "a2", "b2", "a3", "b3"]
for i, n in enumerate(before):
    ax.add_patch(Rectangle((0.6 + i * 0.55, 2.3), 0.5, 0.6, fc=cols[n[0]], ec="k"))
    ax.text(0.85 + i * 0.55, 2.6, n, ha="center", va="center", fontsize=10)
for i, n in enumerate(after):
    ax.add_patch(Rectangle((6.0 + i * 0.55, 2.3), 0.5, 0.6, fc=cols[n[0]], ec="k"))
    ax.text(6.25 + i * 0.55, 2.6, n, ha="center", va="center", fontsize=10)
ax.text(1.95, 3.15, "after group conv: group A | group B", ha="center", fontsize=10)
ax.text(7.35, 3.15, "after channel shuffle", ha="center", fontsize=10)
ax.add_patch(FancyArrowPatch((4.1, 2.6), (5.8, 2.6), arrowstyle="-|>", mutation_scale=18, lw=2))
ax.text(4.95, 2.85, "reshape (2,3)\n-> transpose\n-> flatten", ha="center", va="bottom", fontsize=8.5)
ax.text(5.0, 1.3, "Group conv: group A only looks at A channels, group B only at B (cheap, but they never talk).\n"
        "Shuffle interleaves the channels, so the NEXT group conv sees both A and B.\n"
        "This is the trick of ShuffleNet, the encoder used by ShuffleSeg.", ha="center", fontsize=9.5)
fig.savefig(os.path.join(OUT, "seg_04_channel_shuffle.png"), dpi=130, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- 3. structure comparison
fig, axs = plt.subplots(1, 2, figsize=(14, 5.2))
for ax in axs:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")


def unet(ax, title, enc_color, enc_label, widths, note):
    ax.text(5, 5.7, title, ha="center", fontsize=12, weight="bold")
    ys = [4.6, 3.6, 2.6, 1.6]
    for i, (y, w) in enumerate(zip(ys, widths)):
        ax.add_patch(FancyBboxPatch((0.6 + i * 0.35, y), w, 0.6, boxstyle="round,pad=0.02", fc=enc_color, ec="k"))
        ax.add_patch(FancyBboxPatch((9.4 - i * 0.35 - w, y), w, 0.6, boxstyle="round,pad=0.02", fc="#fdd0a2", ec="k"))
        if i < 3:
            ax.add_patch(FancyArrowPatch((0.6 + i * 0.35 + w + 0.1, y + 0.3), (9.3 - i * 0.35 - w, y + 0.3),
                                         arrowstyle="-|>", mutation_scale=10, lw=1, ls="--", color="#555"))
    ax.text(1.8, 1.0, enc_label, ha="center", fontsize=9)
    ax.text(8.2, 1.0, "decoder (upsample)", ha="center", fontsize=9)
    ax.text(5, 4.95, "skip connections (copy details)", ha="center", fontsize=8.5, color="#555")
    ax.text(5, 0.3, note, ha="center", fontsize=9)


unet(axs[0], "vanilla U-Net (PeopleSemSegNet vanilla)", "#c6dbef", "encoder: plain conv blocks",
     [1.9, 1.7, 1.5, 1.3], "wide plain conv layers: more weights, finer edges, slower")
unet(axs[1], "ShuffleSeg (PeopleSemSegNet shuffleseg)", "#c7e9c0", "encoder: ShuffleNet units\n(group conv + shuffle + depthwise)",
     [1.0, 0.9, 0.8, 0.7], "light encoder: far fewer multiplications, fast on Jetson, edges a bit coarser")
fig.savefig(os.path.join(OUT, "seg_05_unet_vs_shuffleseg.png"), dpi=130, bbox_inches="tight")
plt.close(fig)

print("saved figures to", os.path.abspath(OUT))
