#!/usr/bin/env python3
"""
fake_robot_world.py  —  GPU · Isaac Sim 없이 '사람 앞에서 멈추기'를 통째로 연습하는 가짜 세계 노드

[하는 일]
  - 로봇이 직선 위에 있고, 처음에는 사람(Worker)이 start_distance(6 m) 앞에 서 있다.
  - /cmd_vel 을 받아 로봇을 앞으로 움직인다 (위치 += 속도 × 시간).
  - 카메라 대신 '사람이 이 거리에서 화면에 얼마나 크게 보일지'를 간단한 카메라 공식(핀홀 모델)으로 계산해
    /unet/raw_segmentation_mask (960×544, mono8, 0/1) 를 15 Hz 로 발행한다. → mask_counter.py 가 그대로 받는다.
  - 로봇이 멈춘 뒤 leave_after(3 초)가 지나면 사람이 비켜 선다(마스크에서 사라짐) → 로봇이 다시 출발하는지 확인.
  - 1초마다 거리·속도를 출력하고, csv_path 를 주면 기록을 CSV 로 남긴다 (그림 그리기용).

[실행]  ROS 2 Jazzy 가 있는 곳, 터미널 3개
  python3 fake_robot_world.py
  python3 mask_counter.py
  python3 speed_controller.py

[가정]  카메라 가로 화각 90°, 높이 0.5 m, 사람 키 1.7 m, 사람 폭(실루엣 기준) 0.35 m.
        실제 Isaac Sim 의 숫자와는 다르다. '거리가 가까워지면 비율이 어떻게 커지는지' 감을 잡는 용도.
"""

import math

import numpy as np
import rclpy
from geometry_msgs.msg import Twist
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String

W, H = 960, 544                                       # PeopleSemSegNet 마스크 크기


def person_box(d, hfov_deg=90.0, cam_h=0.5, person_h=1.7, person_w=0.35):
    """거리 d(m)에 선 사람이 화면에서 차지하는 직사각형 (x0, x1, y0, y1). 화면 밖은 잘라냄. 안 보이면 None."""
    if d <= 0.05:
        d = 0.05
    f = (W / 2) / math.tan(math.radians(hfov_deg) / 2)   # 초점거리(픽셀). 화각 90° → 480 px
    cx, cy = W / 2, H / 2
    half_w = f * (person_w / 2) / d                       # 핀홀: 화면 크기 = f × 실제 크기 / 거리
    top = cy - f * (person_h - cam_h) / d                 # 머리: 카메라보다 1.2 m 위
    bottom = cy + f * cam_h / d                           # 발: 카메라보다 0.5 m 아래
    x0, x1 = int(max(0, cx - half_w)), int(min(W, cx + half_w))
    y0, y1 = int(max(0, top)), int(min(H, bottom))
    if x1 <= x0 or y1 <= y0:
        return None
    return x0, x1, y0, y1


def person_ratio(d, **kw):
    box = person_box(d, **kw)
    if box is None:
        return 0.0
    x0, x1, y0, y1 = box
    return (x1 - x0) * (y1 - y0) / (W * H)


class FakeRobotWorld(Node):
    def __init__(self):
        super().__init__("fake_robot_world")
        p = self.declare_parameter
        self.gap = p("start_distance", 6.0).value     # 로봇 ~ 사람 거리 (m)
        self.leave_after = p("leave_after", 3.0).value
        self.duration = p("duration", 25.0).value     # 이 시간이 지나면 기록 끝 (s)
        self.csv_path = p("csv_path", "").value
        rate = p("rate_hz", 15.0).value

        self.create_subscription(Twist, "/cmd_vel", self.on_cmd, 10)
        self.create_subscription(String, "/speed_hint", self.on_hint, 10)
        self.pub = self.create_publisher(Image, "/unet/raw_segmentation_mask", 10)

        self.v, self.hint = 0.0, "-"
        self.person_here = True
        self.stopped_since = None
        self.t_start = self.get_clock().now()
        self.t_last = self.t_start
        self.rows = []
        self.last_print = -1
        self.create_timer(1.0 / rate, self.tick)
        self.get_logger().info(f"robot starts {self.gap:.1f} m from the person")

    def on_cmd(self, msg):
        self.v = msg.linear.x

    def on_hint(self, msg):
        self.hint = msg.data

    def tick(self):
        now = self.get_clock().now()
        t = (now - self.t_start).nanoseconds / 1e9
        dt = (now - self.t_last).nanoseconds / 1e9
        self.t_last = now

        self.gap -= self.v * dt                       # 로봇이 앞으로 간 만큼 거리가 줄어듦

        # 로봇이 멈춰 있는 시간이 leave_after 를 넘으면 사람이 비켜 섬
        if self.person_here:
            if abs(self.v) < 1e-3 and t > 1.0:
                self.stopped_since = self.stopped_since or t
                if t - self.stopped_since > self.leave_after:
                    self.person_here = False
                    self.get_logger().warn(f"t={t:.1f}s person steps aside (gap was {self.gap:.2f} m)")
            else:
                self.stopped_since = None

        mask = np.zeros((H, W), dtype=np.uint8)
        ratio = 0.0
        if self.person_here:
            box = person_box(self.gap)
            if box:
                x0, x1, y0, y1 = box
                mask[y0:y1, x0:x1] = 1
                ratio = (x1 - x0) * (y1 - y0) / (W * H)

        msg = Image()
        msg.header.stamp = now.to_msg()
        msg.header.frame_id = "camera"
        msg.height, msg.width, msg.encoding, msg.step = H, W, "mono8", W
        msg.data = mask.tobytes()
        self.pub.publish(msg)

        self.rows.append((t, self.gap, ratio, self.hint, self.v, int(self.person_here)))
        if int(t) != self.last_print:
            self.last_print = int(t)
            self.get_logger().info(f"t={t:4.1f}s gap={self.gap:5.2f} m ratio={ratio * 100:4.1f}% "
                                   f"hint={self.hint:<5} v={self.v:.2f} m/s")
        if t > self.duration and self.csv_path:
            self.save()
            self.csv_path = ""

    def save(self):
        with open(self.csv_path, "w") as f:
            f.write("t,gap_m,person_ratio,hint,v_mps,person_here\n")
            for r in self.rows:
                f.write(f"{r[0]:.3f},{r[1]:.4f},{r[2]:.5f},{r[3]},{r[4]:.4f},{r[5]}\n")
        self.get_logger().info(f"saved {len(self.rows)} rows to {self.csv_path}")


def main():
    rclpy.init()
    node = FakeRobotWorld()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
