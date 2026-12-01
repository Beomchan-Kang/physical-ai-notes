---
title: 코드 설명 — mask_counter.py · speed_controller.py
aliases: [HintDecider, ramp, rclpy 노드 구조, declare_parameter, create_subscription, create_timer]
category: 08_Projects-and-Labs
level: 입문
status: growing
updated: 2026-12-01
---

# 코드 설명 — mask_counter.py · speed_controller.py

> 파이썬을 처음 보는 사람 기준으로, 두 파일을 덩어리별로 설명합니다. 전체 코드: [code/mask_counter.py](code/mask_counter.py) · [code/speed_controller.py](code/speed_controller.py)

## 0. ROS 2 파이썬 노드의 뼈대 (두 파일 공통)

```python
import rclpy                              # ROS 2 파이썬 라이브러리
from rclpy.node import Node

class MyNode(Node):                       # 'Node' 를 바탕으로 내 노드를 만든다
    def __init__(self):                   # 처음 한 번 실행: 준비
        super().__init__("my_node")       # 노드 이름 (ros2 node list 에 보이는 이름)
        self.create_subscription(...)     # 듣기: 메시지가 오면 이 함수를 불러 줘
        self.create_publisher(...)        # 말하기 준비
        self.create_timer(0.05, ...)      # 0.05 초마다 이 함수를 불러 줘

def main():
    rclpy.init()                          # ROS 2 시작
    node = MyNode()
    rclpy.spin(node)                      # 계속 돌면서 메시지·타이머를 처리 (Ctrl+C 까지)
```

| 말 | 뜻 | 비유 |
|---|---|---|
| `class` | 설계도. 데이터(`self.xxx`)와 함수(`def`)를 묶음 | 로봇 부품 하나의 설명서 |
| `def 함수(self, ...)` | 일을 하는 묶음. `self` 는 "나 자신(이 노드)" | |
| `self.count = 0` | 노드가 기억하는 값 | 메모장 |
| 콜백 (callback) | "이런 일이 생기면 불러 줘" 하고 맡겨 둔 함수 | 초인종이 울리면 문 열기 |
| `spin` | 초인종을 계속 기다리는 상태 | |

## 1. mask_counter.py

### 1-1. 파라미터 (실행할 때 바꿀 수 있는 설정)
```python
p = self.declare_parameter
slow_ratio = p("slow_ratio", 0.05).value
stop_ratio = p("stop_ratio", 0.15).value
```
- `declare_parameter("이름", 기본값)` → 실행할 때 `-p slow_ratio:=0.03` 처럼 바꿀 수 있습니다. 코드를 고칠 필요가 없어요.
- `p = self.declare_parameter` 는 긴 이름을 `p` 로 줄여 쓰려는 것뿐입니다.

| 파라미터 | 기본값 | 뜻 |
|---|---|---|
| `mask_topic` | `/unet/raw_segmentation_mask` | 들을 토픽 |
| `person_class` | 1 | 사람을 뜻하는 픽셀 값 |
| `slow_ratio` | 0.05 | 이보다 크면 SLOW (5 %) |
| `stop_ratio` | 0.15 | 이보다 크면 STOP (15 %) |
| `hysteresis` | 0.01 | 풀릴 때 1 %p 더 내려가야 함 |
| `up_frames` | 2 | 위험 쪽 변경에 필요한 연속 프레임 |
| `down_frames` | 10 | 안전 쪽 변경에 필요한 연속 프레임 |
| `roi_x_min/max`, `roi_y_min/max` | 0~1 | 셀 영역 (화면 비율) |

### 1-2. 듣기 · 말하기 준비
```python
self.create_subscription(Image, topic, self.on_mask, qos_profile_sensor_data)
self.speed_pub = self.create_publisher(String, "/speed_hint", 10)
self.ratio_pub = self.create_publisher(Float32, "/person_ratio", 10)
```
| 부분 | 뜻 |
|---|---|
| `Image` | 메시지 종류 (이미지) |
| `self.on_mask` | 마스크가 올 때마다 부를 함수 |
| `qos_profile_sensor_data` | 센서용 통신 규칙: 늦은 건 버리고 최신 것 위주. 카메라·마스크에 알맞음 |
| `10` | 보내기 대기열 크기 (보통 10) |

### 1-3. 마스크 → 숫자 표
```python
mask = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.step)[:, :msg.width]
```
| 단계 | 결과 (960×544 기준) |
|---|---|
| `msg.data` | 바이트 522,240 개가 한 줄로 |
| `np.frombuffer(..., dtype=np.uint8)` | 0~255 숫자 522,240 개 |
| `.reshape(msg.height, msg.step)` | 544 줄 × 960 칸 표 (`step` = 한 줄 바이트 수. 보통 width 와 같음) |
| `[:, :msg.width]` | 모든 줄(`:`)에서 앞 960 칸만. 줄 끝에 여백이 붙어 오는 경우 대비 |

