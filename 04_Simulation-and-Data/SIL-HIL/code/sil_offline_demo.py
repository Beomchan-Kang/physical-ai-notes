#!/usr/bin/env python3
"""
sil_offline_demo.py  —  ROS 2 없이 SIL 의 생각을 체험하는 데모 (그림 생성)

같은 "로봇 소프트웨어"(SquareLogic) 를 여러 가상 조건에서 돌려 봅니다.
  1) 이상적인 시뮬레이션        : 잡음·지연 없음
  2) 센서 잡음 (odom ±2 cm)      : 위치 측정이 흔들림
  3) 통신 지연 (150 ms)          : HIL 에서 네트워크 지연이 생긴 상황
  4) 바퀴 미끄러짐 (회전 15% 부족) : 바닥이 미끄러운 상황
→ 실제 로봇 없이도 "이 소프트웨어가 어떤 조건에서 망가지는지" 미리 찾을 수 있다 = SIL 의 가치

실행 (Ubuntu, 저장소 최상위에서):
  ./tools/setup_linux.sh        # 처음 한 번
  .venv/bin/python 04_Simulation-and-Data/SIL-HIL/code/sil_offline_demo.py
"""

import math
import os
import random
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))
from sil_logic import SquareLogic, unicycle_step  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUT, exist_ok=True)


def run(mode="feedback", noise=0.0, delay_s=0.0, slip=0.0, sim_hz=50, ctrl_hz=20, t_max=40.0, seed=0):
    """가상 로봇(시뮬레이터) + SquareLogic(시험받는 소프트웨어)을 함께 돌립니다."""
    random.seed(seed)
    logic = SquareLogic(side_m=1.0, lin_speed=0.3, ang_speed=0.6, mode=mode)
    x = y = yaw = 0.0
    dt = 1.0 / sim_hz
    every = sim_hz // ctrl_hz                    # 시뮬레이션 몇 스텝마다 소프트웨어가 판단하나
    delay_steps = int(delay_s * sim_hz)
    queue = [(0.0, 0.0)] * (delay_steps + 1)     # 명령 지연 대기열
    cmd = (0.0, 0.0)
    path, t, k, done = [(x, y)], 0.0, 0, False
    while t < t_max and not done:
        if k % every == 0:
            # 소프트웨어가 보는 위치 = 진짜 위치 + 센서 잡음
            v, w, done = logic.update(x + random.gauss(0, noise), y + random.gauss(0, noise), yaw, dt=every * dt)
            cmd = (v, w)
        queue.append(cmd)
        v, w = queue.pop(0)                      # 지연된 명령이 실제로 바퀴에 전달됨
        x, y, yaw = unicycle_step(x, y, yaw, v, w * (1.0 - slip), dt)
        path.append((x, y))
        t += dt
        k += 1
    return path, t, done


cases = [
    ("ideal", {}),
    ("odom noise ±2 cm", {"noise": 0.02}),
    ("command delay 300 ms", {"delay_s": 0.3}),
    ("wheel slip (15% less turn)", {"slip": 0.15}),
]
fig, axs = plt.subplots(2, 4, figsize=(18, 9.2))
for row, mode in enumerate(["timed", "feedback"]):
    for ax, (name, kw) in zip(axs[row], cases):
        path, t, done = run(mode=mode, **kw)
        xs, ys = zip(*path)
        ax.plot([0, 1, 1, 0, 0], [0, 0, 1, 1, 0], "k--", lw=1, label="intended 1 m square")
        ax.plot(xs, ys, lw=2, c="#d62728" if mode == "timed" else "#1f77b4", label=f"robot path ({mode})")
        ax.plot(xs[-1], ys[-1], "ko", ms=5)
        err = math.hypot(xs[-1], ys[-1])
        ax.set_title(f"[{mode}] {name}\nend error {err*100:.1f} cm", fontsize=10)
        ax.set_aspect("equal")
        ax.set_xlim(-0.7, 1.7)
        ax.set_ylim(-0.7, 1.7)
        ax.grid(alpha=0.3)
    axs[row][0].legend(loc="upper left", fontsize=8)
fig.suptitle("SIL: two versions of the robot software tested under the same virtual conditions "
             "(top: timed/open-loop, bottom: feedback/closed-loop)", fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "sil_01_square_conditions.png"), dpi=110)
plt.close(fig)

# 지연을 늘려 가며 시험: 어디서부터 망가지나?
delays = [0, 50, 100, 200, 300, 500, 800]
fig, ax = plt.subplots(figsize=(7.5, 4))
for mode, c in [("timed", "#d62728"), ("feedback", "#1f77b4")]:
    errs = [math.hypot(*run(mode=mode, delay_s=d / 1000, slip=0.05)[0][-1]) * 100 for d in delays]
    ax.plot(delays, errs, "o-", c=c, label=mode)
    print(mode, ["%.1f" % e for e in errs])
ax.set(xlabel="command delay [ms]", ylabel="final position error [cm]",
       title="Sweep in simulation (with 5% slip): how much delay can each version tolerate?")
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "sil_02_delay_sweep.png"), dpi=110)
plt.close(fig)
print("saved:", os.path.abspath(OUT))
