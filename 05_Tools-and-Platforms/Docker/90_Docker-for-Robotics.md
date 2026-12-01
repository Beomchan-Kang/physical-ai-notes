---
title: 로봇 개발에서 Docker 쓰기 (ROS 2, GPU, Isaac Sim, Isaac ROS, SIL)
aliases: [Docker ROS 2, Isaac ROS docker, Isaac Sim container, NVIDIA Container Toolkit, docker compose ROS]
category: 05_Tools-and-Platforms/Docker
level: 입문~중급
status: growing
source:
  - 개인 학습자료 01~05 Docker (PinkLAB)
  - Docker 공식 이미지 ros:jazzy, NVIDIA Container Toolkit 문서, Isaac Sim·Isaac ROS 문서
  - 이 저장소에서 직접 실행한 결과 (2026-12-01, ros:jazzy-ros-core 컨테이너)
updated: 2026-12-01
---

# 로봇 개발에서 Docker 쓰기

## 1. 왜 로봇 개발에서 Docker를 많이 쓰나
| 문제 | Docker로 해결 |
|---|---|
| ROS 2 버전과 Ubuntu 버전이 묶여 있다 (Humble=22.04, Jazzy=24.04) | 24.04 PC에서 `ros:humble` 컨테이너로 Humble 예제 실행 |
| CUDA·PyTorch·Isaac 버전 맞추기가 어렵다 | NVIDIA가 맞춰 둔 공식 컨테이너 사용 |
| PC에서 되던 게 Jetson에서 안 된다 (SIL → HIL) | **같은 컨테이너 정의**를 PC와 Jetson에서 사용 (Isaac ROS 방식) |
| 팀원마다 환경이 다르다 | Dockerfile 하나를 Git으로 공유 |
| 로봇에 소프트웨어 배포 | 이미지를 레지스트리에 올리고 로봇에서 `docker pull` |
→ SIL/HIL 관점: 컨테이너는 **"소프트웨어 + 그 환경"을 한 덩어리로 옮기는 상자**라서, SIL에서 시험한 그대로 HIL·실제 로봇으로 가져갈 수 있다 → [[01_X-in-the-Loop]]

## 2. ROS 2를 컨테이너에서 쓸 때 꼭 알아야 할 옵션
```bash
docker run -it --rm --network host --ipc host -e ROS_DOMAIN_ID=7 ros:jazzy bash
```
| 옵션 | 왜 필요한가 |
|---|---|
| `--network host` | 컨테이너가 호스트 네트워크를 그대로 쓴다. ROS 2(DDS)는 노드를 **자동으로 찾는(멀티캐스트)** 방식이라, 이게 없으면 호스트·다른 컨테이너의 노드가 안 보이는 경우가 많다 |
| `--ipc host` | 같은 PC 안 ROS 2 통신이 쓰는 **공유 메모리**를 함께 쓴다. 없으면 노드는 보이는데 메시지가 안 오는 문제가 생길 수 있다 |
| `-e ROS_DOMAIN_ID=7` | 채널 번호. 호스트·다른 PC와 같아야 서로 보인다 → [[01_ROS2-Basics]] |
| 공식 `ros:` 이미지 | 시작할 때 `/opt/ros/<배포판>/setup.bash`를 자동으로 `source`한다 (ENTRYPOINT) |

ROS 공식 이미지 종류 (Docker Hub `ros`):
| 태그 | 들어 있는 것 | 크기 감 |
|---|---|---|
| `ros:jazzy-ros-core` | rclpy/rclcpp + 기본 메시지(std/geometry/nav 등) | 가장 작음 |
| `ros:jazzy` (= `jazzy-ros-base`) | ros-core + 빌드 도구 등 | 중간 |
| `osrf/ros:jazzy-desktop` | + RViz2, rqt, 데모 (GUI) | 큼 |

