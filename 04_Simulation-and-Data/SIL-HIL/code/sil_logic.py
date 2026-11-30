"""
sil_logic.py  —  ROS 와 상관없는 순수 계산 코드 모음

왜 따로 뺐나?
  ROS 2 노드 파일(fake_robot_sim.py, square_driver.py)에는 "통신" 코드만 두고,
  "계산·판단" 코드는 여기에 둡니다. 그러면
    1) ROS 2 가 설치되지 않은 컴퓨터에서도 로직을 시험할 수 있고 (sil_offline_demo.py),
    2) 버그가 통신 문제인지 로직 문제인지 나눠서 찾을 수 있습니다.
  이렇게 로직만 따로 시험하는 것도 넓은 의미의 SIL 입니다.
"""

import math


def yaw_to_quaternion(yaw):
    """평면에서의 회전각(yaw, 라디안)을 쿼터니언 (x, y, z, w)로 바꿉니다.
    z축으로만 도는 회전이므로 x = y = 0 입니다."""
    return 0.0, 0.0, math.sin(yaw / 2.0), math.cos(yaw / 2.0)


def unicycle_step(x, y, yaw, v, w, dt):
    """차동 구동 로봇의 위치를 dt초만큼 앞으로 계산합니다 (오도메트리 식).
    v: 앞으로 가는 속도 [m/s], w: 회전 속도 [rad/s]"""
    x += v * math.cos(yaw) * dt
    y += v * math.sin(yaw) * dt
    yaw += w * dt
    yaw = math.atan2(math.sin(yaw), math.cos(yaw))  # 각도를 -π ~ +π 로 정리
    return x, y, yaw


def quaternion_to_yaw(qx, qy, qz, qw):
    """쿼터니언 (x, y, z, w) → 평면 회전각 yaw [rad]."""
    return math.atan2(2.0 * (qw * qz + qx * qy), 1.0 - 2.0 * (qy * qy + qz * qz))


def angle_diff(a, b):
    """두 각도의 차이 a - b 를 -π ~ +π 로 (예: 179° - (-179°) = -2°)."""
    d = a - b
    return math.atan2(math.sin(d), math.cos(d))


class SquareLogic:
    """ROS 와 상관없는 순수한 '판단 로직' — 정사각형 주행.

    mode="feedback" (기본, 좋은 버전)
        직진: /odom 위치로 실제 간 거리를 재고, 방향이 틀어지면 P 제어로 보정
        회전: 실제로 돈 각도를 재고, 목표에 가까워지면 천천히 (P 제어)
    mode="timed" (단순한 버전, 일부러 약점이 있음)
        직진: side/속도 초 동안 그냥 앞으로 (위치를 보지 않음 = 개루프)
        회전: (π/2)/각속도 초 동안 그냥 회전
    → SIL 에서 두 버전을 같은 가상 조건에 넣어 보면, 어느 쪽이 실제 환경에 강한지 로봇 없이 알 수 있습니다.
    """

    def __init__(self, side_m=1.0, lin_speed=0.3, ang_speed=0.6, mode="feedback"):
        self.side, self.v, self.w, self.mode = side_m, lin_speed, ang_speed, mode
        self.state = "FORWARD"          # 상태: FORWARD(직진) → TURN(90° 회전) → FORWARD ...
        self.legs_done = 0              # 지금까지 완성한 변의 수 (4이면 끝)
        self.start = None               # 이번 동작을 시작한 위치/각도 (feedback 모드)
        self.elapsed = 0.0              # 이번 동작을 시작한 뒤 흐른 시간 (timed 모드)

    def update(self, x, y, yaw, dt=0.05):
        """현재 위치(x, y, yaw)와 판단 주기 dt[s]를 받아 (v, w, done) 을 돌려줍니다."""
        if self.legs_done >= 4:
            return 0.0, 0.0, True                           # 정사각형 완성 → 정지
        if self.mode == "timed":
            return self._update_timed(dt)
        if self.start is None:
            self.start = (x, y, yaw)
        sx, sy, syaw = self.start

        if self.state == "FORWARD":
            dist = math.hypot(x - sx, y - sy)               # 시작점에서 얼마나 왔나
            if dist >= self.side:                           # 한 변을 다 갔으면
                self.state, self.start = "TURN", (x, y, yaw)
                return 0.0, 0.0, False
            heading_err = angle_diff(syaw, yaw)             # 똑바로 가도록 방향 오차를 조금 보정 (P 제어)
            return self.v, 1.5 * heading_err, False

        # TURN: 시작 각도에서 +90° 돌 때까지 회전
        turned = angle_diff(yaw, syaw)
        remaining = math.pi / 2 - turned
        if remaining <= 0.02:                               # 약 1° 이내면 회전 끝
            self.legs_done += 1
            self.state, self.start = "FORWARD", (x, y, yaw)
            return 0.0, 0.0, False
        return 0.0, min(self.w, 2.0 * remaining), False      # 목표에 가까워지면 천천히 (P 제어)

    def _update_timed(self, dt):
        self.elapsed += dt
        if self.state == "FORWARD":
            if self.elapsed >= self.side / self.v:          # 계산상 한 변을 갈 시간이 지났으면
                self.state, self.elapsed = "TURN", 0.0
                return 0.0, 0.0, False
            return self.v, 0.0, False
        if self.elapsed >= (math.pi / 2) / self.w:          # 계산상 90° 돌 시간이 지났으면
            self.legs_done += 1
            self.state, self.elapsed = "FORWARD", 0.0
            return 0.0, 0.0, False
        return 0.0, self.w, False
