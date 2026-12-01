#!/usr/bin/env python3
"""
make_figures.py — Isaac ROS 영상 분할 노트용 그림 2장 생성

  ../images/seg_01_pipeline.png    : 카메라 → DNN Image Encoder → TensorRT → UNet Decoder → 마스크 (NITROS 구간 표시)
  ../images/seg_02_tasks.png       : 같은 장면에서 분류 / 검출 / 의미 분할 / 인스턴스 분할 비교 (합성 예시)

실행 (Ubuntu, 저장소 최상위):  .venv/bin/python 05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/code/make_figures.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

OUT = os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- 1. pipeline
fig, ax = plt.subplots(figsize=(17, 5.2))
ax.set_xlim(0, 17)
ax.set_ylim(0, 5.2)
ax.axis("off")
boxes = [
    (0.2, "Camera image\n(sensor_msgs/Image)", "rosbag: /image_rect 1200x632\nIsaac Sim: /front_stereo_camera/\nleft/image_rect_color 1920x1200", "#eeeeee"),
    (3.6, "DNN Image Encoder\n(isaac_ros_dnn_image_encoder)", "resize -> crop -> color convert\n-> normalize -> image to tensor\n=> 960 x 544 x 3 tensor", "#dbe9f6"),
    (7.0, "TensorRT node\n(isaac_ros_tensor_rt)", "PeopleSemSegNet engine\nmodel.plan (built for THIS GPU)\ninput_binding_names: input_1:0", "#dff0d8"),
    (10.4, "UNet Decoder\n(isaac_ros_unet)", "per-pixel class = argmax\n0 = background, 1 = person", "#fcf3cf"),
    (13.8, "Output topics", "/unet/raw_segmentation_mask\n(mono8, 960x544, values 0/1)\n/unet/colored_segmentation_mask\n(RGB, red = person)", "#f9d6d5"),
]
for x, title, body, c in boxes:
    ax.add_patch(FancyBboxPatch((x, 1.4), 3.0, 2.6, boxstyle="round,pad=0.05", fc=c, ec="k", lw=1.3))
    ax.text(x + 1.5, 3.55, title, ha="center", va="center", fontsize=10.5, weight="bold")
    ax.text(x + 1.5, 2.35, body, ha="center", va="center", fontsize=8.6)
for x in [3.2, 6.6, 10.0, 13.4]:
    ax.add_patch(FancyArrowPatch((x, 2.7), (x + 0.4, 2.7), arrowstyle="-|>", mutation_scale=16, lw=1.8))
ax.add_patch(Rectangle((3.45, 1.15), 10.15, 3.1, fill=False, ec="#2ca02c", lw=2.2, ls="--"))
ax.text(8.5, 4.5, "NITROS zone: data stays in GPU memory between Isaac ROS nodes (no CPU copy)",
        ha="center", color="#2ca02c", fontsize=11, weight="bold")
ax.text(1.7, 0.75, "your camera / rosbag / Isaac Sim\n(standard ROS 2 message)", ha="center", fontsize=9)
ax.text(15.3, 0.75, "rqt_image_view, mask_counter.py\n(standard ROS 2 message)", ha="center", fontsize=9)
ax.text(8.5, 0.3, "offline, once per PC:  model.onnx  --(TensorRT / trtexec)-->  model.plan", ha="center", fontsize=10,
        style="italic", color="#555")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "seg_01_pipeline.png"), dpi=110)
plt.close(fig)

# ---------------------------------------------------------------- 2. tasks
H, W = 200, 320
yy, xx = np.mgrid[0:H, 0:W]
img = np.zeros((H, W, 3))
img[:] = (0.75, 0.82, 0.9)
img[yy > 130] = (0.55, 0.55, 0.55)                       # floor
people = [(70, 60, 30, 110), (150, 55, 28, 100), (175, 60, 28, 100)]  # x, y, w, h (two overlap)
box = (240, 100, 55, 45)
for (x, y, w, h) in people:
    img[y:y + h, x:x + w] = (0.2, 0.3, 0.6)
    cy, cx, r = y - 10, x + w // 2, 11
    img[(yy - cy) ** 2 + (xx - cx) ** 2 < r * r] = (0.9, 0.75, 0.6)
img[box[1]:box[1] + box[3], box[0]:box[0] + box[2]] = (0.6, 0.45, 0.25)

sem = np.zeros((H, W), int)
inst = np.zeros((H, W), int)
for i, (x, y, w, h) in enumerate(people, start=1):
    region = np.zeros((H, W), bool)
    region[y:y + h, x:x + w] = True
    region |= (yy - (y - 10)) ** 2 + (xx - (x + w // 2)) ** 2 < 121
    sem[region] = 1
    inst[region] = i

fig, axs = plt.subplots(1, 4, figsize=(17, 3.8))
axs[0].imshow(img)
axs[0].set_title('Classification\n"person: yes" (one label per image)')
axs[1].imshow(img)
for (x, y, w, h) in people:
    axs[1].add_patch(Rectangle((x - 2, y - 23), w + 4, h + 25, fill=False, ec="r", lw=2))
axs[1].set_title("Detection\nbox per object (what + roughly where)")
ov = img.copy()
ov[sem == 1] = 0.4 * ov[sem == 1] + 0.6 * np.array([1, 0, 0])
axs[2].imshow(ov)
axs[2].set_title("Semantic segmentation (PeopleSemSegNet)\nlabel per pixel: overlapping people = one blob")
cols = np.array([[0, 0, 0], [1, 0, 0], [0, 0.8, 0], [1, 0.8, 0]])
ov2 = img.copy()
for i in (1, 2, 3):
    ov2[inst == i] = 0.4 * ov2[inst == i] + 0.6 * cols[i]
axs[3].imshow(ov2)
axs[3].set_title("Instance segmentation\nlabel + which person (each one separated)")
for a in axs:
    a.axis("off")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "seg_02_tasks.png"), dpi=110)
plt.close(fig)
print("saved to", os.path.abspath(OUT))