### GUI(RViz2, rqt)를 컨테이너에서 띄우기
[[05_Docker-Advanced]] 1절의 X11 방법 그대로다.
```bash
xhost +local:docker
```
```bash
docker run -it --rm --network host --ipc host -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix osrf/ros:jazzy-desktop rviz2
```

## 3. 실습 ①: SIL 코드를 컨테이너 두 개로 (✅ 실제로 실행해 봄)
[[02_SIL]]의 노드 두 개를 **컨테이너 두 개**로 띄운다. 파일: [examples/ros-sil/](examples/ros-sil/)
```
 ┌─ 컨테이너 sil_fake_robot ─┐  /cmd_vel   ┌─ 컨테이너 sil_square_driver ─┐
 │ fake_robot_sim.py         │◀────────────│ square_driver.py              │
 │ (가짜 로봇)               │────────────▶│ (시험받는 소프트웨어)         │
 └───────────────────────────┘   /odom     └───────────────────────────────┘
            같은 호스트 네트워크(--network host), 같은 ROS_DOMAIN_ID
```
### compose.yaml (핵심 부분)
```yaml
x-ros-common: &ros-common              # 두 서비스가 함께 쓰는 설정 (YAML 앵커)
  image: ${ROS_IMAGE:-ros:jazzy}
  network_mode: host                   # = --network host
  ipc: host                            # = --ipc host
  environment:
    - ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-0}
  volumes:
    - ../../../../04_Simulation-and-Data/SIL-HIL/code:/sil:ro   # 코드 폴더 연결 (읽기 전용)
  working_dir: /sil

services:
  fake_robot:
    <<: *ros-common                    # 위 공통 설정을 그대로 가져옴
    command: python3 fake_robot_sim.py --ros-args -p odom_noise:=0.0
  square_driver:
    <<: *ros-common
    depends_on: [fake_robot]           # fake_robot을 먼저 시작
    command: python3 square_driver.py
```
| 줄 | 설명 |
|---|---|
| `x-ros-common: &ros-common` | `x-`로 시작하는 키는 Compose가 무시한다. 여기에 공통 설정을 적고 `&이름`으로 **앵커**를 단다 |
| `<<: *ros-common` | 앵커의 내용을 이 자리에 **붙여 넣기** (중복 줄이기) |
| `${ROS_IMAGE:-ros:jazzy}` | 환경 변수 `ROS_IMAGE`가 있으면 그 값, 없으면 `ros:jazzy` |
| `volumes: ...:/sil:ro` | 빌드 없이 **호스트의 코드를 그대로** 연결 → 코드를 고치면 바로 반영. `ro` = 읽기 전용 |
| `command:` | 컨테이너에서 실행할 명령 (이미지의 CMD를 덮어씀) |

### 실행
```bash
cd ~/physical-ai-notes/05_Tools-and-Platforms/Docker/examples/ros-sil
```
```bash
docker compose up --abort-on-container-exit
```
→ `--abort-on-container-exit`: 컨테이너 하나가 끝나면(주행 완료) 나머지도 정리
```bash
docker compose down
```
### 실제 실행 결과 (이 저장소에서 확인, `ROS_IMAGE=ros:jazzy-ros-core`)
```
sil_fake_robot     | [INFO] [...] [fake_robot_sim]: fake robot ready: 50.0 Hz, noise=0.0 m, delay=0 steps
sil_square_driver  | [INFO] [...] [square_driver]: square_driver started: waiting for /odom ...
sil_square_driver  | [INFO] [...] [square_driver]: square finished at x=-0.05, y=0.04
sil_square_driver exited with code 0
sil_fake_robot exited with code 0
```
- 약 28초 만에 정사각형을 완료했다. 끝 위치 (−0.05, 0.04)는 [[02_SIL]]의 ROS 없는 시뮬레이션 결과(약 5.5 cm)와 같다.
- 처음 실행했을 때는 `docker compose`가 컨테이너를 끌 때 보내는 **종료 신호(SIGTERM)** 때문에 `ExternalShutdownException` 에러가 났다. 그래서 노드 코드에 이 예외를 처리하도록 고쳤다. 실제로 돌려 봐야 찾는 문제의 좋은 예다.

