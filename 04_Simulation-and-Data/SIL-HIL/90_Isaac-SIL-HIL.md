---
title: Isaac Sim에서 SIL·HIL 해 보기 (Ubuntu 24.04 + ROS 2 Jazzy)
aliases: [Isaac Sim ROS 2 bridge, OmniGraph ROS2, Nova Carter teleop]
category: 04_Simulation-and-Data/SIL-HIL
level: 입문~중급
status: growing
source:
  - 개인 학습자료 5-1, 5-2
  - Isaac Sim 문서 "ROS 2 Installation" (6.x), NVIDIA DLI S-OV-31/32
updated: 2026-11-30
---

# Isaac Sim에서 SIL·HIL 해 보기

> 📒 실제로 해 본 단계별 실습 기록(스크린샷 수준의 상세 순서, Isaac Sim 5.1): [08_Projects-and-Labs/2026-11-30_Nova-Carter-OmniGraph-ROS2.md](../../08_Projects-and-Labs/2026-11-30_Nova-Carter-OmniGraph-ROS2.md)

> ⚠️ Isaac Sim 메뉴 이름과 예제 장면 위치는 버전(5.x / 6.x)마다 조금씩 다르다. 아래 순서를 따르되, 화면이 다르면 해당 버전의 Isaac Sim 문서 "ROS 2 Tutorials"를 확인한다.

## 0. 준비물 체크
| 항목 | 확인 |
|---|---|
| Ubuntu 24.04 | `lsb_release -a` |
| ROS 2 **Jazzy** (Ubuntu 24.04용. Humble은 24.04에서 지원 안 됨) | `ros2 --help` → 설치: [[01_ROS2-Basics]] |
| Isaac Sim (6.x 권장) | Isaac Lab 3.0과 함께라면 `uv run --extra isaacsim isaaclab --editor` → [[Isaac-Sensor-Setup]] |
| teleop 패키지 | `sudo apt install ros-jazzy-teleop-twist-keyboard` |

**Isaac Sim과 ROS 2의 관계**
- Isaac Sim 안에는 **ROS 2 브리지(ROS 2 Bridge 확장)**가 있다. 시뮬레이터 속 센서·로봇을 ROS 2 토픽으로 연결해 주는 "통역사"다.
- Ubuntu 24.04 + Jazzy 조합에서는, Isaac Sim을 실행한 터미널에 다른 ROS가 `source`되어 있지 않으면 Isaac Sim이 **자기 안에 들어 있는 ROS 2 Jazzy 라이브러리**를 쓴다.
- 우리가 쓰는 다른 터미널(teleop, 내 노드)에서는 `source /opt/ros/jazzy/setup.bash`를 한다.
- 두 쪽의 **`ROS_DOMAIN_ID`**가 같아야 서로 보인다.

## 1. SIL 실습 ①: 키보드로 Nova Carter 운전 (5-3 내용)
```
 [teleop_twist_keyboard] ── /cmd_vel (Twist) ──▶ [Isaac Sim: OmniGraph ──▶ Nova Carter 바퀴]
   실제 로봇에서도 그대로 쓰는 노드
```
1. Isaac Sim을 실행한다.
2. ROS 2가 연결된 Nova Carter 예제 장면을 연다. 예: **Window → Examples → Robotics Examples → ROS2 → Navigation → Nova Carter**. 위치는 버전마다 다르다.
3. ▶ **Play**를 누른다 (재생해야 토픽이 나온다).
4. 새 터미널에서 토픽 확인:
   ```bash
   source /opt/ros/jazzy/setup.bash
   ros2 topic list              # /cmd_vel, /clock, /tf, 카메라·LiDAR 토픽 등이 보이면 연결 성공
   ros2 topic info /cmd_vel     # Subscription count: 1 이상 → Isaac Sim이 받고 있음
   ```
5. 키보드 운전:
   ```bash
   ros2 run teleop_twist_keyboard teleop_twist_keyboard
   ```
   | 키 | 동작 |
   |---|---|
   | `i` | 앞으로 |
   | `,` | 뒤로 |
   | `j` / `l` | 제자리 왼쪽 / 오른쪽 회전 |
   | `u` `o` `m` `.` | 대각선 (전진+회전) |
   | `k` | 정지 |
   | `q` / `z` | 전체 속도 올리기 / 내리기 |
   > 키보드 입력은 **teleop을 실행한 터미널 창이 선택된 상태**에서만 먹힌다.
