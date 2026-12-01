#!/usr/bin/env python3
"""
mask_counter.py  —  분할 마스크에서 사람 비율을 세고, 속도 힌트(GO / SLOW / STOP)를 내보내는 ROS 2 노드
                    (교재 6-5 '해 볼 것' 1번 + 로봇을 실제로 멈추기 위한 확장)

[받는 것]  /unet/raw_segmentation_mask   (sensor_msgs/Image, mono8, 픽셀 값 0 = 배경, 1 = 사람, 960×544)
[내는 것]  /speed_hint     (std_msgs/String)   "GO" / "SLOW" / "STOP"
           /person_ratio   (std_msgs/Float32)  사람 비율 0.0~1.0  (rqt_plot 으로 그래프 보기용)

[판단 규칙]  (기본값)
  사람 비율 >  5 %  → SLOW   ← 교재 과제 조건
  사람 비율 > 15 %  → STOP   ← 확장 (멈추려면 필요)
  그 밖             → GO
  + 히스테리시스 1 %p : 한 번 SLOW 가 되면 4 % 아래로 내려가야 GO 로 돌아감 (경계에서 깜빡임 방지)
  + 연속 프레임 확인  : 속도 줄이기는 2 프레임 연속(≈0.1 s), 속도 올리기는 10 프레임 연속(≈0.5 s)일 때만 바꿈

[실행]  Isaac ROS 컨테이너 안 (isaac-ros activate 한 터미널)
  python3 /workspaces/isaac_ros-dev/mask_counter.py --ros-args -p use_sim_time:=true

  교재 과제 조건(5 % 넘으면 SLOW, 아니면 GO)만 그대로 보고 싶을 때:
  python3 /workspaces/isaac_ros-dev/mask_counter.py --ros-args -p use_sim_time:=true \
      -p stop_ratio:=1.0 -p hysteresis:=0.0 -p up_frames:=1 -p down_frames:=1
"""

import time

import numpy as np                                    # 배열(숫자 표) 계산 라이브러리
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data          # 센서용 통신 설정 (최신 값 위주, 늦으면 버림)
from sensor_msgs.msg import Image                      # 이미지 메시지 (마스크도 이미지 모양으로 온다)
from std_msgs.msg import Float32, String               # 소수 하나 / 글자 메시지

GO, SLOW, STOP = 0, 1, 2                               # 단계를 숫자로: 클수록 위험
NAMES = ("GO", "SLOW", "STOP")


class HintDecider:
    """사람 비율 → GO / SLOW / STOP 을 정하는 '판단기'. ROS 와 상관없는 순수 계산이라 따로 떼어 둠."""

    def __init__(self, slow_ratio, stop_ratio, hysteresis, up_frames, down_frames):
        self.slow_ratio = slow_ratio                   # 이 비율을 넘으면 SLOW
        self.stop_ratio = stop_ratio                   # 이 비율을 넘으면 STOP
        self.hyst = hysteresis                         # 풀릴 때 더 내려가야 하는 양
        self.up_frames = max(1, up_frames)             # 위험 쪽으로 바꿀 때 필요한 연속 프레임 수
        self.down_frames = max(1, down_frames)         # 안전 쪽으로 바꿀 때 필요한 연속 프레임 수
        self.level = GO                                # 지금 단계
        self.pending = None                            # 바뀌려고 기다리는 단계
        self.count = 0                                 # 그 단계가 몇 프레임 연속 나왔나

    def _target(self, r):
        # 이미 그 단계에 있으면 문턱을 hysteresis 만큼 낮춘다
        # 예) SLOW 상태에서는 5 % 가 아니라 4 % 아래로 내려가야 GO 가 된다
        stop_th = self.stop_ratio - (self.hyst if self.level == STOP else 0.0)
        slow_th = self.slow_ratio - (self.hyst if self.level >= SLOW else 0.0)
        if r > stop_th:
            return STOP
        if r > slow_th:
            return SLOW
        return GO

    def update(self, r):
        t = self._target(r)
        if t == self.level:                            # 바꿀 필요 없음 → 기다리던 것도 취소
            self.pending, self.count = None, 0
            return self.level
        if t != self.pending:                          # 새로운 후보가 나왔다 → 다시 세기 시작
            self.pending, self.count = t, 0
        self.count += 1
        need = self.up_frames if t > self.level else self.down_frames
        if self.count >= need:                         # 충분히 연속으로 나왔으면 진짜로 바꿈
            self.level, self.pending, self.count = t, None, 0
        return self.level