### 직접 이미지로 굽기 (Dockerfile)
코드를 이미지 **안에 넣어서** 다른 PC·로봇으로 그대로 옮기고 싶을 때:
```bash
cd ~/physical-ai-notes
```
```bash
docker build -f 05_Tools-and-Platforms/Docker/examples/ros-sil/Dockerfile -t sil-demo:jazzy 04_Simulation-and-Data/SIL-HIL/code
```
```bash
docker run --rm -it --network host --ipc host sil-demo:jazzy python3 square_driver.py
```
| 조각 | 뜻 |
|---|---|
| `-f <Dockerfile 경로>` | Dockerfile이 빌드 폴더 밖에 있을 때 위치 지정 |
| 마지막 인자 (`.../SIL-HIL/code`) | **빌드 컨텍스트**: `COPY *.py ./`가 이 폴더의 파일을 복사 |
| `--build-arg ROS_IMAGE=ros:jazzy-ros-core` | (선택) Dockerfile의 `ARG ROS_IMAGE` 값을 바꿔 작은 이미지로 |

## 4. 실습 ②: HIL 흉내 — 컨테이너 사이 지연 재기 (✅ 실제로 실행해 봄)
```bash
C=~/physical-ai-notes/04_Simulation-and-Data/SIL-HIL/code
```
```bash
# "로봇 컴퓨터" 역할 컨테이너 (백그라운드)
docker run -d --rm --name pong --network host --ipc host -v $C:/sil:ro -w /sil ros:jazzy-ros-core python3 latency_probe.py pong
```
```bash
# "시뮬레이터" 쪽: 1 KB, 900 KB(영상 1장 크기)
docker run --rm --network host --ipc host -v $C:/sil:ro -w /sil ros:jazzy-ros-core python3 latency_probe.py ping --ros-args -p payload_kb:=1 -p count:=50
```
```bash
docker run --rm --network host --ipc host -v $C:/sil:ro -w /sil ros:jazzy-ros-core python3 latency_probe.py ping --ros-args -p payload_kb:=900 -p count:=50
```
```bash
docker stop pong
```
**실제 측정 결과** (같은 PC 안의 컨테이너 두 개, 클라우드 VM):
| 메시지 크기 | 받은 수 | RTT 중간값 | p95 | 최대 | 편도 ≈ |
|---|---|---|---|---|---|
| 1 KB | 50/50 | 1.36 ms | 1.53 ms | 1.70 ms | 0.68 ms |
| 900 KB | 50/50 | 26.07 ms | 26.82 ms | 28.66 ms | 13.03 ms |
→ **네트워크를 건너지 않는 같은 PC에서도** 영상 크기 메시지는 왕복 26 ms가 걸렸다. 실제 HIL처럼 다른 PC·Jetson으로 보내면 더 늘어난다 → 반드시 직접 재 봐야 한다 ([[03_HIL]] 7절).

**같은 방식으로 지연이 큰 SIL도 실제 ROS 2로 확인했다** (명령 지연 800 ms = `cmd_delay_steps:=40`):
```
[fake_robot_sim]: fake robot ready: 50.0 Hz, noise=0.0 m, delay=40 steps
[square_driver]: square finished at x=0.47, y=-0.18      ← 원점에서 약 50 cm 빗나감
```
→ [[02_SIL]] 4절의 그래프(800 ms에서 피드백 버전도 망가짐)와 같은 결론이다.

## 5. GPU 컨테이너 (Isaac Sim, PyTorch)
준비: 호스트에 NVIDIA 드라이버 + **NVIDIA Container Toolkit** ([[02_Install-Docker]] 6절)
```bash
docker run --rm --gpus all ubuntu:24.04 nvidia-smi     # 컨테이너 안에서 GPU가 보이면 준비 완료
```
| 옵션 | 뜻 |
|---|---|
| `--gpus all` | 모든 GPU를 컨테이너에 연결 (`--gpus '"device=0"'`: 0번 GPU만) |