6. 다른 터미널에서 보내는 명령을 들여다보기:
   ```bash
   ros2 topic echo /cmd_vel     # linear.x, angular.z 값이 키에 따라 바뀜
   ```
→ 나중에 **실제 Nova Carter**에 같은 `ros2 run teleop_twist_keyboard teleop_twist_keyboard`를 쓰면 그대로 움직인다. 코드를 한 줄도 고치지 않는다 = SIL

## 2. Isaac Sim 안에서는 무슨 일이? — OmniGraph (Action Graph)
Isaac Sim은 ROS 2 메시지를 **OmniGraph**(블록을 선으로 잇는 시각적 프로그램)로 처리한다. 차동 구동 로봇의 전형적인 그래프는 다음과 같다.
```
 [On Playback Tick] ──▶ (매 프레임 실행 신호)
         │
 [ROS2 Context] ──▶ [ROS2 Subscribe Twist  topic=/cmd_vel] ──▶ linear.x, angular.z
                                                                    │
                                    [Differential Controller]  ◀────┘
                                     (바퀴 반지름, 바퀴 간격 → 좌우 바퀴 각속도 계산)
                                                │
                                    [Articulation Controller] ──▶ 로봇의 바퀴 관절에 속도 명령
```
| 블록 | 하는 일 | 연결된 이론 |
|---|---|---|
| On Playback Tick | ▶ Play 중 매 프레임 그래프를 실행 | 제어 루프의 "타이머" |
| ROS2 Context | ROS 2 통신 준비 (도메인 ID 등) | `rclpy.init()` |
| ROS2 Subscribe Twist | `/cmd_vel`을 받는다 | `create_subscription` |
| Differential Controller | (v, ω) → (ω_L, ω_R) | [[05_Mobile-Robot-Kinematics]] 2절의 역계산 식 |
| Articulation Controller | 바퀴 관절에 속도 목표를 준다 | 관절 속도 제어 → [[90_Isaac-Control]] |
| ROS2 Publish Odometry (+ Isaac Compute Odometry) | 로봇 위치를 `/odom` 계열 토픽으로 보낸다 | `fake_robot_sim.py`의 `/odom` 발행 |
| ROS2 Publish Clock | 시뮬레이션 시각을 `/clock`으로 보낸다 | `use_sim_time` |
| ROS2 Camera Helper / RTX Lidar Helper | 카메라·LiDAR 데이터를 토픽으로 보낸다 | [[Vision-Sensors]] |

> 그래프 보기: Stage에서 `ActionGraph` prim을 선택하고 우클릭 → **Open Graph**. 블록을 눌러 Property 패널에서 토픽 이름, 바퀴 반지름 등을 확인할 수 있다.

## 3. SIL 실습 ②: 내가 만든 노드로 Nova Carter 운전
[[02_SIL]]의 `square_driver.py`를 가짜 로봇 대신 Isaac Sim에 연결한다. **코드는 그대로** 쓴다.
```bash
# 1) Isaac Sim에서 Nova Carter 장면 ▶ Play
# 2) 위치(odometry) 토픽 이름 찾기
source /opt/ros/jazzy/setup.bash
ros2 topic list | grep -i odom            # 예: /chassis/odom  (장면마다 다름)
ros2 topic info /chassis/odom             # Type: nav_msgs/msg/Odometry 인지 확인
# 3) 리매핑 + 시뮬레이션 시계로 실행
cd ~/physical-ai-notes/04_Simulation-and-Data/SIL-HIL/code
python3 square_driver.py --ros-args -r /odom:=/chassis/odom -p use_sim_time:=true
```
- 같은 정사각형 그리기가 이번에는 **물리 엔진 속 진짜 같은 로봇**에서 실행된다. 바퀴 미끄러짐, 관성, 가속 한계가 반영된다.
- 결과를 [[02_SIL]] 4절의 가짜 로봇 결과와 비교해 본다 (오차가 더 큰가? 어디서?).
- 해 볼 것: Isaac Sim에서 바닥 재질의 마찰을 낮추거나(미끄러운 바닥) 경사로를 놓고 다시 시험 → **극단 상황 시험**

