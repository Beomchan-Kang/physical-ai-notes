#!/usr/bin/env python3
"""
mask_counter.py  —  영상 분할 결과(마스크)를 숫자로 바꾸는 ROS 2 노드 (교재 6-5 실습을 확장한 버전)

[하는 일]
  구독: /unet/raw_segmentation_mask   (sensor_msgs/Image, mono8, 픽셀 값 = 클래스 번호: 0 배경, 1 사람)
  계산: 사람 픽셀 비율, 들어온 마스크의 주기(Hz), 카메라가 찍은 뒤 여기까지 걸린 지연(ms)
  발행: /speed_hint (std_msgs/String)  →  사람 비율이 임계값을 넘으면 "SLOW", 아니면 "GO"   (6-5 '해 볼 것')

[실행]  Isaac ROS 컨테이너 안 (isaac-ros activate) 또는 ROS 2 Jazzy가 있는 곳
  python3 mask_counter.py --ros-args -p use_sim_time:=true           # Isaac Sim 입력일 때 (6-4 상태)
  python3 mask_counter.py                                             # rosbag 입력일 때 (지연 값은 엉뚱함 → 노트 참고)
  python3 mask_counter.py --ros-args -p slow_ratio:=0.05 -p mask_topic:=/unet/raw_segmentation_mask

[GPU 없이 연습]  같은 폴더의 fake_mask_publisher.py 가 가짜 마스크를 내보낸다.
"""

import time

import numpy as np                                      # 배열 계산 라이브러리
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Image                       # 이미지 메시지 (마스크도 이미지 형식으로 온다)
from std_msgs.msg import String                         # 문자열 메시지


class MaskCounter(Node):
    def __init__(self):
        super().__init__("mask_counter")
        self.declare_parameter("mask_topic", "/unet/raw_segmentation_mask")
        self.declare_parameter("person_class", 1)        # PeopleSemSegNet: 1 = 사람, 0 = 배경
        self.declare_parameter("slow_ratio", 0.05)       # 사람이 화면의 5% 이상이면 SLOW
        self.declare_parameter("print_every", 10)        # 몇 장마다 출력할지
        self.person_class = int(self.get_parameter("person_class").value)
        self.slow_ratio = float(self.get_parameter("slow_ratio").value)
        self.print_every = int(self.get_parameter("print_every").value)

        topic = self.get_parameter("mask_topic").value
        self.create_subscription(Image, topic, self.on_mask, 10)
        self.hint_pub = self.create_publisher(String, "/speed_hint", 10)
        self.count = 0
        self.t_last = None                               # 주기 계산용 (벽시계)
        self.hz = 0.0
        self.get_logger().info(f"listening on {topic} (person class={self.person_class}, slow if > {self.slow_ratio:.0%})")

    def on_mask(self, msg: Image):
        # 1) ROS 이미지 메시지 → numpy 2차원 배열 (높이 × 너비)
        #    msg.data 는 바이트 덩어리. mono8 이면 픽셀 하나 = 1바이트(uint8)
        #    msg.step = 한 줄의 바이트 수 (보통 width 와 같지만, 줄 끝에 여백이 있을 수 있어 step 으로 자른다)
        if msg.encoding not in ("mono8", "8UC1"):
            self.get_logger().warn(f"unexpected encoding {msg.encoding}; expected mono8", throttle_duration_sec=5.0)
            return
        mask = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.step)[:, : msg.width]

        # 2) 사람 픽셀 비율 = (값이 1인 픽셀 수) / (전체 픽셀 수)
        person = np.count_nonzero(mask == self.person_class) / mask.size
        classes = np.unique(mask).tolist()               # 어떤 클래스 번호들이 나왔나

        # 3) 지연 = 노드의 지금 시각 - 메시지에 찍힌 촬영 시각
        #    use_sim_time:=true 이면 '지금'도 시뮬레이션 시계(/clock)를 따른다
        now_ns = self.get_clock().now().nanoseconds
        stamp_ns = msg.header.stamp.sec * 10**9 + msg.header.stamp.nanosec
        delay_ms = (now_ns - stamp_ns) / 1e6

        # 4) 들어오는 주기(Hz): 직전 메시지와의 간격으로 (부드럽게 평균)
        t = time.monotonic()
        if self.t_last is not None and t > self.t_last:
            inst = 1.0 / (t - self.t_last)
            self.hz = inst if self.hz == 0 else 0.9 * self.hz + 0.1 * inst
        self.t_last = t

        # 5) 판단해서 발행: 사람이 많이 보이면 천천히
        hint = "SLOW" if person > self.slow_ratio else "GO"
        self.hint_pub.publish(String(data=hint))

        self.count += 1
        if self.count % self.print_every == 0:
            self.get_logger().info(
                f"{msg.width}x{msg.height} classes={classes} person={person:.1%} "
                f"rate={self.hz:.1f} Hz delay={delay_ms:.0f} ms -> {hint}"
            )


def main():
    rclpy.init()
    node = MaskCounter()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == "__main__":
    main()
