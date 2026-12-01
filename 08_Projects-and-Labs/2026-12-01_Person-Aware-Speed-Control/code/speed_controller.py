#!/usr/bin/env python3
"""
speed_controller.py  —  /speed_hint (GO / SLOW / STOP) 를 받아 로봇을 앞으로 몰고, 사람이 보이면 줄이고 멈추는 ROS 2 노드

[받는 것]  /speed_hint  (std_msgs/String)
[내는 것]  /cmd_vel     (geometry_msgs/Twist)  linear.x(앞으로 가는 속도, m/s) 만 씀. 1초에 20번.

[속도]  GO = 0.5 m/s,  SLOW = 0.2 m/s,  STOP = 0
        한 번에 바꾸지 않고 가속도 제한을 둠 (가속 0.3 m/s², 감속 0.6 m/s², STOP 일 때 1.5 m/s²)

[안전 장치]
  - 힌트가 hint_timeout(1 초) 넘게 안 오면 = 앞 프로그램이 죽었다고 보고 멈춤 (TIMEOUT)
  - 모르는 글자가 와도 멈춤
  - 첫 힌트가 오기 전에는 출발하지 않음
  - Ctrl+C 로 끄면 속도 0 을 보내고 끝냄 (Isaac Sim 은 마지막 /cmd_vel 을 계속 쓰기 때문)

[실행]  Isaac ROS 컨테이너 안 (isaac-ros activate 한 터미널)
  연습 (로봇 안 움직임, 로그만):
    python3 /workspaces/isaac_ros-dev/speed_controller.py --ros-args -p use_sim_time:=true -p enabled:=false
  실제 주행:
    python3 /workspaces/isaac_ros-dev/speed_controller.py --ros-args -p use_sim_time:=true
"""

import rclpy
from geometry_msgs.msg import Twist                   # 속도 명령 메시지 (선속도 + 각속도)
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String

try:  # Ctrl+C 뒤에도 '정지' 메시지를 보낼 수 있도록 rclpy 의 기본 Ctrl+C 처리를 끄는 옵션
    from rclpy.signals import SignalHandlerOptions
except ImportError:
    SignalHandlerOptions = None


def ramp(v, target, accel, decel, dt):
    """지금 속도 v 를 target 쪽으로, 한 번에 accel*dt (빨라질 때) 또는 decel*dt (느려질 때) 만큼만 움직인다.

    예) v=0.5, target=0.2, decel=0.6, dt=0.05 → 한 번에 0.03 씩 줄어 0.47, 0.44, ... 0.2 (0.5 초 걸림)
    """
    dv = target - v
    step = accel * dt if abs(target) > abs(v) else decel * dt
    return v + max(-step, min(step, dv))


class SpeedController(Node):
    def __init__(self):
        super().__init__("speed_controller")
        p = self.declare_parameter
        self.speeds = {
            "GO": p("go_speed", 0.5).value,           # m/s
            "SLOW": p("slow_speed", 0.2).value,       # m/s
            "STOP": 0.0,
        }
        self.accel = p("accel", 0.3).value            # m/s²  출발·속도 올릴 때
        self.decel = p("decel", 0.6).value            # m/s²  GO → SLOW
        self.brake = p("brake_decel", 1.5).value      # m/s²  멈출 때 (더 세게)
        self.timeout = p("hint_timeout", 1.0).value   # s
        rate_hz = p("rate_hz", 20.0).value            # 1초에 몇 번 /cmd_vel 을 보낼지
        topic = p("cmd_vel_topic", "/cmd_vel").value
        self.enabled = p("enabled", True).value       # false 면 /cmd_vel 을 안 보냄 (연습 모드)

        self.pub = self.create_publisher(Twist, topic, 10)
        self.create_subscription(String, "/speed_hint", self.on_hint, 10)

        self.hint, self.hint_time = "STOP", None      # 아직 힌트를 못 받음 → 정지 상태로 시작
        self.v = 0.0                                  # 지금 내보내는 속도
        self.dt0 = 1.0 / rate_hz
        self.last_t = None
        self.state = None
        self.create_timer(self.dt0, self.on_timer)    # dt0 초마다 on_timer 실행
        self.get_logger().info(
            f"{topic}: GO={self.speeds['GO']} SLOW={self.speeds['SLOW']} m/s, accel={self.accel} "
            f"decel={self.decel} brake={self.brake} m/s², timeout={self.timeout} s, enabled={self.enabled}")

    def on_hint(self, msg):
        self.hint = msg.data.strip().upper()          # 앞뒤 공백 제거, 대문자로
        self.hint_time = self.get_clock().now()       # 언제 받았는지 기억 (TIMEOUT 판단용)

    def on_timer(self):
        now = self.get_clock().now()

        # dt: 지난번 이후 흐른 시간 (use_sim_time:=true 면 시뮬레이션 시간)
        #     /clock 이 아직 없거나 값이 튀면 타이머 주기(0.05 s)를 대신 씀
        dt = self.dt0
        if self.last_t is not None:
            d = (now - self.last_t).nanoseconds / 1e9
            if 0.0 < d < 0.5:
                dt = d
        self.last_t = now

        # 목표 속도 정하기
        hint = self.hint
        if self.hint_time is None or (now - self.hint_time).nanoseconds / 1e9 > self.timeout:
            hint = "TIMEOUT"
        target = self.speeds.get(hint, 0.0)           # TIMEOUT · 모르는 글자 → 0
        decel = self.brake if target == 0.0 else self.decel
        self.v = ramp(self.v, target, self.accel, decel, dt)
        if abs(self.v) < 1e-3 and target == 0.0:
            self.v = 0.0

        if hint != self.state:                        # 상태가 바뀔 때만 노란색 로그
            self.get_logger().warn(f"{self.state} -> {hint}: target={target:.2f} m/s (now {self.v:.2f})")
            self.state = hint
        self.get_logger().info(f"hint={hint} v={self.v:.2f} m/s", throttle_duration_sec=1.0)

        if self.enabled:
            cmd = Twist()                             # 모든 값 0 으로 시작
            cmd.linear.x = self.v                     # 앞으로 가는 속도만 넣음 (회전 없음)
            self.pub.publish(cmd)

    def send_stop(self):
        """끝낼 때 속도 0 을 세 번 보낸다 (한 번은 놓칠 수 있으니까)."""
        if not self.enabled:
            return
        for _ in range(3):
            try:
                self.pub.publish(Twist())
            except Exception:                         # 이미 통신이 닫혔으면 못 보냄
                break


def main():
    if SignalHandlerOptions is not None:
        try:
            rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
        except TypeError:
            rclpy.init()
    else:
        rclpy.init()
    node = SpeedController()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.send_stop()
        node.get_logger().info("stopped: sent zero /cmd_vel")
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
