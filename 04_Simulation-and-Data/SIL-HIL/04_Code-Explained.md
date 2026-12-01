---
title: SIL·HIL 실습 코드 한 줄씩 설명 (초보자용)
aliases: [rclpy 설명, ROS 2 파이썬 노드 설명]
category: 04_Simulation-and-Data/SIL-HIL
level: 입문
status: growing
updated: 2026-11-30
---

# 실습 코드 한 줄씩 설명

> 대상 파일: [code/](code/) 폴더의 `sil_logic.py`, `fake_robot_sim.py`, `square_driver.py`, `latency_probe.py`, `sil_offline_demo.py`
> 파이썬 문법이 처음이어도 따라올 수 있게 썼다. 모르는 용어는 [[00_Terms-for-Beginners]]

## 0. 전체 구조 한눈에
```
 sil_logic.py          ← ROS 없음. 계산·판단만 (정사각형 로직, 위치 계산)
    ▲          ▲
    │ import   │ import
 square_driver.py   fake_robot_sim.py    ← ROS 2 노드. 통신 담당
 (시험받는 SW)        (가짜 로봇)
        └── /cmd_vel ──▶┘
        ┌── /odom ◀─────┘
 sil_offline_demo.py   ← ROS 없이 sil_logic만 써서 여러 조건 시험 + 그림
 latency_probe.py      ← HIL용 왕복 지연 측정 (ping / pong)
```
**왜 이렇게 나눴나?** "통신"과 "판단"을 섞어 두면 버그가 났을 때 어느 쪽 문제인지 찾기 어렵다. 판단 로직을 따로 두면 ROS 없이도 시험할 수 있다(`sil_offline_demo.py`).

---

## 1. ROS 2 파이썬 노드의 기본 뼈대
모든 ROS 2 파이썬 노드는 거의 이 모양이다. **이 뼈대만 이해하면 나머지는 응용**이다.
```python
import rclpy                          # (1) ROS 2 파이썬 라이브러리 불러오기
from rclpy.node import Node           # (2) 노드의 "기본 설계도"
from geometry_msgs.msg import Twist   # (3) 사용할 메시지 형식 불러오기

class MyNode(Node):                   # (4) 기본 설계도를 물려받아 내 노드 만들기
    def __init__(self):               # (5) 노드가 처음 만들어질 때 한 번 실행
        super().__init__("my_node")   # (6) 노드 이름 등록
        self.pub = self.create_publisher(Twist, "/cmd_vel", 10)        # (7) 보내는 통로
        self.create_subscription(Twist, "/cmd_vel", self.on_msg, 10)   # (8) 받는 통로
        self.create_timer(0.1, self.tick)                              # (9) 0.1초마다 tick 실행

    def on_msg(self, msg):            # (10) 메시지가 오면 자동 실행 (콜백)
        print(msg.linear.x)

    def tick(self):                   # (11) 타이머가 울릴 때마다 자동 실행
        m = Twist(); m.linear.x = 0.2
        self.pub.publish(m)           # (12) 메시지 보내기

def main():
    rclpy.init()                      # (13) ROS 2 통신 시작
    node = MyNode()                   # (14) 노드 만들기 (__init__ 실행)
    rclpy.spin(node)                  # (15) 콜백이 계속 돌도록 무한 대기 (Ctrl+C로 종료)
    rclpy.shutdown()                  # (16) 통신 종료

if __name__ == "__main__":            # (17) 이 파일을 직접 실행했을 때만 main() 실행
    main()
```
| 번호 | 설명 |
|---|---|
| (1)~(3) | `import` = 다른 사람이 만든 코드를 가져다 쓰기. `geometry_msgs`는 위치·속도 관련 메시지 묶음 |
| (4) | `class` = 설계도. `(Node)` = ROS 2가 준 기본 노드 기능(통신, 로그, 시계)을 물려받는다 |
| (5) `__init__` | 노드가 생길 때 한 번 실행되는 "준비" 함수. 통로를 여기서 만든다 |
| (6) `super().__init__("my_node")` | 부모(Node)의 준비도 실행하고, 노드 이름을 정한다. `ros2 node list`에 이 이름이 보인다 |
| (7) `create_publisher(형식, 토픽, 10)` | "이 토픽에 이 형식으로 보낼게". **10 = 큐 크기**: 상대가 바빠서 못 받으면 최대 10개까지 쌓아 둠 |
| (8) `create_subscription(형식, 토픽, 함수, 10)` | "이 토픽에 오는 메시지를 받으면 이 함수를 불러 줘" |
| (9) `create_timer(주기, 함수)` | 일정 시간마다 함수를 부른다 = **제어 루프** |
| (10), (11) | 콜백 함수. **내가 직접 부르지 않는다.** ROS 2가 알아서 부른다 |
| `self` | "이 노드 자신". `self.pub`처럼 노드에 값을 저장해 두면 다른 함수에서도 쓸 수 있다 |
| (15) `spin` | 이벤트(메시지 도착, 타이머)를 기다렸다가 콜백을 실행하는 무한 반복. 이게 없으면 콜백이 안 불린다 |