### 1-4. ROI 안에서 사람 비율
```python
roi = mask[y0:y1, x0:x1]
person = float(np.count_nonzero(roi == self.person_class)) / roi.size
```
- `roi == 1` → 사람이면 True 인 표
- `np.count_nonzero(...)` → True 개수 = 사람 픽셀 수
- `/ roi.size` → 전체 칸 수로 나눔 = 비율

**계산 예:** 사람 픽셀 26,112 개 ÷ 522,240 = 0.05 = **5 %**
ROI 를 가로 0.25~0.75 로 줄이면 칸 수가 절반(261,120)이 되므로, 같은 사람이 가운데 있으면 비율은 **두 배(10 %)** 로 나옵니다 → ROI 를 쓰면 문턱도 다시 맞춰야 합니다.

### 1-5. 판단기 HintDecider (핵심)
```python
def _target(self, r):
    stop_th = self.stop_ratio - (self.hyst if self.level == STOP else 0.0)
    slow_th = self.slow_ratio - (self.hyst if self.level >= SLOW else 0.0)
    if r > stop_th: return STOP
    if r > slow_th: return SLOW
    return GO
```
- **지금 단계에 따라 문턱이 달라집니다.** GO 일 때 SLOW 문턱은 5 %, 이미 SLOW 면 4 %.
- 그래서 4.5 % ↔ 5.5 % 를 오가도 한 번 SLOW 가 되면 계속 SLOW (깜빡임 없음).

```python
def update(self, r):
    t = self._target(r)
    if t == self.level: ...취소...
    if t != self.pending: self.pending, self.count = t, 0
    self.count += 1
    need = self.up_frames if t > self.level else self.down_frames
    if self.count >= need: self.level = t
```
- 새 단계가 **연속으로 `need` 번** 나와야 진짜로 바꿉니다.
- `t > self.level` (더 위험한 쪽, 예: GO→SLOW) 이면 2 번, 반대(SLOW→GO)면 10 번.
- **왜 다르게?** 위험은 빨리 반응하고, 안심은 천천히. 사람이 잠깐 가려진 한두 프레임 때문에 다시 출발하면 위험하니까요.

**손으로 따라가 보기** (slow 5 %, hyst 1 %p, up 2, down 10)

| 프레임 | 비율 | 문턱 | 후보 | 연속 | 결과 |
|---|---|---|---|---|---|
| 1 | 4.8 % | 5 % | GO | — | GO |
| 2 | 5.3 % | 5 % | SLOW | 1 | GO (아직 1번) |
| 3 | 5.1 % | 5 % | SLOW | 2 | **SLOW** |
| 4 | 4.6 % | **4 %** | SLOW | — | SLOW (4 % 위라 유지) |
| 5 | 3.8 % | 4 % | GO | 1 | SLOW |
| 6~14 | 3.5 % | 4 % | GO | 2~10 | 14번째에 **GO** |

### 1-6. 발행 · 로그
```python
hint = String(data=NAMES[self.decider.update(person)])
self.speed_pub.publish(hint)
```
- `NAMES = ("GO", "SLOW", "STOP")` → 숫자 0/1/2 를 글자로.
- 힌트가 **바뀔 때만** WARN(노란색) 로그, 평소 로그는 `throttle_duration_sec=0.5` 로 0.5 초에 한 줄.

### 1-7. 지연 · 처리 속도
```python
now = self.get_clock().now().nanoseconds
stamp = msg.header.stamp.sec * 10**9 + msg.header.stamp.nanosec
delay_ms = (now - stamp) / 1e6
```
- `use_sim_time:=true` 면 `now` 도 Isaac Sim 시계 → 지연이 의미 있음 (예: 67 ms).
- rosbag 에 붙일 때는 `ros2 bag play --clock` + `use_sim_time:=true` 를 같이 ([6-5 노트](../../05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/06_Mask-Counter-and-sim-time.md) 4절).

## 2. speed_controller.py

