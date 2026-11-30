---
title: ROS 2 기초 (Ubuntu 24.04 + Jazzy)
aliases: [ROS 2, ROS2, Jazzy, 노드, 토픽, Twist, use_sim_time]
category: 05_Tools-and-Platforms/ROS2
level: 입문
status: growing
source: [개인 학습자료 5-1 ROS 2 핵심과 SIL, ROS 2 Jazzy 공식 문서]
updated: 2026-11-30
---

# ROS 2 기초

## 1. ROS 2란?
로봇 프로그램(카메라 읽기, 길 찾기, 모터 제어…)을 **작은 프로그램(노드) 여러 개로 나누고, 이들이 서로 메시지를 주고받게 해 주는 도구 모음**이다.
- 버전 이름: Humble(Ubuntu 22.04), **Jazzy(Ubuntu 24.04, 2024년 LTS)**, Kilted 등. **Ubuntu 버전과 짝이 정해져 있다.**
- Isaac Sim, Isaac ROS, Nav2, MoveIt이 모두 ROS 2로 연결된다.

## 2. 핵심 개념 4개
```
 [노드 A: teleop] ──(발행)──▶ 토픽 /cmd_vel ──(구독)──▶ [노드 B: 로봇]
                        메시지 형식: geometry_msgs/msg/Twist
```
| 용어 | 뜻 | 예 |
|---|---|---|
| 노드 (node) | 일 하나를 맡은 프로그램 | `teleop_twist_keyboard`, Isaac Sim 안의 ROS 2 브리지 |
| 토픽 (topic) | 노드끼리 메시지를 주고받는 이름 붙은 통로 | `/cmd_vel` |
| 메시지 (message) | 토픽으로 오가는 데이터 형식 | `geometry_msgs/Twist` (선속도·각속도) |
| 발행 / 구독 | 보내는 쪽 / 받는 쪽 | teleop이 발행, Isaac Sim 그래프가 구독 |
- 한 토픽에 보내는 쪽과 받는 쪽이 **여러 개**여도 된다. 보내는 쪽은 누가 받는지 모른다 → 갈아 끼우기 쉽다 ([[02_SIL]]의 핵심).
- 그 밖의 통신 방식: **서비스**(요청-응답, 예: "지도 저장해"), **액션**(오래 걸리는 일 + 중간 보고, 예: "저기까지 가")

## 3. Twist 메시지 — 바퀴 로봇에게 주는 명령
```yaml
linear:  {x: 0.2, y: 0.0, z: 0.0}    # 앞으로 0.2 m/s
angular: {x: 0.0, y: 0.0, z: 0.5}    # 위에서 볼 때 반시계로 0.5 rad/s
```
- 바퀴 두 개로 움직이는 로봇(차동 구동)은 **`linear.x`(앞뒤)와 `angular.z`(제자리 회전) 두 값만** 쓴다. 나머지는 0이다 → [[05_Mobile-Robot-Kinematics]]
- **ROS의 약속(REP-103)**: x = 로봇 앞쪽, y = 왼쪽, z = 위쪽. `angular.z`가 +이면 **왼쪽(반시계)**으로 돈다.
- 단위: m/s, rad/s (1 rad ≈ 57°, 0.5 rad/s → 1초에 약 29°)

**터미널에서 직접 보내 보기**
```bash
# 0.2 m/s로 앞으로 가며 0.5 rad/s로 왼쪽 회전 → 반지름 0.4 m 원을 그림 (R = v/ω)
ros2 topic pub --rate 10 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}, angular: {z: 0.5}}"
# 정지 (한 번만 보내기)
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{}"
```

## 4. 시뮬레이션 시간 (sim time)
- Isaac Sim은 **실제 시계와 다른 시뮬레이션 시계**를 가진다. 컴퓨터가 느리면 시뮬레이션 1초가 실제로 2초 걸릴 수 있다.
- 그래서 시뮬레이터와 함께 도는 ROS 2 노드는 `/clock` 토픽(시뮬레이션 시간)을 따르게 한다.
  ```bash
  ros2 run <패키지> <노드> --ros-args -p use_sim_time:=true
  ros2 launch nav2_bringup ... use_sim_time:=true     # launch 파일 인자로도
  ```
