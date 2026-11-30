---
title: SIL·HIL을 위한 기초 용어 (초보자용)
aliases: [SIL 용어, HIL 용어, ROS 2 용어]
category: 04_Simulation-and-Data/SIL-HIL
level: 입문
status: growing
updated: 2026-11-30
---

# SIL·HIL을 읽기 전에: 기초 용어

> 이 폴더의 노트를 읽다가 모르는 말이 나오면 여기로 돌아오세요. 쉬운 말 → 정확한 뜻 → 예 순서로 적었습니다.

## 1. "~in-the-Loop" 자체
| 용어 | 쉬운 말 | 정확한 뜻 | 예 |
|---|---|---|---|
| **Loop (루프)** | 빙글빙글 도는 고리 | "보고 → 판단하고 → 움직이고 → 다시 본다"의 **반복 고리** | 카메라로 보고 → 경로 판단 → 바퀴 명령 → 다시 카메라 |
| **~in-the-Loop** | 고리 안에 ○○를 넣고 시험 | 반복 고리의 일부를 **진짜**로, 나머지를 **가짜(시뮬레이션)**로 만들어 시험하는 방법 | SIL = 진짜 소프트웨어 + 가짜 로봇·세상 |
| **Plant (플랜트)** | 제어 대상 | 명령을 받아 움직이는 쪽 (로봇 몸 + 주변 환경) | 바퀴 달린 차체, 로봇 팔 |
| **Controller (제어기)** | 두뇌 | 센서 값을 보고 명령을 만드는 쪽 (= 우리가 만드는 소프트웨어) | 주행 프로그램, AI 모델 |
| **Simulator (시뮬레이터)** | 가상 세계 | 물리 법칙과 센서를 컴퓨터로 흉내 내는 프로그램 | Isaac Sim, Gazebo, MuJoCo |
| **Virtual robot (가상 로봇)** | 컴퓨터 속 로봇 | 실제 로봇과 같은 모양·관절·센서를 가진 3D 모델 | Isaac Sim의 Nova Carter |
| **Target hardware (타깃 하드웨어)** | 실제로 넣을 컴퓨터 | 완성된 로봇 안에 들어갈 컴퓨터 | Jetson AGX Orin |
| **Host PC (호스트 PC)** | 개발용 컴퓨터 | 코드를 짜고 시뮬레이터를 돌리는 데스크톱 | RTX GPU가 달린 Ubuntu PC |

## 2. ROS 2 기본 용어
| 용어 | 쉬운 말 | 정확한 뜻 | 예 |
|---|---|---|---|
| **ROS 2** | 로봇 프로그램끼리 대화하게 해 주는 도구 | 로봇 소프트웨어용 통신 미들웨어 + 도구 모음 | — |
| **Node (노드)** | 일 하나를 맡은 프로그램 | ROS 2에서 실행되는 하나의 프로세스(또는 그 안의 단위) | `teleop_twist_keyboard`: 키보드 → 속도 명령 |
| **Topic (토픽)** | 이름 붙은 우체통 | 노드끼리 메시지를 주고받는 이름 있는 통로 | `/cmd_vel`, `/odom`, `/camera/image_raw` |
| **Message (메시지)** | 편지 양식 | 토픽으로 오가는 데이터의 형식(필드 이름과 타입) | `geometry_msgs/Twist` |
| **Publish / Subscribe (발행 / 구독)** | 보내기 / 받기 | 토픽에 메시지를 보내는 쪽 / 받는 쪽 | teleop이 발행, 로봇이 구독 |
| **Callback (콜백)** | "오면 불러 줘" 함수 | 메시지가 도착하거나 타이머가 울릴 때 자동으로 실행되는 함수 | `on_cmd_vel(msg)` |
| **Twist** | 속도 명령 | 선속도 (linear x, y, z) + 각속도 (angular x, y, z) | `linear.x = 0.2` → 앞으로 0.2 m/s |
| **Odometry (오도메트리, /odom)** | "지금 어디쯤?" | 바퀴 회전 등으로 추정한 로봇 위치·속도 | `/odom`의 `pose.pose.position.x` |
| **/cmd_vel** | 운전대 | 바퀴 로봇에게 속도 명령을 보내는 관례적인 토픽 이름 | — |
| **Remapping (리매핑)** | 이름표 바꿔 달기 | 코드를 고치지 않고 토픽 이름을 실행할 때 바꾸는 것 | `-r /odom:=/chassis/odom` |
| **Parameter (파라미터)** | 설정값 | 실행할 때 바꿀 수 있는 노드의 설정 | `-p side_m:=2.0` |
| **sim time / `use_sim_time`** | 시뮬레이션 시계 | 실제 시계 대신 시뮬레이터가 `/clock` 토픽으로 알려 주는 시간을 쓰는 설정 | 느린 PC에서 sim 1초 = 실제 2초 |
| **DDS** | ROS 2의 우체국 | ROS 2가 내부에서 쓰는 통신 표준. 같은 네트워크의 노드를 **자동으로 찾아** 연결한다 | Fast DDS, Cyclone DDS |
| **ROS_DOMAIN_ID** | 채널 번호 | 같은 번호끼리만 서로 보인다 (0~101 권장). 옆 팀 로봇과 섞이지 않게 함 | `export ROS_DOMAIN_ID=7` |
| **`source`** | 환경 불러오기 | ROS 2 명령어와 라이브러리를 현재 터미널에서 쓸 수 있게 하는 명령 | `source /opt/ros/jazzy/setup.bash` |