### 2-1. 파라미터
| 파라미터 | 기본값 | 뜻 |
|---|---|---|
| `go_speed` | 0.5 m/s | GO 일 때 속도 |
| `slow_speed` | 0.2 m/s | SLOW 일 때 속도 |
| `accel` | 0.3 m/s² | 속도를 올릴 때 1초에 최대 얼마나 |
| `decel` | 0.6 m/s² | GO→SLOW 처럼 줄일 때 |
| `brake_decel` | 1.5 m/s² | 멈출 때 (가장 셈) |
| `hint_timeout` | 1.0 s | 힌트가 이만큼 안 오면 멈춤 |
| `rate_hz` | 20 | `/cmd_vel` 을 1초에 몇 번 |
| `cmd_vel_topic` | `/cmd_vel` | 보낼 토픽 이름 |
| `enabled` | true | false 면 안 보냄 (연습 모드) |

### 2-2. 힌트 받기
```python
def on_hint(self, msg):
    self.hint = msg.data.strip().upper()
    self.hint_time = self.get_clock().now()
```
- 받은 글자를 기억하고, **받은 시각도 기억**합니다 (TIMEOUT 판단용).
- `.strip().upper()` → `" go "` 처럼 와도 `"GO"` 로.

### 2-3. 타이머 (1초에 20번)
```python
hint = self.hint
if self.hint_time is None or (now - self.hint_time).nanoseconds / 1e9 > self.timeout:
    hint = "TIMEOUT"
target = self.speeds.get(hint, 0.0)
```
- 힌트를 한 번도 못 받았거나(`None`), 1 초 넘게 못 받았으면 → `TIMEOUT`
- `self.speeds.get(hint, 0.0)` → 표에서 찾고, 없으면(TIMEOUT · 이상한 글자) **0** = 멈춤.
  → 무언가 잘못되면 **멈추는 쪽으로** 기울도록 만든 것 (fail-safe).

### 2-4. ramp — 부드럽게 바꾸기
```python
def ramp(v, target, accel, decel, dt):
    dv = target - v
    step = accel * dt if abs(target) > abs(v) else decel * dt
    return v + max(-step, min(step, dv))
```
- 한 번(0.05 초)에 바꿀 수 있는 최대량 `step` 을 정하고, 차이 `dv` 를 그 안으로 자릅니다.

**계산 예 1 — 출발** (v=0 → 0.5, accel 0.3, dt 0.05): step = 0.015 → 0.015, 0.030, … → **0.5 / 0.3 ≈ 1.7 초** 걸림
**계산 예 2 — GO→SLOW** (0.5 → 0.2, decel 0.6): step = 0.03 → 0.47, 0.44, … → **0.3 / 0.6 = 0.5 초**
**계산 예 3 — 정지** (0.2 → 0, brake 1.5): step = 0.075 → 0.125, 0.05, 0 → **약 0.15 초**

> 실제 ROS 2 실행 기록(그림)에서도 이 시간대로 바뀌었습니다 → [README](README.md) 4절

### 2-5. 보내기
```python
cmd = Twist()
cmd.linear.x = self.v
self.pub.publish(cmd)
```
- `Twist` = 선속도 `linear (x, y, z)` + 각속도 `angular (x, y, z)`. 전부 0 으로 시작.
- 앞으로만 가니까 `linear.x` 만 넣습니다. 회전(`angular.z`)은 0.
- 5일차 OmniGraph의 **ROS2 Subscribe Twist** 가 이걸 받아 Differential Controller → 바퀴로 보냅니다 ([5-3 노트](../2026-11-30_Nova-Carter-OmniGraph-ROS2.md)).

### 2-6. Ctrl+C 로 끌 때 정지 명령 보내기
```python
rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
...
finally:
    node.send_stop()          # Twist() (전부 0) 을 3 번 보냄
```
- 보통 rclpy 는 Ctrl+C 를 받으면 **통신부터 닫아 버려서** 마지막 메시지를 못 보냅니다.
- `SignalHandlerOptions.NO` 로 그 동작을 끄면, 파이썬의 `KeyboardInterrupt` 만 생기고 통신은 살아 있음 → `finally` 에서 정지 명령을 보낼 수 있습니다.
- 확인 결과: Ctrl+C 직전 `/cmd_vel` = `0.5 0.5 0.5`, 직후 `0.0 0.0 0.0`.

## 3. 두 파일을 나눈 이유

| 나누면 좋은 점 | 예 |
|---|---|
| 하나씩 시험 가능 | 운전 노드를 `enabled:=false` 로 두고 판단만 확인 |
| 바꾸기 쉬움 | 판단을 LiDAR 거리로 바꿔도 운전 노드는 그대로 (`/speed_hint` 만 같으면 됨) |
| 고장 나도 안전 | 판단 노드가 죽으면 운전 노드가 TIMEOUT 으로 멈춤 |
| HIL 로 옮기기 쉬움 | 7일차에 노드별로 다른 PC 에서 돌릴 수 있음 |
