---
title: SIL (Software-in-the-Loop)
aliases: [SIL, 소프트웨어 인 더 루프]
category: 04_Simulation-and-Data/SIL-HIL
level: 입문
status: growing
source:
  - 개인 학습자료 5-1 ROS 2 핵심과 SIL (PinkLAB, NVIDIA DLI S-OV-31 L1~L4 기반)
  - NVIDIA DLI "Developing Robots with SIL in Isaac Sim"
updated: 2026-11-30
---

# SIL (Software-in-the-Loop)

## 1. 한 문장 정의
> **실제 로봇 없이, 가상 환경 속 가상 로봇에 "진짜 로봇 소프트웨어"를 연결해서 시험하는 방법.**
> 우리가 만든 ROS 2 노드는 **그대로** 두고, **센서 데이터와 로봇 몸만 시뮬레이터가 대신**한다.

```
           ┌─────────────── 개발 PC 한 대 ───────────────┐
           │                                               │
           │  [진짜 소프트웨어]          [가짜 = 시뮬레이터]     │
           │   ROS 2 노드      /cmd_vel   Isaac Sim          │
           │   (주행·인식·AI) ──────────▶ 가상 Nova Carter   │
           │                 ◀────────── 가상 카메라·LiDAR   │
           │                 /odom, /scan, /image            │
           └───────────────────────────────────────────────┘
```

![architecture](images/sil_00_architecture.png)

## 2. 핵심 아이디어: "상대가 누구인지 모르게 만든다"
학습자료의 핵심 문장이다.
> `teleop_twist_keyboard`(키보드로 속도 명령을 내는 ROS 2 노드) → `/cmd_vel` → Isaac Sim의 Nova Carter.
> 나중에 **실제 Nova Carter로 바꿔도 teleop 노드는 한 줄도 고치지 않는다.** 이것이 SIL의 핵심이다.

왜 가능할까? ROS 2에서는 노드들이 **토픽 이름과 메시지 형식**으로만 대화하기 때문이다.
| 내 노드가 아는 것 | 내 노드가 모르는 것 |
|---|---|
| "`/cmd_vel`에 `Twist`를 보내면 누군가 움직인다" | 그 누군가가 시뮬레이터인지 진짜 로봇인지 |
| "`/odom`에서 `Odometry`가 온다" | 그 값이 물리 엔진에서 왔는지 진짜 바퀴 엔코더에서 왔는지 |

→ 토픽 이름과 메시지 형식이라는 **약속(인터페이스)**만 같으면 갈아 끼울 수 있다. 전기 콘센트에 어떤 가전을 꽂아도 되는 것과 같다.

## 3. 왜 시뮬레이션으로 시험하나
### (1) 지능형 로봇은 시험할 경우의 수가 너무 많다
| | 전통적인 로봇 | 지능형 로봇 |
|---|---|---|
| 일하는 곳 | 정해진 환경 (조립 라인) | 바뀌는 환경 (창고, 거리, 집) |
| 하는 일 | 정해진 동작 반복 | 상황을 보고 판단·적응 |
| 사람·물체 | 거의 안 만남 | 여러 물체·사람과 함께 일함 |
→ 배경, 조명, 물체 위치, 사람 움직임이 매번 다르다. 이 모든 경우를 실제 로봇으로 시험하려면 시간과 돈이 너무 들고 위험하다.

### (2) AI는 "본 적 없는 상황"에 약하다
- **보간(Interpolation)**: 학습한 상황 **사이**의 상황 → 잘한다
- **외삽(Extrapolation)**: 학습한 범위 **밖**의 상황 → 약하다
- 시뮬레이션에서는 실제로 만들기 어려운 극단 상황을 **얼마든지** 만들 수 있다: 아주 어두운 조명, 미끄러운 바닥, 갑자기 튀어나오는 사람, 센서 고장

### (3) SIL의 이점 정리
| 이점 | 설명 | 예 |
|---|---|---|
| 💰 비용·시간 | 시제품을 만들지 않아도 된다 | 로봇이 완성되기 전부터 소프트웨어 개발 시작 |
| 🛡️ 안전 | 사고가 나도 가상 로봇만 부서진다 | 사람과 부딪히는 상황을 일부러 시험 |
| 🔁 반복 | 같은 상황을 몇 번이고 다시 돌릴 수 있다 | 버그를 고친 뒤 똑같은 장면으로 재시험(회귀 시험) |
| 📈 규모 | 여러 시험을 동시에, 밤새 자동으로 | 조명 100가지 × 바닥 10가지 조합 |

