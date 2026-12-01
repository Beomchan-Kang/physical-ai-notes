#!/usr/bin/env python3
"""
square_driver.py  —  "시험받는 로봇 소프트웨어" (ROS 2 노드)

[이 파일의 역할]
  로봇이 한 변 side_m 미터인 정사각형을 그리며 달리게 하는 간단한 주행 프로그램입니다.
    - 구독(받기):  /odom     (nav_msgs/Odometry)   ← 로봇의 현재 위치 (피드백)
    - 발행(보내기): /cmd_vel  (geometry_msgs/Twist)  ← 속도 명령
  이 노드는 상대가 누구인지 모릅니다:
    · fake_robot_sim.py  (가짜 시뮬레이터)         → SIL 연습
    · Isaac Sim 의 Nova Carter                      → SIL
    · 실제 로봇 / Jetson 위에서 실행                 → HIL / 실제 시험
  토픽 이름만 맞추면 코드는 그대로 씁니다.

[실행] (Ubuntu 24.04 + ROS 2 Jazzy, 다른 터미널에서 fake_robot_sim.py 를 먼저 켭니다)
  source /opt/ros/jazzy/setup.bash
  python3 square_driver.py
  python3 square_driver.py --ros-args -p mode:=timed      # 약점이 있는 단순 버전과 비교
  # Isaac Sim 처럼 위치 토픽 이름이 다르면 "리매핑"으로 이름만 바꿔 연결:
  python3 square_driver.py --ros-args -r /odom:=/chassis/odom
  # Isaac Sim 과 함께 쓸 때는 시뮬레이션 시계를 따르도록:
  python3 square_driver.py --ros-args -p use_sim_time:=true
"""

import rclpy
from rclpy.executors import ExternalShutdownException   # 밖에서 종료 신호(예: docker stop)를 받았을 때
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

from sil_logic import SquareLogic, quaternion_to_yaw   # 같은 폴더의 판단 로직 (ROS 없이 시험 가능)


class SquareDriver(Node):
    def __init__(self):
        super().__init__("square_driver")
        self.declare_parameter("side_m", 1.0)                # 정사각형 한 변 [m]
        self.declare_parameter("lin_speed", 0.3)             # 직진 속도 [m/s]
        self.declare_parameter("ang_speed", 0.6)             # 회전 속도 [rad/s]
        self.declare_parameter("mode", "feedback")           # "feedback"(위치를 보며) 또는 "timed"(시간만 재며)
        self.logic = SquareLogic(
            self.get_parameter("side_m").value,
            self.get_parameter("lin_speed").value,
            self.get_parameter("ang_speed").value,
            self.get_parameter("mode").value,
        )
        self.pose = None                                     # 아직 /odom 을 못 받음
        self.cmd_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.create_subscription(Odometry, "/odom", self.on_odom, 10)
        self.create_timer(0.05, self.control_loop)          # 20 Hz 로 판단
        self.get_logger().info("square_driver started: waiting for /odom ...")

    def on_odom(self, msg: Odometry):
        p, q = msg.pose.pose.position, msg.pose.pose.orientation
        self.pose = (p.x, p.y, quaternion_to_yaw(q.x, q.y, q.z, q.w))

    def control_loop(self):
        if self.pose is None:
            return                                           # 위치를 모르면 아무것도 안 함 (안전)
        v, w, done = self.logic.update(*self.pose, dt=0.05)    # 0.05 s = 타이머 주기
        cmd = Twist()
        cmd.linear.x = v                                     # 앞으로 [m/s]
        cmd.angular.z = w                                    # 왼쪽(반시계) 회전 [rad/s]
        self.cmd_pub.publish(cmd)
        if done:
            self.get_logger().info(f"square finished at x={self.pose[0]:.2f}, y={self.pose[1]:.2f}")
            raise SystemExit                                 # 끝나면 노드 종료


def main():
    rclpy.init()
    node = SquareDriver()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, SystemExit, ExternalShutdownException):   # Ctrl+C, 정상 종료, 종료 신호
        pass
    node.cmd_pub.publish(Twist())                            # 마지막에 정지 명령(모두 0)을 꼭 보냄
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == "__main__":
    main()
