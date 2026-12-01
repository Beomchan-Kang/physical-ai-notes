#!/usr/bin/env python3
"""
fake_mask_publisher.py  —  GPU·Isaac ROS 없이 mask_counter.py 를 연습하기 위한 "가짜 분할 결과" 노드

[하는 일]
  /unet/raw_segmentation_mask 와 같은 모양의 마스크(960×544, mono8, 0=배경 1=사람)를 만들어 발행한다.
  "사람" 직사각형 하나가 화면 왼쪽에서 오른쪽으로 걸어가며, 로봇 쪽으로 다가오듯 점점 커진다.
  → mask_counter.py 의 사람 비율이 커지다가 SLOW 로 바뀌는 것을 볼 수 있다.

[실행]  (ROS 2 Jazzy 환경, 터미널 2개)
  python3 fake_mask_publisher.py
  python3 mask_counter.py
"""

import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Image

W, H = 960, 544          # PeopleSemSegNet 출력 마스크 크기 (너비 × 높이)


class FakeMask(Node):
    def __init__(self):
        super().__init__("fake_mask_publisher")
        self.declare_parameter("rate_hz", 15.0)
        self.pub = self.create_publisher(Image, "/unet/raw_segmentation_mask", 10)
        self.k = 0
        self.create_timer(1.0 / self.get_parameter("rate_hz").value, self.tick)
        self.get_logger().info("publishing fake masks on /unet/raw_segmentation_mask")

    def tick(self):
        mask = np.zeros((H, W), dtype=np.uint8)              # 전부 배경(0)
        phase = (self.k % 150) / 150.0                       # 0 → 1 반복 (약 10초 주기)
        h = int(80 + 320 * phase)                            # 가까이 올수록 키가 커짐
        w = h // 3
        x0 = int((W - w) * phase)
        y0 = H - h - 20
        mask[y0:y0 + h, x0:x0 + w] = 1                       # 사람(1) 영역 칠하기

        msg = Image()
        msg.header.stamp = self.get_clock().now().to_msg()   # "촬영" 시각
        msg.header.frame_id = "camera"
        msg.height, msg.width = H, W
        msg.encoding = "mono8"                               # 픽셀당 8비트 1채널
        msg.is_bigendian = 0
        msg.step = W                                         # 한 줄 = W 바이트
        msg.data = mask.tobytes()
        self.pub.publish(msg)
        self.k += 1


def main():
    rclpy.init()
    node = FakeMask()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == "__main__":
    main()