## 4. 예제로 이해하기: 같은 소프트웨어, 다른 가상 조건
이 폴더의 [code/sil_offline_demo.py](code/sil_offline_demo.py)는 ROS 2 없이도 SIL의 생각을 체험하게 해 준다.
로봇이 **1 m 정사각형을 그리는 소프트웨어**를 두 가지 버전으로 만들고, 네 가지 가상 조건에서 돌렸다.
- **timed**(위): 시간만 잰다. "0.3 m/s로 3.33초 가면 1 m겠지", "0.6 rad/s로 2.6초 돌면 90°겠지" — 위치를 보지 않는다(개루프)
- **feedback**(아래): `/odom` 위치를 보면서 실제로 간 거리·돈 각도를 잰다(폐루프) → [[01_Control-Basics]]

![SIL square](images/sil_01_square_conditions.png)

| 가상 조건 | timed | feedback | 배운 점 |
|---|---|---|---|
| 이상적 | 3.1 cm | 5.5 cm | 이상적이면 둘 다 괜찮다 |
| 센서 잡음 ±2 cm | 3.1 cm | 6.3 cm | timed는 센서를 안 봐서 영향이 없다 |
| 명령 지연 300 ms | 3.1 cm | 1.5 cm (변이 길어짐) | 지연이 있으면 feedback은 한 박자 늦게 멈춰 변이 길어진다 |
| **바퀴 미끄러짐 15%** | **76.1 cm** ❌ | 5.7 cm ✅ | **timed는 실제 바닥에서 실패한다** |

→ **실제 로봇을 만들기 전에** "시간만 재는 방식은 미끄러운 바닥에서 망가진다"는 것을 찾았다. 그래서 feedback 버전으로 고친다. 이것이 SIL로 하는 **반복 개선**이다.

지연을 점점 늘려 보면 feedback 버전에도 한계가 있다.

![delay sweep](images/sil_02_delay_sweep.png)

- 바퀴가 5% 미끄러지는 조건이다. timed는 지연과 상관없이 26 cm 틀린다(미끄러짐 때문).
- feedback은 500 ms 지연까지 버티다가 **800 ms에서 34 cm로 망가진다.**
- → 실제 로봇 컴퓨터와 네트워크의 지연이 얼마인지 **HIL에서 재 봐야 한다** → [[03_HIL]]

```bash
# 직접 돌려 보기 (Ubuntu, 저장소 최상위)
./tools/setup_linux.sh          # 처음 한 번
.venv/bin/python 04_Simulation-and-Data/SIL-HIL/code/sil_offline_demo.py
```

## 5. ROS 2로 진짜 SIL 해 보기 (Isaac Sim 없이 먼저)
노드 두 개를 띄운다. 하나는 **시험받는 소프트웨어**, 하나는 **가짜 로봇(시뮬레이터 대신)**이다.
```
 [square_driver.py] ── /cmd_vel (Twist) ──▶ [fake_robot_sim.py]
   시험받는 소프트웨어 ◀── /odom (Odometry) ──   가짜 로봇 + 세상
```
| 파일 | 역할 | 설명 |
|---|---|---|
| [code/sil_logic.py](code/sil_logic.py) | 판단·계산 로직 (ROS 없음) | 정사각형 판단, 오도메트리 계산 |
| [code/square_driver.py](code/square_driver.py) | **시험받는 소프트웨어** (ROS 2 노드) | `/odom`을 보고 `/cmd_vel`을 낸다 |
| [code/fake_robot_sim.py](code/fake_robot_sim.py) | **가짜 시뮬레이터** (ROS 2 노드) | `/cmd_vel`을 받아 움직이고 `/odom`을 낸다. 잡음·지연을 넣을 수 있다 |

코드 한 줄씩 설명: **[[04_Code-Explained]]**