### Isaac Sim 컨테이너 (NVIDIA NGC)
- 이미지: `nvcr.io/nvidia/isaac-sim:<버전>` (예: 5.1.0). NGC = NVIDIA의 컨테이너 레지스트리
- 주 용도: **화면 없는 서버·클라우드**에서 Isaac Sim 실행 (headless), 대량 데이터 생성·학습
- 실행 형태 (세부 볼륨·옵션은 버전별 Isaac Sim 문서 "Container Installation"을 따른다):
  ```bash
  docker run --name isaac-sim --entrypoint bash -it --rm --gpus all --network host -e "ACCEPT_EULA=Y" -e "PRIVACY_CONSENT=Y" nvcr.io/nvidia/isaac-sim:5.1.0
  ```
  → 컨테이너 안에서 `./runheadless.sh` 등으로 실행하고, 화면은 스트리밍 클라이언트로 본다
- `ACCEPT_EULA=Y`: NVIDIA 라이선스에 동의한다는 표시 (직접 읽고 동의할 것)
- 처음 실행할 때 셰이더 캐시를 만드느라 오래 걸린다 → 캐시 폴더를 `-v`로 연결해 두면 다음부터 빠르다

### Isaac ROS 개발 컨테이너
Isaac ROS(GPU 가속 ROS 2 패키지)는 **공식 개발 환경 자체가 Docker**다.
```bash
mkdir -p ~/workspaces/isaac_ros-dev/src && cd ~/workspaces/isaac_ros-dev/src
```
```bash
git clone https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_common.git     # 버전 브랜치는 Isaac ROS 문서 기준으로 선택
```
```bash
cd isaac_ros_common && ./scripts/run_dev.sh     # 개발 컨테이너를 만들고 접속 (워크스페이스는 볼륨으로 연결)
```
- 같은 스크립트가 x86 PC와 **Jetson(aarch64)**에서 각각 맞는 이미지를 쓴다 → SIL(PC)과 HIL(Jetson)을 같은 환경으로
- 6일차 영상 분할 실습이 이 방식으로 진행된다 → [[90_Isaac-SIL-HIL]]

## 6. 자주 만나는 문제
| 증상 | 원인 → 해결 |
|---|---|
| `failed to connect to the docker API ... docker.sock` | Docker 데몬이 꺼짐 → `sudo systemctl start docker` |
| `permission denied ... docker.sock` | docker 그룹에 없음 → [[02_Install-Docker]] 4절 후 재로그인 |
| `429 Too Many Requests` (pull 중) | Docker Hub 익명 다운로드 횟수 제한 → 잠시 후 다시, 또는 `docker login` (로그인하면 제한이 늘어남) |
| 컨테이너의 ROS 2 노드가 호스트에서 안 보임 | `--network host`, `--ipc host`, `ROS_DOMAIN_ID` 확인 |
| 노드는 보이는데 메시지가 안 옴 | `--ipc host` 빠짐 (공유 메모리) |
| GUI가 안 뜸 (`could not connect to display`) | `xhost +local:docker`, `-e DISPLAY`, `-v /tmp/.X11-unix` |
| GPU가 안 보임 | NVIDIA Container Toolkit 설치, `--gpus all` |
| 컨테이너에서 고친 코드가 사라짐 | 컨테이너를 지웠음 → 코드는 `-v`로 연결한 **호스트 폴더**에서 고친다 |
| 디스크가 꽉 참 | `docker system df` → `docker system prune` (확인 후) |

## 연결된 개념
- [[01_About-Docker]] · [[03_Docker-Basics]] · [[04_Building-Images]] · [[05_Docker-Advanced]]
- [[02_SIL]] · [[03_HIL]] · [[01_ROS2-Basics]] · [[Isaac-Sensor-Setup]]