## 4. HIL 실습: PC 두 대 (7일차 방식)
> 📒 7일차 수업 전체 정리(Isaac ROS UNet + 진단 노드 + CPU 제한 실험): [08_Projects-and-Labs/2026-12-02_Day07-HIL-and-SDG.md](../../08_Projects-and-Labs/2026-12-02_Day07-HIL-and-SDG.md)

```
 PC A (Isaac Sim) ── 유선 LAN, ROS 2 토픽 ──▶ PC B (로봇 컴퓨터 역할 / 실제로는 Jetson)
   카메라 영상 발행                               Isaac ROS 영상 분할 실행
   ◀────────────── 분할 결과 / 속도 명령 ─────────
```
1. 두 PC 연결과 `ROS_DOMAIN_ID` 맞추기 → [[03_HIL]] 7절 순서 그대로
2. PC A: Isaac Sim 장면 ▶ Play → 카메라 토픽 확인 `ros2 topic list`
3. PC B: `ros2 topic hz <카메라 토픽>` → PC A의 영상이 몇 FPS로 도착하는지
4. PC B: 처리 노드 실행 (6일차 Isaac ROS 영상 분할, 또는 연습용으로 `square_driver.py`)
5. 측정·기록 ([[03_HIL]] 5절 체크리스트):
   ```bash
   # PC B
   python3 latency_probe.py pong
   # PC A
   python3 latency_probe.py ping --ros-args -p payload_kb:=900
   # PC B
   ros2 topic bw <카메라 토픽>        # 네트워크로 들어오는 데이터량
   htop ; nvidia-smi                   # (Jetson이면 tegrastats / jtop)
   ```
6. 같은 소프트웨어를 PC A 한 대에서 돌렸을 때(SIL)와 비교한다 → **차이가 HIL에서만 보이는 문제**다.

## 4-1. 영상 분할로 SIL (6일차)
Isaac ROS로 PeopleSemSegNet 사람 분할을 rosbag → Isaac Sim 카메라 순서로 시험하는 전체 과정: [Isaac-ROS-Segmentation](../../05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/README.md)

## 5. 자주 만나는 문제
| 증상 | 원인 → 해결 |
|---|---|
| `ros2 topic list`에 Isaac Sim 토픽이 없다 | ▶ Play를 안 눌렀음 / `ROS_DOMAIN_ID` 다름 / ROS 2 Bridge 확장이 꺼짐(Window → Extensions에서 ROS 2 Bridge 활성화) |
| Isaac Sim 실행 시 ROS 관련 에러 | 다른 ROS 배포판(예: Humble)이 `source`된 터미널에서 Isaac Sim을 실행함 → 새 터미널에서 실행 |
| teleop 키를 눌러도 안 움직임 | teleop 터미널이 선택되지 않았음 / `ros2 topic info /cmd_vel`의 Subscription count가 0 → 토픽 이름 확인 |
| 내 노드의 타이머가 이상하게 빠르거나 느림 | `use_sim_time:=true` 설정 여부와 `/clock` 발행 여부 확인 |
| 두 PC 사이에 토픽이 안 보임 | [[03_HIL]] 7절 표 (방화벽, 멀티캐스트, `ROS_AUTOMATIC_DISCOVERY_RANGE`) |

## 참고 자료
- Isaac Sim — ROS 2 Installation (6.2): https://docs.isaacsim.omniverse.nvidia.com/6.2.0/installation/install_ros.html
- Isaac Sim — ROS 2 Tutorials 목록: https://docs.isaacsim.omniverse.nvidia.com/latest/ros2_tutorials/ros2_landing_page.html
- NVIDIA DLI SIL 과정: https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-sim/latest/developing-robots-with-sil-in-isaac-sim/index.html
- NVIDIA DLI HIL 과정: https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-sim/latest/leveraging-ros-2-and-hil-in-isaac-sim/index.html
