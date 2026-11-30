# SIL · HIL — 시뮬레이션으로 단계적으로 시험하기

> **SIL (Software-in-the-Loop)**: 진짜 **소프트웨어** + 가짜(시뮬레이션) 로봇·세상, 개발 PC에서
> **HIL (Hardware-in-the-Loop)**: 진짜 소프트웨어를 진짜 **로봇 컴퓨터(Jetson)**에서 + 가짜 로봇·세상

```
          소프트웨어           돌아가는 컴퓨터          로봇·세상
 SIL   진짜 (ROS 2 노드)   개발 PC                시뮬레이션 (Isaac Sim)
 HIL   진짜 (ROS 2 노드)   실제 로봇 컴퓨터(Jetson) 시뮬레이션 (Isaac Sim)
 실제  진짜                실제 로봇 컴퓨터         진짜
```

![architecture](images/sil_00_architecture.png)

## 읽는 순서 (완전 초보자 기준)
| # | 노트 | 내용 |
|---|---|---|
| 0 | [00_Terms-for-Beginners.md](00_Terms-for-Beginners.md) | **용어 사전**: 루프, 노드, 토픽, Twist, sim time, 지연, TOPS… |
| 1 | [01_X-in-the-Loop.md](01_X-in-the-Loop.md) | 큰 그림: MIL·SIL·PIL·HIL, 비행 시뮬레이터 비유, V-모델 |
| 2 | [02_SIL.md](02_SIL.md) | SIL 자세히 + **같은 소프트웨어를 여러 가상 조건에서 시험하는 예제** + ROS 2 실습 |
| 3 | [03_HIL.md](03_HIL.md) | HIL 자세히 + HIL에서만 보이는 문제 + **Jetson** + PC 두 대 연결 + 지연 측정 |
| 4 | [04_Code-Explained.md](04_Code-Explained.md) | 실습 코드 **한 줄씩 설명** (ROS 2 파이썬 노드 뼈대부터) |
| 5 | [05_Step-by-Step.md](05_Step-by-Step.md) | **처음부터 끝까지 따라 하기**: 단계별 명령 → 성공 화면 → 의미 (SIL → Isaac Sim → HIL) |
| 6 | [06_FAQ.md](06_FAQ.md) | **자주 묻는 질문 10개 + 막힐 때 확인 순서 + 확인 퀴즈 10문제(정답 포함)** |
| ⭐ | [90_Isaac-SIL-HIL.md](90_Isaac-SIL-HIL.md) | Isaac Sim에서: 키보드로 Nova Carter 운전, OmniGraph, 내 노드 연결, HIL 두 PC |
| + | [../../05_Tools-and-Platforms/ROS2/01_ROS2-Basics.md](../../05_Tools-and-Platforms/ROS2/01_ROS2-Basics.md) | ROS 2 기초와 Jazzy 설치 |

## 실습 코드 ([code/](code/))
| 파일 | 역할 | 실행 (Ubuntu 24.04) |
|---|---|---|
| `sil_logic.py` | 판단·계산 로직 (ROS 없음) | 다른 파일이 불러 씀 |
| `sil_offline_demo.py` | ROS 없이 SIL 체험 + 그림 생성 | `.venv/bin/python 04_Simulation-and-Data/SIL-HIL/code/sil_offline_demo.py` |
| `fake_robot_sim.py` | 가짜 로봇 (ROS 2 노드) | `python3 fake_robot_sim.py` |
| `square_driver.py` | 시험받는 소프트웨어 (ROS 2 노드) | `python3 square_driver.py` |
| `make_diagrams.py` | 위 구조 그림 생성 | `.venv/bin/python 04_Simulation-and-Data/SIL-HIL/code/make_diagrams.py` |
| `latency_probe.py` | 두 PC 왕복 지연 측정 (HIL) | `python3 latency_probe.py pong` / `ping` |
> ROS 2 노드는 `source /opt/ros/jazzy/setup.bash` 후 **시스템 `python3`**로, 그림 스크립트는 `.venv`의 파이썬으로 실행한다.

## 이 폴더의 핵심 그림
![SIL square](images/sil_01_square_conditions.png)
→ 같은 "정사각형 주행" 소프트웨어 두 버전을 가상 조건 4개에서 시험했다. 시간만 재는 버전(위)은 **바퀴가 미끄러지면 76 cm 빗나간다**는 것을 실제 로봇 없이 찾아냈다.