## 2. `sil_logic.py` — 계산과 판단
### `unicycle_step(x, y, yaw, v, w, dt)` — 로봇을 dt초 움직이기
```python
x += v * math.cos(yaw) * dt    # 앞으로 가는 속도를 x, y 성분으로 나눠 더함
y += v * math.sin(yaw) * dt
yaw += w * dt                  # 회전 속도 × 시간 = 돈 각도
yaw = math.atan2(math.sin(yaw), math.cos(yaw))   # 각도를 -π ~ +π 범위로 정리 (370° → 10°)
```
- 예: yaw = 0(오른쪽을 봄), v = 0.3 m/s, dt = 0.02 s → x가 0.006 m(6 mm) 늘어남
- 이 식은 [[05_Mobile-Robot-Kinematics]]의 오도메트리 식과 같다

### `yaw_to_quaternion` / `quaternion_to_yaw` — 각도 ↔ 쿼터니언
- ROS 2 메시지는 회전을 **쿼터니언 (x, y, z, w)**으로 저장한다 → [[01_Frames-and-Rotations]]
- 평면에서는 z축으로만 도니까: `(0, 0, sin(yaw/2), cos(yaw/2))`
- 예: yaw = 90° → (0, 0, 0.707, 0.707)

### `angle_diff(a, b)` — 각도 차이를 똑바로 계산
- 179°와 −179°의 차이는 358°가 아니라 **−2°**다. `atan2(sin, cos)`로 감싸면 항상 −180°~180°가 된다.

### `class SquareLogic` — 정사각형 주행 판단 (상태 기계)
**상태 기계(State machine)**: "지금 무엇을 하는 중인지(상태)"를 기억하고, 조건이 맞으면 다음 상태로 넘어간다.
```
  FORWARD ──(1 m 다 감)──▶ TURN ──(90° 다 돔)──▶ FORWARD ... (4번 반복하면 끝)
```
| 코드 | 설명 |
|---|---|
| `self.state = "FORWARD"` | 처음엔 직진 상태 |
| `self.legs_done` | 완성한 변 개수. 4가 되면 `done=True` |
| `self.start` | 지금 동작을 시작한 위치·각도. "얼마나 왔나"를 재는 기준 |
| `dist = math.hypot(x - sx, y - sy)` | 시작점에서 현재까지 거리 = √(Δx² + Δy²) |
| `heading_err = angle_diff(syaw, yaw)` / `return self.v, 1.5 * heading_err` | 직진하면서 방향이 틀어지면 반대로 살짝 돌려 바로잡음. **P 제어**(오차에 비례) → [[02_PID]] |
| `remaining = math.pi / 2 - turned` | 90°까지 남은 각도 |
| `min(self.w, 2.0 * remaining)` | 많이 남았으면 최대 속도, 거의 다 왔으면 천천히 → 지나치지 않게 |
| `mode="timed"` | 비교용 약한 버전. 위치를 안 보고 시간만 잼 |

## 3. `fake_robot_sim.py` — 가짜 로봇
| 부분 | 설명 |
|---|---|
| `declare_parameter("rate_hz", 50.0)` | 설정값 선언 + 기본값. 실행 시 `--ros-args -p rate_hz:=100.0`으로 바꿀 수 있다 |
| `self.get_parameter("rate_hz").value` | 설정값 읽기 |
| `self.x, self.y, self.yaw = 0.0, 0.0, 0.0` | **진짜 위치**. 시뮬레이터만 안다 |
| `self.cmd_queue = [(0.0, 0.0)] * (self.delay + 1)` | 지연을 흉내 내는 **대기열**. 들어온 명령이 `delay` 칸 뒤에 나온다 |
| `on_cmd_vel(self, msg)` | `/cmd_vel`이 오면 실행. `msg.linear.x`(앞뒤), `msg.angular.z`(회전)만 쓴다. 최대 속도를 넘으면 잘라낸다(실제 모터 한계 흉내) |
| `step(self)` | 50 Hz 타이머. ① 대기열에서 명령 꺼내기 → ② `unicycle_step`으로 움직이기 → ③ `/odom` 발행 |
| `msg.header.stamp = self.get_clock().now().to_msg()` | "이 데이터가 언제 만들어졌나" 기록. `use_sim_time`이면 시뮬레이션 시각 |
| `frame_id = "odom"`, `child_frame_id = "base_link"` | "odom 좌표계에서 본 base_link(로봇 몸)의 위치"라는 뜻 (ROS 관례 이름) |
| `random.gauss(0.0, self.noise)` | 평균 0, 표준편차 `noise`인 잡음. 센서가 완벽하지 않음을 흉내 |

