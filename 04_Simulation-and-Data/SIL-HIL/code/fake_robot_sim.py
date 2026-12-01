#!/usr/bin/env python3
"""
fake_robot_sim.py  —  아주 작은 "가짜 로봇 시뮬레이터" (ROS 2 노드)

[이 파일의 역할]
  SIL(Software-in-the-Loop) 연습용입니다. Isaac Sim 대신 이 노드가 "로봇 몸 + 세상" 역할을 합니다.
    - 구독(받기):  /cmd_vel  (geometry_msgs/Twist)   ← 로봇에게 내리는 속도 명령
    - 발행(보내기): /odom     (nav_msgs/Odometry)    ← 로봇이 지금 어디에 있는지
  우리가 시험하려는 소프트웨어(square_driver.py)는 이 노드가 진짜 로봇인지 Isaac Sim인지 모릅니다.
  → 나중에 이 노드를 끄고 Isaac Sim을 켜도 square_driver.py는 한 줄도 바꾸지 않습니다. 이것이 SIL의 핵심입니다.

[실행] (Ubuntu 24.04 + ROS 2 Jazzy)
  source /opt/ros/jazzy/setup.bash
  python3 fake_robot_sim.py
  # 옵션 예: 위치 측정에 잡음 넣기, 명령 지연 넣기
  python3 fake_robot_sim.py --ros-args -p odom_noise:=0.01 -p cmd_delay_steps:=5
"""

import random

import rclpy                                   # ROS 2의 파이썬 라이브러리
from rclpy.executors import ExternalShutdownException   # 밖에서 종료 신호(예: docker stop)를 받았을 때
from rclpy.node import Node                    # 모든 ROS 2 노드의 부모 클래스
from geometry_msgs.msg import Twist            # 속도 명령 메시지 (linear, angular)
from nav_msgs.msg import Odometry              # 위치·속도 메시지 (pose, twist)

from sil_logic import unicycle_step, yaw_to_quaternion   # 같은 폴더의 계산 코드


class FakeRobotSim(Node):
    def __init__(self):
        super().__init__("fake_robot_sim")          # 노드 이름 (ros2 node list 에 보이는 이름)

        # ---- 파라미터: 실행할 때 바꿀 수 있는 설정값 (--ros-args -p 이름:=값) ----
        self.declare_parameter("rate_hz", 50.0)            # 시뮬레이션을 1초에 몇 번 계산할지
        self.declare_parameter("max_lin", 1.0)             # 최대 전진 속도 [m/s] (로봇의 물리적 한계)
        self.declare_parameter("max_ang", 1.5)             # 최대 회전 속도 [rad/s]
        self.declare_parameter("odom_noise", 0.0)          # 위치 측정 잡음의 크기 [m] (센서가 완벽하지 않음을 흉내)
        self.declare_parameter("cmd_delay_steps", 0)       # 명령이 몇 스텝 늦게 도착하는지 (통신 지연 흉내)
        self.rate = self.get_parameter("rate_hz").value
        self.max_lin = self.get_parameter("max_lin").value
        self.max_ang = self.get_parameter("max_ang").value
        self.noise = self.get_parameter("odom_noise").value
        self.delay = int(self.get_parameter("cmd_delay_steps").value)

        # ---- 로봇의 "진짜" 상태 (시뮬레이터만 알고 있음) ----
        self.x, self.y, self.yaw = 0.0, 0.0, 0.0
        self.cmd_queue = [(0.0, 0.0)] * (self.delay + 1)   # 지연을 만들기 위한 대기열

        # ---- 통신 통로 만들기 ----
        # create_subscription(메시지 종류, 토픽 이름, 받았을 때 부를 함수, 큐 크기)
        self.create_subscription(Twist, "/cmd_vel", self.on_cmd_vel, 10)
        # create_publisher(메시지 종류, 토픽 이름, 큐 크기)
        self.odom_pub = self.create_publisher(Odometry, "/odom", 10)
        # create_timer(주기[초], 주기마다 부를 함수)  → 시뮬레이션 루프
        self.create_timer(1.0 / self.rate, self.step)

        self.latest_cmd = (0.0, 0.0)
        self.get_logger().info(f"fake robot ready: {self.rate} Hz, noise={self.noise} m, delay={self.delay} steps")

    def on_cmd_vel(self, msg: Twist):
        """/cmd_vel 메시지가 올 때마다 자동으로 불립니다 (콜백 함수).
        차동 구동 로봇은 linear.x(앞뒤)와 angular.z(회전)만 씁니다."""
        v = max(-self.max_lin, min(self.max_lin, msg.linear.x))   # 한계를 넘는 명령은 잘라냄
        w = max(-self.max_ang, min(self.max_ang, msg.angular.z))
        self.latest_cmd = (v, w)

    def step(self):
        """타이머가 1/rate 초마다 부르는 함수: 로봇을 조금 움직이고 위치를 알려 줍니다."""
        dt = 1.0 / self.rate
        # 1) 지연: 지금 받은 명령은 대기열 맨 뒤로, 실제로 쓰는 명령은 맨 앞에서 꺼냄
        self.cmd_queue.append(self.latest_cmd)
        v, w = self.cmd_queue.pop(0)
        # 2) 물리 계산: 로봇을 dt초만큼 움직임
        self.x, self.y, self.yaw = unicycle_step(self.x, self.y, self.yaw, v, w, dt)

        # 3) 센서 흉내: 진짜 위치에 잡음을 섞어서 /odom 으로 발행
        msg = Odometry()
        msg.header.stamp = self.get_clock().now().to_msg()   # 이 데이터가 만들어진 시각
        msg.header.frame_id = "odom"                         # 기준 좌표계 이름
        msg.child_frame_id = "base_link"                     # 로봇 몸 좌표계 이름
        msg.pose.pose.position.x = self.x + random.gauss(0.0, self.noise)
        msg.pose.pose.position.y = self.y + random.gauss(0.0, self.noise)
        qx, qy, qz, qw = yaw_to_quaternion(self.yaw)
        msg.pose.pose.orientation.x, msg.pose.pose.orientation.y = qx, qy
        msg.pose.pose.orientation.z, msg.pose.pose.orientation.w = qz, qw
        msg.twist.twist.linear.x = v
        msg.twist.twist.angular.z = w
        self.odom_pub.publish(msg)


def main():
    rclpy.init()                  # ROS 2 통신 시작
    node = FakeRobotSim()
    try:
        rclpy.spin(node)          # 콜백(구독·타이머)이 계속 돌도록 대기. Ctrl+C로 종료
    except (KeyboardInterrupt, ExternalShutdownException):   # Ctrl+C 또는 종료 신호 → 조용히 끝내기
        pass
    node.destroy_node()
    rclpy.try_shutdown()          # ROS 2 통신 종료


if __name__ == "__main__":
    main()
