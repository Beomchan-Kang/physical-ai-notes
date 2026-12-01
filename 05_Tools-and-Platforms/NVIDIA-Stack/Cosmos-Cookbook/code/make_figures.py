#!/usr/bin/env python3
"""
make_figures.py — Cosmos Cookbook 노트용 그림 2장 생성

  ../images/cosmos_01_model_map.png       : Cosmos 모델 4종이 하는 일 (입력 → 출력) 과 Cookbook 작업 유형
  ../images/cosmos_03_isaac_pipeline.png  : Isaac Sim/Lab → Curator → Transfer/Predict → Reason(판정) → 학습

(cosmos_02_controls_preview.png 는 control_tools.py demo 가 만든 그림)

실행 (Ubuntu, 저장소 최상위):  .venv/bin/python 05_Tools-and-Platforms/NVIDIA-Stack/Cosmos-Cookbook/code/make_figures.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images")
os.makedirs(OUT, exist_ok=True)


def box(ax, x, y, w, h, title, body, color, fs=10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15",
                                fc=color, ec="#333333", lw=1.2))
    ax.text(x + w / 2, y + h - 0.28, title, ha="center", va="top", fontsize=fs + 2, weight="bold")
    ax.text(x + w / 2, y + h - 0.75, body, ha="center", va="top", fontsize=fs, linespacing=1.4)


def arrow(ax, x0, y0, x1, y1, text=""):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=18, lw=1.6, color="#444444"))
    if text:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 0.18, text, ha="center", fontsize=9, color="#444444")


# ---------------------------------------------------------------- 1. model map
fig, ax = plt.subplots(figsize=(16, 7.2))
ax.set_xlim(0, 16); ax.set_ylim(0, 7.2); ax.axis("off")
ax.text(8, 6.95, "NVIDIA Cosmos World Foundation Models (as used in the Cosmos Cookbook)", ha="center",
        fontsize=15, weight="bold")
models = [
    (0.3, "Cosmos Curator", "IN : raw video (TB~PB)\nOUT: clean clips + captions\n      + embeddings\n\n'filter / split / caption'\n= data for training", "#eeeeee"),
    (4.2, "Cosmos Predict 2 / 2.5", "IN : text / image / video\n      (+ robot action)\nOUT: future video\n\n'what happens next?'\n= world simulator, policy", "#dbe9f6"),
    (8.1, "Cosmos Transfer 1 / 2.5", "IN : video + controls\n      (edge, depth, seg, vis)\n      + text prompt\nOUT: new-looking video,\n      same structure\n= Sim2Real, augmentation", "#dff0d8"),
    (12.0, "Cosmos Reason 1 / 2", "IN : video / image + question\nOUT: text answer\n      (with <think> reasoning)\n\n'is this physically OK?'\n= VLM, critic, reward", "#fcefd4"),
]
for x, t, b, c in models:
    box(ax, x, 2.9, 3.7, 3.6, t, b, c)
ax.text(8, 2.45, "Cookbook recipe types (docs/recipes/)", ha="center", fontsize=12, weight="bold")
kinds = [
    (0.3, "inference/", "use a released model as-is\n(prompt + config only)", "#f5f5f5"),
    (4.2, "post_training/", "fine-tune / LoRA / SFT on\nyour domain data (4~8 GPUs)", "#f5f5f5"),
    (8.1, "data_curation/", "Curator, embedding clusters,\noutlier detection, encoding", "#f5f5f5"),
    (12.0, "end2end/", "several models chained:\nGR00T-Dreams, Smart City SDG", "#f5f5f5"),
]
for x, t, b, c in kinds:
    box(ax, x, 0.2, 3.7, 1.9, t, b, c, fs=10)
fig.savefig(f"{OUT}/cosmos_01_model_map.png", dpi=110, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- 3. Isaac pipeline
fig, ax = plt.subplots(figsize=(17, 5.6))
ax.set_xlim(0, 17); ax.set_ylim(0, 5.6); ax.axis("off")
ax.text(8.5, 5.35, "Isaac Sim / Isaac Lab  x  Cosmos : synthetic data loop", ha="center", fontsize=15, weight="bold")
steps = [
    (0.2, "1. Isaac Sim / Lab", "scene + robot + camera\nRGB, depth, seg (GT)\nReplicator, MobilityGen,\nIsaac Lab Mimic demos", "#e8e8f8"),
    (3.6, "2. Controls", "edge = Canny(RGB)\ndepth -> 0..255\nseg ids -> colors / mask\nspec.json (weights)", "#dbe9f6"),
    (7.0, "3. Cosmos Transfer 2.5", "same motion & layout,\nNEW look: weather,\nlighting, textures, real\n(x N prompts = N variants)", "#dff0d8"),
    (10.4, "4. Cosmos Reason 2", "'Is this video physically\nplausible? Does the robot\ncomplete the task?'\n-> keep / reject", "#fcefd4"),
    (13.8, "5. Train & test", "perception (detector,\nsegmentation), policy\n(GR00T, Isaac Lab RL/IL)\n-> back to Isaac for eval", "#f8e0e0"),
]
for x, t, b, c in steps:
    box(ax, x, 1.4, 3.0, 3.4, t, b, c)
for x in [3.2, 6.6, 10.0, 13.4]:
    arrow(ax, x, 3.1, x + 0.4, 3.1)
ax.text(8.5, 0.75, "Labels from step 1 stay valid after step 3 (structure is kept) -> photoreal images with FREE ground truth.",
        ha="center", fontsize=11, style="italic")
ax.text(8.5, 0.25, "Alternative to step 3: Cosmos Predict 2.5 (post-trained) generates NEW trajectories (GR00T-Dreams) or acts as a policy (Cosmos Policy).",
        ha="center", fontsize=10, color="#555555")
fig.savefig(f"{OUT}/cosmos_03_isaac_pipeline.png", dpi=110, bbox_inches="tight")
plt.close(fig)
print("[OK] figures ->", os.path.abspath(OUT))