## 4. `square_driver.py` — 시험받는 소프트웨어
| 부분 | 설명 |
|---|---|
| `self.pose = None` | 처음엔 위치를 모른다 |
| `on_odom` | `/odom`이 오면 위치를 꺼내 저장. 쿼터니언은 `quaternion_to_yaw`로 각도로 바꾼다 |
| `control_loop` (20 Hz) | ① 위치를 모르면 **아무것도 안 함(안전)** → ② `SquareLogic.update`로 (v, w) 계산 → ③ `Twist`에 담아 `/cmd_vel`로 발행 |
| `raise SystemExit` | 다 끝나면 노드를 종료하라는 신호 |
| `except (..., ExternalShutdownException)` | `docker stop`·`docker compose down`처럼 **밖에서 종료 신호**를 보내면 rclpy가 이 예외를 낸다. 잡아서 조용히 끝낸다 (Docker로 실제 실행하다가 발견해서 추가함) |
| `node.cmd_pub.publish(Twist())` | 종료 직전에 **속도 0 명령**을 꼭 보낸다. 안 그러면 로봇이 마지막 명령대로 계속 굴러갈 수 있다 (실제 로봇에서 매우 중요) |

### 실행 옵션 해석
```bash
python3 square_driver.py --ros-args -r /odom:=/chassis/odom -p use_sim_time:=true -p side_m:=2.0
```
| 조각 | 뜻 |
|---|---|
| `--ros-args` | 여기부터는 ROS 2용 옵션 |
| `-r /odom:=/chassis/odom` | **리매핑**: 코드 안의 `/odom`을 실제로는 `/chassis/odom`에 연결. 코드를 고치지 않고 상대를 바꾼다 = SIL의 핵심 도구 |
| `-p use_sim_time:=true` | **파라미터**: 시뮬레이터 시계를 따른다 |
| `-p side_m:=2.0` | 정사각형 한 변을 2 m로 |

## 5. `latency_probe.py` — 왕복 지연 측정
| 부분 | 설명 |
|---|---|
| `UInt8MultiArray` | 바이트 묶음 메시지. 크기를 마음대로 바꿔 "가벼운 데이터 vs 영상만큼 무거운 데이터"를 시험한다 |
| `self.seq.to_bytes(4, "little")` | 일련번호(0, 1, 2…)를 앞 4바이트에 넣는다. 돌아왔을 때 몇 번째 메시지인지 안다 |
| `time.perf_counter()` | 이 컴퓨터의 정밀한 스톱워치. **같은 컴퓨터에서 보낸 시각과 받은 시각을 비교**하므로 두 PC 시계가 달라도 괜찮다 |
| `Pong`의 `lambda m: self.pub.publish(m)` | 받은 메시지를 **그대로** 돌려보내는 한 줄짜리 함수 |
| `report()` | 평균, 중간값, p95(상위 5% 느린 값), 최대값 출력 |
| `sys.argv[1]` | 실행할 때 준 첫 번째 단어 (`ping` 또는 `pong`) |

## 6. `sil_offline_demo.py` — ROS 없이 여러 조건 시험
```python
for row, mode in enumerate(["timed", "feedback"]):      # 두 버전의 소프트웨어
    for ax, (name, kw) in zip(axs[row], cases):         # 네 가지 가상 조건
        path, t, done = run(mode=mode, **kw)            # 시뮬레이션 실행
```
`run()` 안에서 일어나는 일 (= 아주 작은 시뮬레이터):
| 줄 | 설명 |
|---|---|
| `if k % every == 0:` | 시뮬레이터는 50 Hz, 소프트웨어는 20 Hz로 판단 (실제처럼 속도가 다름) |
| `logic.update(x + random.gauss(0, noise), ...)` | 소프트웨어는 **잡음 섞인 위치**를 본다 |
| `queue.append(cmd); v, w = queue.pop(0)` | 명령이 대기열을 거쳐 **늦게** 바퀴에 전달된다 |
| `w * (1.0 - slip)` | 바퀴가 미끄러져 명령보다 덜 돈다 |
| `**kw` | 사전(`{"noise": 0.02}`)을 `noise=0.02`처럼 풀어서 함수에 넘기는 파이썬 문법 |

## 7. 자주 막히는 부분
| 증상 | 원인 → 해결 |
|---|---|
| `ModuleNotFoundError: No module named 'rclpy'` | ROS 2 환경을 안 불러옴 → `source /opt/ros/jazzy/setup.bash` |
| `ModuleNotFoundError: No module named 'sil_logic'` | `code/` 폴더 밖에서 실행함 → `cd .../SIL-HIL/code` 후 실행 |
| driver가 "waiting for /odom"에서 멈춤 | 가짜 로봇이 안 켜졌거나 토픽 이름이 다름 → `ros2 topic list`, 리매핑 |
| 로봇이 안 멈추고 계속 감 | driver를 강제로 끈 경우 → 다른 터미널에서 `ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{}"` |
| `.venv`의 파이썬에서 rclpy가 안 됨 | ROS 2 노드는 **시스템 파이썬**(`python3`)으로 실행. `.venv`는 그림 그리기 전용 |
