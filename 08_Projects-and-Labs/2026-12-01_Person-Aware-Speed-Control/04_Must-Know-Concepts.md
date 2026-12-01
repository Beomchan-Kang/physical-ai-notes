---
title: 꼭 알아야 할 개념 — 사람 인식 감속·정지
aliases: [핀홀 모델, 히스테리시스, 디바운스, rate limiter, 가감속 제한, 워치독, fail-safe, 정지 거리, 반응 시간, twist_mux, QoS, 연결 요소]
category: 08_Projects-and-Labs
level: 입문~중급
status: growing
updated: 2026-12-01
---

# 꼭 알아야 할 개념 — 사람 인식 감속·정지

> 이 실습 코드에 들어 있는 생각들을 하나씩 풀었습니다. 숫자 예제를 직접 따라 계산해 보세요.
> 맨 아래 **[9. Isaac Sim에서 해 보기](#9-isaac-sim에서-해-보기)** 에 실습 예제를 모았습니다.

## 목차
1. [픽셀 비율은 '거리'의 대신이다](#1-픽셀-비율은-거리의-대신이다)
2. [사람 '수' 세기 — 비율과 다르다](#2-사람-수-세기--비율과-다르다)
3. [히스테리시스와 연속 프레임 확인](#3-히스테리시스와-연속-프레임-확인)
4. [가감속 제한 (ramp)](#4-가감속-제한-ramp)
5. [반응 시간과 정지 거리](#5-반응-시간과-정지-거리)
6. [고장 나면 멈추게: 워치독 · fail-safe · 안전한 종료](#6-고장-나면-멈추게-워치독--fail-safe--안전한-종료)
7. [ROS 2 에서 주의할 것: sim time · QoS · /cmd_vel 은 한 명만](#7-ros-2-에서-주의할-것-sim-time--qos--cmd_vel-은-한-명만)
8. [실제 로봇이라면 무엇이 달라지나](#8-실제-로봇이라면-무엇이-달라지나)
9. [Isaac Sim에서 해 보기](#9-isaac-sim에서-해-보기)

---

## 1. 픽셀 비율은 '거리'의 대신이다

카메라는 거리를 직접 재지 못합니다. 대신 **가까운 물체는 크게, 먼 물체는 작게** 찍힙니다. 이 실습은 "사람이 화면에서 차지하는 비율"을 거리 대신 씁니다.

### 핀홀(바늘구멍) 카메라 공식
```
화면 크기(픽셀) = f × 실제 크기(m) / 거리(m)          f = 초점거리(픽셀)
f = (이미지 너비 / 2) / tan(가로 화각 / 2)
```
- 길이는 `1 / 거리`, **넓이(=픽셀 수)는 `1 / 거리²`** 에 비례합니다.
- → 거리가 **절반**이 되면 사람 픽셀은 **4배**.

**계산 예** (960×544, 가로 화각 90° → f = 480 / tan 45° = **480 px**, 사람 폭 0.35 m · 키 1.7 m)

| 거리 | 화면 폭 = 480×0.35/d | 화면 키 = 480×1.7/d | 픽셀 수 | 비율 (÷522,240) |
|---|---|---|---|---|
| 4 m | 42 px | 204 px | 8,568 | **1.6 %** |
| 2.3 m | 73 px | 355 px | 25,915 | **5.0 %** → SLOW |
| 1.07 m | 157 px | 496 px (머리 쪽이 화면 위로 잘림) | 77,872 | **14.9 %** → STOP 직전 |

![ratio vs distance](images/psc_02_ratio_vs_distance.png)

> ⚠️ 이 숫자들은 **가정**입니다. Isaac Sim의 Nova Carter 카메라는 해상도·화각·높이가 다르고, 1920×1200 영상을 UNet 입력 960×544 로 줄일 때 가로세로 비율이 달라서 잘리거나 여백이 생깁니다. **그래서 문턱은 장면에서 직접 재서 정합니다** ([02](02_Step-by-Step.md) 5단계).

### 비율로 거리를 대신할 때의 함정

| 상황 | 무슨 일이 생기나 | 대책 |
|---|---|---|
| 키 큰 사람 / 아이 / 앉은 사람 | 같은 거리라도 비율이 다름 → 멈추는 거리가 달라짐 | 여유 있게 문턱 잡기, 깊이(depth) 센서 함께 쓰기 |
| 사람이 여러 명 | 4 m 에 3 명(1.6 % × 3 = 4.8 %) ≈ 2.3 m 에 1 명 → 멀리 있는데 SLOW | 2절처럼 사람별로 따로 보기 |
| **너무 가까움** | 몸이 화면 밖으로 잘리거나 모델이 못 알아봄 → 비율이 **떨어져서 다시 GO** 가 될 수 있음 | STOP 거리를 넉넉히, 한 번 STOP 이면 사람이 확실히 사라질 때까지 유지 (`down_frames`) |
| 옆 통로의 사람 | 부딪힐 일 없는데 멈춤 | ROI 로 길 부분만 세기 |
| 모델 실수 (사람 아닌 것을 사람으로) | 괜히 멈춤 / 사람을 놓치면 위험 | 모델 비교([모델 노트](../../05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/08_Model-Comparison-vanilla-vs-shuffleseg.md)), 여러 센서 함께 |

## 2. 사람 '수' 세기 — 비율과 다르다

교재 과제 제목은 "사람 **수**에 따라"지만 실제 조건은 "사람 **비율**"입니다. 진짜 사람 수를 세려면:

| 방법 | 설명 | 한계 |
|---|---|---|
| **연결 요소(connected components)** | 마스크에서 서로 붙은 '사람 덩어리'를 하나로 셈 | 두 사람이 겹치면 1 명으로 셈 |
| **인스턴스 분할 / 검출** | 모델이 사람마다 다른 번호나 상자를 줌 | 다른 모델 필요 (PeopleSemSegNet 은 의미 분할) |

연결 요소 예 (scipy 사용):
```python
from scipy import ndimage
labels, n = ndimage.label(mask == 1)                    # n = 사람 덩어리 수
sizes = ndimage.sum(mask == 1, labels, range(1, n + 1)) # 덩어리별 픽셀 수
people = int((sizes > 2000).sum())                      # 너무 작은 덩어리(잡음) 빼고 셈
biggest = sizes.max() / mask.size if n else 0.0         # 가장 가까운(큰) 사람의 비율
```
→ "가장 큰 덩어리의 비율"로 판단하면 2절 표의 '여러 명' 함정을 피할 수 있습니다.

## 3. 히스테리시스와 연속 프레임 확인

### 문제: 문턱 근처의 깜빡임
비율은 프레임마다 조금씩 흔들립니다(잡음). 4.8 % ↔ 5.2 % 를 오가면 `ratio > 5 %` 만 쓰는 코드는 SLOW/GO 를 계속 바꿉니다 → 로봇이 덜컥덜컥.

### 해결 두 가지
| 방법 | 뜻 | 이 코드에서 |
|---|---|---|
| **히스테리시스 (hysteresis)** | 켜지는 문턱과 꺼지는 문턱을 다르게 | SLOW 켜짐 5 %, 꺼짐 4 % |
| **연속 프레임 확인 (debounce)** | 같은 결과가 N 번 연속 나와야 바꿈 | 위험 쪽 2 번, 안전 쪽 10 번 |

일상 예: 에어컨 온도 조절기. 26 °C 에서 켜고 24 °C 에서 끄면 26 °C 근처에서 켰다 껐다 하지 않습니다.

![hysteresis](images/psc_04_hysteresis.png)
→ 같은 잡음 섞인 값에서 단순 비교는 **32 번** 바뀌고, 히스테리시스+연속 확인은 **2 번**(SLOW 켜짐, 꺼짐)만 바뀝니다.

### 대가: 반응이 늦어진다
`up_frames=2` 이면 마스크 2 장을 기다립니다. 18 Hz 면 2 / 18 ≈ **0.11 초** 늦어짐 → 5절 정지 거리에 더해야 합니다.
**위험 쪽은 작게(빨리), 안전 쪽은 크게(천천히)** 잡는 이유입니다.

## 4. 가감속 제한 (ramp)

속도 명령을 0.5 → 0 으로 한 번에 바꾸면?
- 실제 로봇: 바퀴가 미끄러지거나, 위가 무거우면 앞으로 기울거나, 실은 짐이 쏟아집니다.
- 시뮬레이션: 물리 엔진에서 로봇이 튀거나 흔들릴 수 있습니다.

그래서 **1 초에 바꿀 수 있는 속도의 양(가속도, m/s²)** 을 제한합니다.

| 상황 | 이 코드 | 0.5 → 목표 걸리는 시간 |
|---|---|---|
| 출발·가속 | 0.3 m/s² | 0 → 0.5 : 1.7 초 |
| GO → SLOW | 0.6 m/s² | 0.5 → 0.2 : 0.5 초 |
| 정지 | 1.5 m/s² | 0.2 → 0 : 0.13 초 |

**비교 감각:** 1.5 m/s² ≈ 0.15 g. 사람이 걷다가 서는 정도의 감속입니다. 자동차 급정거는 약 8 m/s².
**원칙:** 줄일 때는 세게(안전), 올릴 때는 부드럽게(편안함).

## 5. 반응 시간과 정지 거리

### 공식
```
정지 거리 = 속도 × 반응 시간  +  속도² / (2 × 감속도)
            (알아채는 동안 그냥 감)   (브레이크 밟고 서는 동안)
```

### 이 시스템의 반응 시간 쪼개 보기 (vanilla, Isaac Sim, 강사 PC 기준)
| 구간 | 시간 | 근거 |
|---|---|---|
| 카메라 → 분할 마스크 도착 | 67 ms | 6-5 강사 PC 측정 |
| 연속 프레임 확인 (`up_frames=2`) | 약 110 ms | 2 장 ÷ 18 Hz |
| speed_controller 타이머 | 최대 50 ms | 20 Hz |
| Isaac Sim 이 `/cmd_vel` 받아 바퀴에 적용 | 1 프레임 정도 | 시뮬레이션 주기에 따라 |
| **합계** | **약 0.23 초** | |

### 계산 예
| 상황 | 반응 구간 | 제동 구간 | 정지 거리 |
|---|---|---|---|
| SLOW 0.2 m/s 에서 STOP | 0.2 × 0.23 = 0.046 m | 0.2² / 3.0 = 0.013 m | **약 6 cm** |
| GO 0.5 m/s 에서 바로 STOP (갑자기 나타난 사람) | 0.5 × 0.23 = 0.115 m | 0.5² / 3.0 = 0.083 m | **약 20 cm** |
| HIL (7일차), 네트워크로 +50 ms 가정 | 0.5 × 0.28 = 0.14 m | 0.083 m | **약 22 cm** |
| 속도 1.0 m/s 로 올리면 | 1.0 × 0.23 = 0.23 m | 1.0 / 3.0 = 0.33 m | **약 56 cm** |

![stopping distance](images/psc_05_stopping_distance.png)

**알 수 있는 것**
- 속도를 두 배로 하면 제동 구간은 **네 배** (속도²). 빠를수록 STOP 문턱을 훨씬 멀리 잡아야 합니다.
- 그래서 **SLOW 단계가 중요**합니다: 미리 느려져 있으면 갑자기 STOP 이 돼도 짧게 섭니다.
- 가벼운 모델(shuffleseg)로 지연·Hz 가 좋아지면 반응 구간이 줄어듭니다 → [모델 노트](../../05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/08_Model-Comparison-vanilla-vs-shuffleseg.md) 6절.

## 6. 고장 나면 멈추게: 워치독 · fail-safe · 안전한 종료

| 개념 | 뜻 | 이 코드에서 |
|---|---|---|
| **Fail-safe** | 고장 나면 안전한 쪽(정지)으로 | 모르는 힌트 → 0, 첫 힌트 전 → 0 |
| **워치독 (watchdog)** | "일정 시간 안에 소식이 없으면 이상" 이라고 보는 감시 | 힌트가 1 초 넘게 없으면 TIMEOUT → 정지 |
| **안전한 종료** | 끌 때 정지 명령을 남기고 끔 | Ctrl+C → `Twist()` 3 번 |

**왜 꼭 필요한가 — Isaac Sim 의 Subscribe Twist 는 마지막 값을 기억합니다.**
`/cmd_vel` 이 끊겨도 로봇은 **마지막으로 받은 속도로 계속 갑니다.** 그래서
- 판단 노드(mask_counter)나 UNet 이 죽으면 → 워치독이 0 을 보냄
- 운전 노드(speed_controller) 자체가 죽으면 → 그건 아무도 못 막음 → 끌 때 반드시 Ctrl+C (창 X 버튼 ✗)

실제 로봇의 모터 드라이버는 보통 "일정 시간 명령이 없으면 스스로 멈추는" 워치독을 하드웨어 쪽에도 둡니다.

**실험으로 확인:** 🐳 터미널 3(mask_counter)을 Ctrl+C → 🐳 터미널 4 에 `GO -> TIMEOUT` → 1 초 뒤 정지.

## 7. ROS 2 에서 주의할 것: sim time · QoS · /cmd_vel 은 한 명만

### 7-1. sim time
- Isaac Sim 과 함께 돌리는 노드는 **모두** `-p use_sim_time:=true`. 안 붙이면 지연 계산이 엉뚱하고, 타이머·TIMEOUT 이 시뮬레이션과 어긋납니다.
- 반대로 `/clock` 이 없는 곳(가짜 세계 연습)에서 `use_sim_time:=true` 를 붙이면 **시계가 0 에 멈춰서 타이머가 안 돕니다.**
- Isaac Sim 이 느려서 시뮬레이션 1 초가 실제 2 초 걸려도, sim time 을 쓰면 가감속·TIMEOUT 이 시뮬레이션 기준으로 맞습니다.
- 자세히: [6-5 노트 4절](../../05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/06_Mask-Counter-and-sim-time.md)

### 7-2. QoS (통신 품질 설정)
| 설정 | 뜻 | 이 실습 |
|---|---|---|
| Reliable | 놓친 메시지를 다시 보냄 | `/speed_hint`, `/cmd_vel` (기본) |
| Best effort | 놓쳐도 그냥 다음 것 | 카메라·마스크 구독 (`qos_profile_sensor_data`) — 늦은 영상은 필요 없음 |
- 구독이 Best effort 면 발행이 Reliable 이어도 연결됩니다. **반대(발행 Best effort, 구독 Reliable)는 연결이 안 됩니다** → "토픽은 있는데 메시지가 안 와요" 의 흔한 원인.
- 확인: `ros2 topic info /unet/raw_segmentation_mask -v`

### 7-3. `/cmd_vel` 은 한 명만 보내야 한다
`teleop_twist_keyboard`(5일차)와 `speed_controller.py` 가 동시에 `/cmd_vel` 을 보내면 로봇은 둘의 명령을 번갈아 받아 이상하게 움직입니다.
- 확인: `ros2 topic info /cmd_vel` → `Publisher count: 1` 이어야 함
- 실제 로봇에서는 **twist_mux** 같은 노드로 "비상 정지 > 사람 조종 > 자동" 처럼 우선순위를 정해 하나만 통과시킵니다.

## 8. 실제 로봇이라면 무엇이 달라지나

| 이 실습 | 실제 AMR |
|---|---|
| 카메라 분할 비율로 거리 짐작 | **안전 인증 LiDAR**의 보호 영역(protective field)·경고 영역(warning field) 이 1차 안전 장치 → [AMR 센서 노트](../../02_Robotics-Core/Perception/AMR-Sensors.md) |
| 분할 결과만으로 정지 | 카메라 인식은 "사람이니까 더 조심"(속도 제한 강화) 같은 **보조** 판단에 씀 |
| 소프트웨어 워치독 | 하드웨어 비상 정지(E-stop) 회로, 모터 드라이버 워치독 |
| 고정 문턱 | 속도에 따라 보호 영역 크기를 바꿈 (빠를수록 멀리) — 5절 정지 거리와 같은 생각 |
| 안전 규격 없음 | 산업용 무인 운반차는 ISO 3691-4 같은 안전 규격을 따름 |

> 핵심: AI 인식은 틀릴 수 있다. **사람 안전은 AI 하나에 맡기지 않는다.** 이 실습은 "인식 → 판단 → 제어" 연결을 배우는 연습입니다.

---

## 9. Isaac Sim에서 해 보기

### 예제 1 — 카메라 화각을 읽어서 비율 예측하기
**🎮 Isaac Sim · Window > Script Editor** (CAMERA 경로는 Stage 창에서 카메라 프림 우클릭 > Copy Prim Path)
```python
import math
import omni.usd
from pxr import UsdGeom

CAMERA = "/World/nova_carter/.../camera"      # ← 내 장면의 카메라 경로로 바꿀 것
cam = UsdGeom.Camera(omni.usd.get_context().get_stage().GetPrimAtPath(CAMERA))
focal = cam.GetFocalLengthAttr().Get()          # 초점거리 (mm 단위처럼 쓰는 값)
h_ap = cam.GetHorizontalApertureAttr().Get()    # 가로 센서 크기 (같은 단위)
hfov = 2 * math.degrees(math.atan(h_ap / (2 * focal)))
print(f"focal={focal}, h_aperture={h_ap}, HFOV={hfov:.1f} deg")
```
→ 나온 화각을 1절 공식에 넣어 "몇 m 에서 5 % 가 될지" 미리 계산 → 실제로 재서 비교해 보세요.
(UNet 은 1920×1200 영상을 960×544 로 바꾸면서 가로세로 비율을 맞추느라 잘라내거나 여백을 넣으므로, 실제 비율은 예측과 조금 다르게 나옵니다.)

### 예제 2 — 거리별 비율 표 만들기
1. 🎮 [code/place_worker.py](code/place_worker.py) 의 `XYZ` 를 `(4.0, 0, 0)`, `(3.0, 0, 0)` … 로 바꿔 가며 Run
2. 🐳 터미널 5 에서 `ros2 topic echo /person_ratio` 값 적기
3. 1절 표(가정값)와 비교 → 어느 쪽이 큰지, 왜 다른지 생각해 보기

### 예제 3 — 기록해서 그래프 그리기 (rosbag)
🐳 터미널 5 — 주행 시작 전에 녹화 시작, 끝나면 Ctrl+C:
```bash
cd /workspaces/isaac_ros-dev && ros2 bag record -o speed_run /person_ratio /speed_hint /cmd_vel /clock
```
다시 보기:
```bash
ros2 bag info /workspaces/isaac_ros-dev/speed_run
```
→ 몇 초에 SLOW/STOP 이 됐는지, 그때 속도가 어떻게 바뀌었는지 [README](README.md) 그림 3 처럼 그려 볼 수 있습니다.

### 예제 4 — 속도를 올리면 정지 거리가 어떻게 되나
🐳 터미널 4 를 바꿔 가며 실행 → 🎮 로봇이 멈춘 위치와 Worker 사이 거리를 Stage 창의 Translate 값으로 읽어 기록:
```bash
python3 /workspaces/isaac_ros-dev/speed_controller.py --ros-args -p use_sim_time:=true -p go_speed:=1.0 -p slow_speed:=0.4
```
| go / slow (m/s) | 멈춘 거리 (m) | 5절 계산과 비교 |
|---|---|---|
| 0.5 / 0.2 | | |
| 1.0 / 0.4 | | |
| 1.0 / 1.0 (SLOW 없이) | | |

### 예제 5 — 워치독 시험
주행 중 🐳 터미널 2 (UNet) 를 Ctrl+C → 마스크가 끊김 → 🐳 터미널 4 에 `TIMEOUT` → 🎮 로봇 정지. 몇 초 만에 멈췄는지 확인 (`hint_timeout` 1 초 + 감속 시간).

### 예제 6 — ROI 효과
🎮 Worker 를 로봇 정면에서 옆으로 1.5 m 떨어진 곳(길 옆)에 둠 →
🐳 터미널 3 을 ROI 없이 / `-p roi_x_min:=0.3 -p roi_x_max:=0.7` 로 각각 실행 → 멈추는지 비교.
