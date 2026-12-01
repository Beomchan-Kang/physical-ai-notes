#!/usr/bin/env python3
"""
latency_probe.py  —  두 컴퓨터 사이 ROS 2 통신 지연 측정기 (HIL 연습용)

[왜 필요한가]
  HIL 에서는 시뮬레이터 PC 와 로봇 컴퓨터(Jetson 등)가 네트워크로 연결됩니다.
  "센서 데이터가 로봇 컴퓨터까지 가고, 명령이 돌아오는 데 얼마나 걸리나?" 는 HIL 에서 처음 드러나는 문제입니다.

[원리: 핑퐁(ping-pong)]
  PC A (ping):  지금 시각 t0 를 /latency/ping 으로 보냄
  PC B (pong):  받은 메시지를 그대로 /latency/pong 으로 돌려보냄
  PC A (ping):  돌아온 시각 t1 - 보냈던 t0 = 왕복 시간(RTT, Round-Trip Time)
  → 두 컴퓨터의 시계가 달라도, PC A 의 시계 하나로만 재므로 정확합니다.
  → 편도 지연 ≈ RTT / 2

[실행]  (두 PC 모두: source /opt/ros/jazzy/setup.bash, 같은 ROS_DOMAIN_ID)
  PC B (로봇 컴퓨터):    python3 latency_probe.py pong
  PC A (시뮬레이터 PC):  python3 latency_probe.py ping
  옵션: 보내는 데이터 크기를 키워 카메라 영상처럼 무겁게 → python3 latency_probe.py ping --ros-args -p payload_kb:=900
        (640x480 RGB 영상 한 장 ≈ 900 KB)
  한 컴퓨터에서 터미널 두 개로 먼저 연습해 봐도 됩니다.
"""

import statistics
import sys
import time

import rclpy
from rclpy.executors import ExternalShutdownException   # 밖에서 종료 신호(예: docker stop)를 받았을 때
from rclpy.node import Node
from std_msgs.msg import UInt8MultiArray       # 바이트 배열 메시지 (크기를 바꿔 가며 시험)


class Ping(Node):
    def __init__(self):
        super().__init__("latency_ping")
        self.declare_parameter("rate_hz", 10.0)        # 1초에 몇 번 보낼지
        self.declare_parameter("payload_kb", 1)        # 한 번에 보낼 데이터 크기 [KB]
        self.declare_parameter("count", 100)           # 몇 번 재고 끝낼지
        size = int(self.get_parameter("payload_kb").value * 1024)
        self.count = int(self.get_parameter("count").value)
        self.payload = bytes(max(size, 8))
        self.sent = {}                                 # 번호 → 보낸 시각
        self.rtts = []                                 # 측정한 왕복 시간 목록 [ms]
        self.seq = 0
        self.pub = self.create_publisher(UInt8MultiArray, "/latency/ping", 10)
        self.create_subscription(UInt8MultiArray, "/latency/pong", self.on_pong, 10)
        self.create_timer(1.0 / self.get_parameter("rate_hz").value, self.send)
        self.get_logger().info(f"ping: {len(self.payload)/1024:.0f} KB x {self.count}")

    def send(self):
        if self.seq >= self.count:
            return
        msg = UInt8MultiArray()
        # 앞 4바이트에 일련번호를 넣어서, 돌아왔을 때 어떤 메시지인지 구분
        msg.data = self.seq.to_bytes(4, "little") + self.payload[4:]
        self.sent[self.seq] = time.perf_counter()     # 이 컴퓨터의 정밀 시계
        self.pub.publish(msg)
        self.seq += 1

    def on_pong(self, msg):
        seq = int.from_bytes(bytes(msg.data[:4]), "little")
        if seq in self.sent:
            rtt_ms = (time.perf_counter() - self.sent.pop(seq)) * 1000
            self.rtts.append(rtt_ms)
        if len(self.rtts) >= self.count or (self.seq >= self.count and not self.sent):
            self.report()
            raise SystemExit

    def report(self):
        r = sorted(self.rtts)
        if not r:
            self.get_logger().warn("no pong received: check ROS_DOMAIN_ID / network / firewall")
            return
        p95 = r[int(0.95 * (len(r) - 1))]
        self.get_logger().info(
            f"received {len(r)}/{self.count} | RTT ms: mean {statistics.mean(r):.2f}, "
            f"median {statistics.median(r):.2f}, p95 {p95:.2f}, max {r[-1]:.2f} | one-way ~ {statistics.median(r)/2:.2f} ms"
        )


class Pong(Node):
    def __init__(self):
        super().__init__("latency_pong")
        self.pub = self.create_publisher(UInt8MultiArray, "/latency/pong", 10)
        self.create_subscription(UInt8MultiArray, "/latency/ping", lambda m: self.pub.publish(m), 10)
        self.get_logger().info("pong: echoing /latency/ping -> /latency/pong")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "ping"
    rclpy.init()
    node = Ping() if mode == "ping" else Pong()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, SystemExit, ExternalShutdownException):   # Ctrl+C, 정상 종료, 종료 신호
        pass
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == "__main__":
    main()