### 실행 순서 (Ubuntu 24.04 + ROS 2 Jazzy, 터미널 3개)
ROS 2 설치가 처음이면 → [[01_ROS2-Basics]]의 설치 절
```bash
# 터미널 1: 가짜 로봇
source /opt/ros/jazzy/setup.bash
cd ~/physical-ai-notes/04_Simulation-and-Data/SIL-HIL/code
python3 fake_robot_sim.py
```
```bash
# 터미널 2: 시험받는 소프트웨어
source /opt/ros/jazzy/setup.bash
cd ~/physical-ai-notes/04_Simulation-and-Data/SIL-HIL/code
python3 square_driver.py
```
```bash
# 터미널 3: 들여다보기 (통신이 잘 되나?)
source /opt/ros/jazzy/setup.bash
ros2 node list                      # /fake_robot_sim, /square_driver 가 보이면 OK
ros2 topic list                     # /cmd_vel, /odom
ros2 topic echo /cmd_vel            # 보내는 명령이 실시간으로 보임 (Ctrl+C로 멈춤)
ros2 topic hz /odom                 # /odom 이 1초에 몇 번 오나 (약 50 Hz)
rqt_graph                           # 노드와 토픽 연결을 그림으로 (ros-jazzy-desktop에 포함)
```
**해 볼 것** (가상 조건을 바꿔서 시험 = SIL):
```bash
python3 fake_robot_sim.py --ros-args -p odom_noise:=0.02         # 센서 잡음
python3 fake_robot_sim.py --ros-args -p cmd_delay_steps:=15      # 50 Hz × 15 = 300 ms 지연
python3 square_driver.py --ros-args -p mode:=timed               # 약점 있는 버전과 비교
python3 square_driver.py --ros-args -p side_m:=2.0 -p lin_speed:=0.5   # 큰 정사각형, 빠르게
```

### 그다음: 가짜 로봇을 Isaac Sim으로 바꾸기
`fake_robot_sim.py`를 끄고 Isaac Sim의 Nova Carter를 켠다. `square_driver.py`는 **고치지 않는다.** 실행 옵션만 바꾼다.
```bash
python3 square_driver.py --ros-args -r /odom:=/chassis/odom -p use_sim_time:=true
#  -r /odom:=/chassis/odom  : Isaac Sim 장면의 위치 토픽 이름이 다르면 이름표만 바꿔 연결 (리매핑)
#                             실제 이름은 ros2 topic list 로 확인
#  use_sim_time:=true       : 시뮬레이터 시계(/clock)를 따름
```
→ 자세한 Isaac Sim 설정: **[[90_Isaac-SIL-HIL]]**

### ✅ 실제 ROS 2 Jazzy로 확인한 결과 (2026-12-01, Docker 컨테이너)
| 조건 | 결과 |
|---|---|
| 기본 (`fake_robot_sim.py` + `square_driver.py`) | 약 28초 만에 완료, 끝 위치 (−0.05, 0.04) → 오프라인 시뮬레이션과 같음 |
| 명령 지연 800 ms (`-p cmd_delay_steps:=40`) | 끝 위치 (0.47, −0.18) → **약 50 cm 빗나감** (4절 그래프의 결론과 같음) |
→ 실행 방법(Docker로 노드 두 개 띄우기): [Docker/90_Docker-for-Robotics.md](../../05_Tools-and-Platforms/Docker/90_Docker-for-Robotics.md) 3절

## 6. Isaac Sim으로 SIL 하는 세 가지 방법
| 방법 | 설명 | 언제 | 이 과정에서 |
|---|---|---|---|
| **OmniGraph (Action Graph)** | 노드 블록을 **끌어다 잇는** 시각적 프로그래밍. 코드 없이 ROS 2와 연결 | 센서·로봇을 ROS 2 토픽으로 내보내고 받을 때 | 2일차 2-5, 5일차 5-3 |
| **Python API** | Script Editor나 독립 실행 스크립트로 장면·로봇을 제어 | 장면 자동 생성, 반복 시험, 데이터 수집 | 5-4, 9일차~ Isaac Lab |
| **ROS 패키지 직접 실행** | Nav2, MoveIt, Isaac ROS 같은 기존 ROS 2 패키지를 Isaac Sim과 함께 실행 | 실제 로봇에 쓸 소프트웨어 스택을 그대로 시험 | 1일차 Nav2 데모, 6일차 Isaac ROS |

## 7. SIL의 한계 (그래서 HIL이 필요하다)
- 개발 PC는 보통 로봇 컴퓨터보다 **훨씬 빠르다** → "PC에서는 30 FPS인데 Jetson에서는 12 FPS" 같은 문제가 안 보인다.
- 같은 PC 안에서 통신하므로 **네트워크 지연이 거의 없다.**
- 시뮬레이터의 물리·센서는 현실과 다르다 → [[Sim-to-Real]], [[Domain-Randomization]]
→ 다음 단계: **[[03_HIL]]**

## 참고 자료
- NVIDIA DLI — Developing Robots with SIL in Isaac Sim: https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-sim/latest/developing-robots-with-sil-in-isaac-sim/index.html