class MaskCounter(Node):
    def __init__(self):
        super().__init__("mask_counter")
        # 파라미터: 코드를 고치지 않고 실행할 때 -p 이름:=값 으로 바꿀 수 있는 설정
        p = self.declare_parameter
        topic = p("mask_topic", "/unet/raw_segmentation_mask").value
        self.person_class = p("person_class", 1).value          # PeopleSemSegNet: 1 = 사람
        slow_ratio = p("slow_ratio", 0.05).value
        stop_ratio = p("stop_ratio", 0.15).value
        hysteresis = p("hysteresis", 0.01).value
        up_frames = p("up_frames", 2).value
        down_frames = p("down_frames", 10).value
        # ROI(관심 영역): 화면의 어느 부분만 셀지 (0.0 = 왼쪽/위 끝, 1.0 = 오른쪽/아래 끝)
        # 예) roi_x_min:=0.25 roi_x_max:=0.75 → 가운데 절반(로봇이 지나갈 길)만 셈
        self.roi_x = (p("roi_x_min", 0.0).value, p("roi_x_max", 1.0).value)
        self.roi_y = (p("roi_y_min", 0.0).value, p("roi_y_max", 1.0).value)

        self.decider = HintDecider(slow_ratio, stop_ratio, hysteresis, up_frames, down_frames)

        self.create_subscription(Image, topic, self.on_mask, qos_profile_sensor_data)
        self.speed_pub = self.create_publisher(String, "/speed_hint", 10)
        self.ratio_pub = self.create_publisher(Float32, "/person_ratio", 10)

        self.count, self.t0, self.last_hint = 0, time.time(), None
        self.get_logger().info(
            f"listening on {topic}: slow>{slow_ratio:.0%} stop>{stop_ratio:.0%} hyst={hysteresis:.0%} "
            f"up={up_frames} down={down_frames} roi_x={self.roi_x} roi_y={self.roi_y}")

    def on_mask(self, msg):
        # 1) 바이트 덩어리 → 세로×가로 숫자 표
        #    msg.step(한 줄의 바이트 수)이 width 보다 클 수 있어서 step 으로 펴고 width 만큼 자른다
        if msg.encoding not in ("mono8", "8UC1"):
            self.get_logger().warn(f"unexpected encoding {msg.encoding}; expected mono8",
                                   throttle_duration_sec=5.0)
            return
        mask = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.step)[:, :msg.width]

        # 2) ROI 안에서 사람 픽셀 비율 계산
        h, w = mask.shape
        x0 = int(w * self.roi_x[0])
        x1 = max(int(w * self.roi_x[1]), x0 + 1)
        y0 = int(h * self.roi_y[0])
        y1 = max(int(h * self.roi_y[1]), y0 + 1)
        roi = mask[y0:y1, x0:x1]
        person = float(np.count_nonzero(roi == self.person_class)) / roi.size

        # 3) 판단해서 발행
        hint = String(data=NAMES[self.decider.update(person)])
        self.speed_pub.publish(hint)
        self.ratio_pub.publish(Float32(data=person))
        if hint.data != self.last_hint:                # 바뀔 때만 눈에 띄게(WARN, 노란색) 출력
            self.get_logger().warn(f"speed_hint: {self.last_hint} -> {hint.data} (person={person * 100:.1f}%)")
            self.last_hint = hint.data

        # 4) 지연: 노드의 '지금' - 카메라가 찍은 시각 (use_sim_time:=true 면 둘 다 시뮬레이션 시계)
        now = self.get_clock().now().nanoseconds
        stamp = msg.header.stamp.sec * 10**9 + msg.header.stamp.nanosec
        delay_ms = (now - stamp) / 1e6

        # 5) 처리 속도: 시작부터 받은 마스크 수 ÷ 지난 시간
        self.count += 1
        rate = self.count / (time.time() - self.t0)

        self.get_logger().info(f"{msg.width}x{msg.height} classes={np.unique(mask).tolist()} "
                               f"person={person * 100:.1f}%  hint={hint.data}  "
                               f"delay={delay_ms:.0f} ms  rate={rate:.1f} Hz",
                               throttle_duration_sec=0.5)   # 0.5 초에 한 줄만


def main():
    rclpy.init()
    node = MaskCounter()
    try:
        rclpy.spin(node)                               # 메시지가 올 때마다 on_mask 를 부르며 계속 돎
    except (KeyboardInterrupt, ExternalShutdownException):
        pass                                           # Ctrl+C 로 끄면 조용히 끝냄
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