## 3. 성능·하드웨어 용어 (HIL에서 중요)
| 용어 | 쉬운 말 | 정확한 뜻 | 예 |
|---|---|---|---|
| **Latency (지연)** | 늦게 도착하는 시간 | 데이터가 출발해서 도착(또는 처리 완료)까지 걸리는 시간 | 카메라 영상이 Jetson에 도착하기까지 15 ms |
| **RTT (왕복 시간)** | 갔다 오는 시간 | 보내고 → 답이 돌아오기까지 시간 | ping 10 ms |
| **Throughput (처리량)** | 얼마나 많이 | 단위 시간당 처리하는 데이터 양 | 1초에 영상 30장 |
| **FPS (Frames Per Second)** | 1초에 몇 장 | 카메라·모델이 1초에 처리하는 이미지 수 | 카메라 30 FPS인데 모델이 20 FPS면 밀린다 |
| **Hz (헤르츠)** | 1초에 몇 번 | 주기적으로 일어나는 횟수 | LiDAR 10 Hz, 제어 50 Hz |
| **Bandwidth (대역폭)** | 길의 폭 | 네트워크가 1초에 보낼 수 있는 최대 데이터 양 | 1 Gbps 유선 LAN |
| **Edge computing (에지 컴퓨팅)** | 현장에서 바로 계산 | 클라우드로 보내지 않고 로봇 안의 컴퓨터에서 처리 | Jetson에서 영상 분할 |
| **Jetson** | 로봇용 작은 GPU 컴퓨터 | NVIDIA의 임베디드 AI 컴퓨터 모듈 (Orin Nano, Orin NX, AGX Orin, AGX Thor) | Nova Carter = AGX Orin |
| **TOPS** | AI 계산 속도 | Tera(1조) Operations Per Second. 1초에 몇 조 번 연산하나 | Orin Nano 8GB = 67 TOPS |
| **Tensor Core (텐서 코어)** | 행렬 계산 전용 일꾼 | 딥러닝의 행렬 곱을 빠르게 하는 GPU 안의 전용 회로 | — |
| **Memory (메모리, RAM)** | 작업 책상 크기 | 프로그램과 모델이 올라가는 공간. 모자라면 실행이 안 되거나 느려짐 | 모델 6 GB > 4 GB Jetson → 실패 |
| **Power mode (전력 모드)** | 절전/성능 모드 | Jetson은 전력 한도를 바꿀 수 있고, 낮추면 느려진다 | `sudo nvpmodel -m 0` |
| **Thermal throttling (스로틀링)** | 뜨거워서 느려짐 | 칩이 뜨거워지면 스스로 속도를 낮추는 것 | 여름 야외 로봇 |
| **ECU** | 자동차의 작은 컴퓨터 | Electronic Control Unit. 엔진·브레이크 등을 제어 | 자동차 HIL 시험의 대상 |

## 4. 시험·개발 용어
| 용어 | 쉬운 말 | 정확한 뜻 |
|---|---|---|
| **Unit test (단위 시험)** | 부품 하나 시험 | 함수·클래스 하나가 맞게 동작하는지 확인 |
| **Integration test (통합 시험)** | 합쳐서 시험 | 여러 부품(노드)을 연결해 함께 동작하는지 확인 |
| **Regression test (회귀 시험)** | 고친 뒤 다시 시험 | 코드를 고쳤을 때 예전에 되던 것이 망가지지 않았는지 확인 |
| **Corner case / Edge case (극단 상황)** | 드문 상황 | 자주 일어나지 않지만 일어나면 위험한 상황 (어둠, 미끄러운 바닥, 갑자기 나타난 사람) |
| **Interpolation / Extrapolation (보간 / 외삽)** | 본 것 사이 / 본 것 밖 | AI는 학습한 범위 **안**(보간)은 잘하고, **밖**(외삽)은 약하다 |
| **Prototype (시제품)** | 시험용 첫 기계 | 대량 생산 전에 만드는 실험용 로봇 |
| **Sim-to-Real gap (현실 격차)** | 시뮬레이션과 현실의 차이 | 시뮬레이션에서 되던 것이 실제에서 안 되는 원인들 → [[Sim-to-Real]] |

## 다음 읽을 것
→ [[01_X-in-the-Loop]]: MIL·SIL·PIL·HIL 큰 그림