- **왜 중요한가?** "1초에 0.3 m 가라"는 계산이 실제 시계로 되면, 시뮬레이션이 느릴 때 로봇이 너무 빨리 가는 것처럼 계산이 틀어진다. 지도 만들기(SLAM)나 영상 분할처럼 **시각을 맞춰야 하는 작업**에서 특히 중요하다.
- teleop처럼 시간에 민감하지 않은 노드는 설정하지 않아도 된다.

## 5. Ubuntu 24.04에 ROS 2 Jazzy 설치
> 공식 문서(docs.ros.org → Jazzy → Installation → Ubuntu deb packages)의 최신 절차를 우선한다. 아래는 2025년 이후 공식 방식(ros2-apt-source)의 요약이다.
```bash
# 1) 준비
sudo apt update && sudo apt install -y software-properties-common curl
sudo add-apt-repository universe

# 2) ROS 2 저장소 등록 (ros2-apt-source 패키지)
export ROS_APT_SOURCE_VERSION=$(curl -s https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | grep -F "tag_name" | awk -F\" '{print $4}')
curl -L -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.$(. /etc/os-release && echo $VERSION_CODENAME)_all.deb"
sudo dpkg -i /tmp/ros2-apt-source.deb

# 3) 설치 (desktop = rviz, rqt, 데모 포함)
sudo apt update && sudo apt install -y ros-jazzy-desktop ros-jazzy-teleop-twist-keyboard

# 4) 터미널을 열 때마다 자동으로 불러오기
echo 'source /opt/ros/jazzy/setup.bash' >> ~/.bashrc
source ~/.bashrc

# 5) 확인: 두 터미널에서
ros2 run demo_nodes_cpp talker
ros2 run demo_nodes_py listener      # "I heard: [Hello World: N]"
```

## 6. 꼭 알아야 할 명령어
| 명령 | 하는 일 |
|---|---|
| `ros2 node list` | 실행 중인 노드 목록 |
| `ros2 topic list` | 토픽 목록 |
| `ros2 topic info /cmd_vel` | 메시지 형식, 발행·구독하는 노드 수 |
| `ros2 topic echo /odom` | 토픽 내용을 실시간으로 출력 |
| `ros2 topic hz /odom` | 1초에 몇 번 오나 |
| `ros2 topic bw /camera/image_raw` | 1초에 몇 MB 오나 |
| `ros2 topic pub ...` | 터미널에서 메시지 보내기 |
| `ros2 interface show geometry_msgs/msg/Twist` | 메시지 형식(필드) 보기 |
| `ros2 run <패키지> <노드>` | 노드 실행 |
| `ros2 launch <패키지> <launch 파일>` | 여러 노드를 한꺼번에 실행 |
| `ros2 param list` / `get` / `set` | 노드 파라미터 보기·바꾸기 |
| `rqt_graph` | 노드-토픽 연결도를 그림으로 |
| `rviz2` | 센서 데이터·로봇 모델·지도를 3D로 보기 |

## 7. 여러 컴퓨터·여러 팀이 함께 쓸 때
| 환경 변수 | 뜻 | 예 |
|---|---|---|
| `ROS_DOMAIN_ID` | 채널 번호. **같은 번호끼리만** 보인다 | `export ROS_DOMAIN_ID=7` |
| `ROS_AUTOMATIC_DISCOVERY_RANGE` | 노드를 자동으로 찾는 범위 (`LOCALHOST` = 내 PC만, `SUBNET` = 같은 네트워크, 기본값) | 강의장에서 내 PC만 쓰려면 `LOCALHOST` |
| `RMW_IMPLEMENTATION` | 내부 통신(DDS) 종류. 서로 다르면 연결이 안 될 수 있다 | 비워 두면 기본(Fast DDS) |
→ 두 PC 연결 실습: [[03_HIL]] 7절

## 8. 실습 코드
- 파이썬 노드 뼈대와 한 줄씩 설명: [[04_Code-Explained]]
- SIL 실습 노드(가짜 로봇, 정사각형 주행): [[02_SIL]] 5절
- Isaac Sim과 연결: [[90_Isaac-SIL-HIL]]

## 참고 자료
- ROS 2 Jazzy 문서: https://docs.ros.org/en/jazzy/
- Isaac Sim — ROS 2 Installation: https://docs.isaacsim.omniverse.nvidia.com/6.2.0/installation/install_ros.html
