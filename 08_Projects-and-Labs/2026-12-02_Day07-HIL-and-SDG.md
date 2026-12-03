---
title: 7일차 수업 정리 — HIL 실습(PC 두 대) · 합성 데이터 생성(SDG) · YOLO 미세조정
aliases: [Day07, HIL 실습, SDG, Replicator, 팔레트잭, YOLO 미세조정, LOCO]
category: 08_Projects-and-Labs
level: 입문
status: draft
source:
  - 개인 학습자료 7-1 HIL 환경 준비, 7-2 HIL 실습, 7-3 SDG와 도메인 랜덤화, 7-4 Replicator 실습, 7-5 YOLO 미세조정, 7-6 정리·공식 과정과 다르게 한 것 (PinkLAB, NVIDIA DLI S-OV-32 L3~L4 · SDG L1~L5 기반)
updated: 2026-12-02
---

# 7일차 수업 정리 — HIL 실습 · 합성 데이터 생성(SDG) · YOLO 미세조정

> 📖 용어 사전(Jetson, SSH, Replicator, KITTI, SDG, mAP 등 약 100개): [2026-12-02_Day07-Terms.md](2026-12-02_Day07-Terms.md)
>
> 이 노트는 **"이걸 왜 하는지"**를 먼저 설명하고, 그다음 **어떻게 하는지**를 적었다.
> 명령마다 **어느 컴퓨터, 어느 터미널에서** 치는지 표시했다.
> - 🅰️ **PC A** = 시뮬레이터 컴퓨터 (Isaac Sim이 도는 PC)
> - 🅱️ **PC B** = 로봇 컴퓨터 역할 (원래는 Jetson. 수업에서는 두 번째 PC)
> - **호스트** = 일반 터미널 (`leo@...:~$` 같은 프롬프트)
> - **컨테이너** = `isaac-ros activate` 후의 터미널 (`admin@...:/workspaces/isaac_ros-dev$`)

---

## 0. 큰 그림: 7일차는 왜 이 순서인가

### 0-1. 지금까지의 흐름
| 일차 | 한 일 | 질문 |
|---|---|---|
| 5일차 | SIL·HIL 개념, OmniGraph로 로봇 운전 | 시뮬레이터에 내 소프트웨어를 어떻게 연결하나? |
| 6일차 | **SIL** 실습: Isaac ROS UNet(사람 분할)을 rosbag → Isaac Sim 영상으로 시험 | 내 인식 소프트웨어가 **논리적으로** 맞게 동작하나? |
| **7일차 오전** | **HIL** 실습: 같은 인식 노드를 **다른 컴퓨터(로봇 컴퓨터 역할)**로 옮겨 시험 | 그 소프트웨어가 **실제 로봇 컴퓨터에서도** 제 속도로 도나? |
| **7일차 오후** | **SDG**: Isaac Sim으로 학습 데이터를 만들어 물체 탐지 모델(YOLO) 학습 | 인식 모델 **자체를** 어떻게 만들거나 내 일에 맞게 고치나? |
| 8일차 | Kit App Streaming, DLI 2 리뷰 | — |

### 0-2. 한 장으로 보는 "왜"
로봇이 창고에서 사람과 팔레트잭을 알아보고 안전하게 움직이게 만든다고 생각해 보자.
```
 ① 인식 모델이 필요하다 ──────────▶ ② 모델을 로봇 소프트웨어에 넣는다 ──▶ ③ 로봇 컴퓨터에서 돌려 본다 ──▶ ④ 실제 로봇
    (사람·팔레트잭을 찾는 AI)            (ROS 2 노드, Isaac ROS)              (Jetson: 속도·메모리 충분?)
    7일차 오후: SDG + YOLO               6일차: SIL                           7일차 오전: HIL
```
- **6일차(SIL)**는 ②를 시험했다: "소프트웨어가 맞게 동작하나?"
- **7일차 오전(HIL)**은 ③을 시험한다: "**진짜 로봇 컴퓨터에서도** 제 속도로 도나?"
- **7일차 오후(SDG)**는 ①로 돌아간다: "모델이 내 창고의 **팔레트잭**을 못 찾으면? 데이터를 만들어 다시 가르친다."
- 그리고 새로 만든 모델은 다시 ② → ③ → ④로 간다. 이 **반복 고리**가 Physical AI 개발의 실제 모습이다.

> 💡 한 줄 요약: **"데이터를 만들고(SDG) → 모델을 학습하고 → 소프트웨어에 넣어 시뮬레이션으로 시험하고(SIL) → 실제 컴퓨터에서 시험하고(HIL) → 실제 로봇으로"**. 모든 단계에서 Isaac Sim이 "가짜 세상"을 만들어 준다.

---

# Part 1. HIL — Jetson 대신 PC 두 대 (7-1, 7-2)

## 1. HIL을 왜 하나 (다시 보기)
| | SIL (6일차) | HIL (오늘) |
|---|---|---|
| 센서 입력 | 시뮬레이터 | **여전히 시뮬레이터** |
| 소프트웨어가 도는 곳 | 개발 PC (Isaac Sim과 같은 PC) | **실제 로봇 컴퓨터** (Jetson 등) |
| 확인하는 것 | 논리가 맞나 | **하드웨어에서 버티나**: 메모리, 속도, 네트워크 |

**HIL에서 처음 드러나는 문제 3가지** (그래서 HIL을 한다):
1. **메모리 부족**: 개발 PC(예: 16 GB GPU)에서는 넉넉하던 모델이 Jetson(예: 8 GB 공유 메모리)에서는 안 올라간다.
2. **처리 속도가 카메라를 못 따라감**: 카메라는 초당 30장을 보내는데 인식은 초당 10장만 처리하면, 로봇은 0.1초씩 **늦은 세상**을 보고 움직인다.
3. **네트워크 전송 지연**: 영상이 선을 타고 다른 컴퓨터로 건너가는 시간이 생긴다.

자세한 개념: [[03_HIL]]

## 2. 공식 과정 vs 이 수업 — 왜 PC 두 대인가
| | 공식 과정 (S-OV-32) | 이 수업 |
|---|---|---|
| 시뮬레이터 PC | Ubuntu 22.04 · Isaac Sim | **PC A**: Ubuntu 24.04 · Isaac Sim 5.1 |
| 로봇 컴퓨터 | **Jetson Orin Nano** (JetPack 6.1) | **PC B**: 두 번째 실습 PC의 Isaac ROS 4.0 컨테이너 |
| 자원 보기 | `jtop` (jetson-stats) · Isaac ROS Jetson Stats | `gpu_diag_node.py` (pynvml) → `/diagnostics` |
| ROS | Humble · Isaac ROS 3.2 | Jazzy · Isaac ROS 4.0 |
| 연결 | 공유기 · 유선 LAN | 같음 (2인 1조) |

**왜 PC 두 대로 해도 HIL 공부가 되나?**
- 강의장에 Jetson이 없다. 대신 PC 두 대로 **같은 구조**를 만든다.
  - 영상은 **네트워크로 건너가고** → 인식은 **다른 컴퓨터의 GPU**에서 돌고 → 결과가 **다시 돌아온다.**
- HIL의 핵심 세 가지(**연산 분리 · 네트워크 · 자원 확인**)는 그대로 경험할 수 있다.

**PC 두 대 방식의 한계** (꼭 알아 둘 것):
- PC B의 GPU가 Jetson보다 **훨씬 강하다.** 그래서 "저사양 컴퓨터에서 버티나?"는 그대로 재현되지 않는다.
- 그래서 7-2에서 **CPU를 일부러 줄여** 저사양을 흉내 낸다.
- 강사 PC는 **한 대**로 구조만 확인했다 (Isaac Sim과 UNet이 같은 GPU를 씀 → GPU 98%가 나온 이유). 2인 1조라면 실제로 두 대로 나눠 해 본다.

## 3. 두 PC 연결 (2인 1조) — 단계마다 이유
```
 ┌──────── PC A (시뮬레이터) ────────┐      유선 LAN      ┌──────── PC B (로봇 컴퓨터 역할) ────────┐
 │ Isaac Sim 5.1 (Sample Scene)       │  카메라 영상 ────▶ │ Isaac ROS 컨테이너                       │
 │  Nova Carter 카메라 영상 발행       │  /front_stereo_... │  UNet 분할 (GPU)                        │
 │  192.168.50.A                      │ ◀──── 결과·진단 ── │  gpu_diag_node.py (/diagnostics)         │
 └────────────────────────────────────┘   ROS 2 (DDS)       │  192.168.50.B                           │
                                                             └─────────────────────────────────────────┘
          같은 공유기(스위치) · 같은 ROS_DOMAIN_ID · 컨테이너는 --network host
```

### 3-1. 유선으로 연결
- 두 PC를 **같은 공유기(또는 스위치)**에 LAN 선으로 연결한다.
- **왜 유선이 필수인가?**
  - 데이터가 크다: Isaac Sim 카메라 영상 1장 = 1920 × 1200 × 3바이트 ≈ **6.9 MB**. 초당 10장만 보내도 약 **0.55 Gbps**다. Wi-Fi로는 끊기거나 밀린다.
  - **신호 안정성**: 무선은 주변 기기 간섭으로 순간적으로 끊긴다.
  - **실시간성**: 유선은 지연이 작고 일정하다. 무선은 지연이 들쭉날쭉하다(가끔 수백 ms).
  - 실제 로봇에서도 카메라와 로봇 컴퓨터는 **선(GMSL, USB, 이더넷)**으로 연결한다.

### 3-2. 각 PC의 IP를 고정으로
- 설정: **Settings → Network → Wired → IPv4 → Manual(고정 주소)**
  - Address: `192.168.50.x` (PC마다 다른 끝 번호. 예: PC A = 192.168.50.11, PC B = 192.168.50.12)
  - Netmask: `255.255.255.0`
- **왜 고정 IP?** 자동(DHCP)으로 두면 재부팅할 때마다 주소가 바뀔 수 있다. 그러면 `ssh`나 `ping`에 쓸 상대 주소를 매번 다시 찾아야 한다.
- **왜 앞 세 자리를 같게?** Netmask `255.255.255.0`은 "앞 세 자리가 같으면 같은 동네(서브넷)"라는 뜻이다. 같은 동네여야 공유기 없이도 서로 직접 찾는다. ROS 2의 자동 탐색(DDS)도 같은 서브넷에서 잘 된다.

### 3-3. 연결 확인 — `ping`
🅰️ PC A · 호스트 터미널 (PC B에서도 반대로 한 번):
```bash
ping -c 4 192.168.50.12
```
- `-c 4`: 4번만 보내고 끝낸다.
- `0% packet loss`면 연결 OK.
- **왜 먼저 ping?** ROS 2가 안 될 때 "네트워크 문제인지, ROS 설정 문제인지"를 나누기 위해서다. ping이 안 되면 ROS 2는 절대 안 된다.
- 안 되면 확인: 랜선, 같은 공유기인지, 방화벽.

🅰️/🅱️ 호스트 터미널 — 방화벽 상태 확인:
```bash
sudo ufw status
```

### 3-4. PC B에 원격 접속 준비 — SSH 서버
🅱️ PC B · 호스트 터미널:
```bash
sudo apt install -y openssh-server
```
- **왜?** 실제 Jetson은 로봇 안에 들어가 있어서 **모니터·키보드가 없다.** 그래서 다른 컴퓨터에서 **SSH**(원격 터미널)로 접속해 다룬다. 이 습관을 미리 연습한다.

### 3-5. PC A에서 PC B로 원격 접속
🅰️ PC A · 호스트 터미널:
```bash
ssh <PC B 사용자이름>@192.168.50.12
```
- 처음 접속하면 "이 컴퓨터를 믿겠냐(fingerprint)"고 묻는다 → `yes` → PC B 사용자 비밀번호 입력
- 접속되면 프롬프트가 PC B의 것으로 바뀐다. **이 터미널에서 치는 명령은 PC B에서 실행된다.**
- 2인 1조라면 각자 자기 PC 앞에서 해도 된다 (공식 과정은 Jetson에 화면이 없어서 SSH로만 다룬다).

### 3-6. 같은 `ROS_DOMAIN_ID`로 통일
🅰️ PC A와 🅱️ PC B · 호스트 터미널 (두 PC 모두, 같은 숫자로):
```bash
export ROS_DOMAIN_ID=<시뮬레이터 PC의 ROS_DOMAIN_ID>
```
- **왜?** `ROS_DOMAIN_ID`는 ROS 2의 **채널 번호**다. 같은 번호끼리만 서로의 토픽이 보인다.
  - 평소 수업에서는 옆 사람 로봇과 섞이지 않게 **좌석마다 다른 번호**를 썼다.
  - 오늘은 **짝끼리 같은 번호**로 맞춰야 PC A의 영상이 PC B에서 보인다.
- `export`는 **그 터미널에서만** 유효하다. 새 터미널을 열면 다시 해야 한다. 계속 쓰려면 `~/.bashrc`에 넣는다.
- Isaac ROS 컨테이너는 `--network host`(호스트 네트워크를 그대로 사용)라서 **다른 PC와 바로 통신**한다. 그리고 `isaac-ros activate`가 호스트의 `ROS_DOMAIN_ID`를 컨테이너로 넘겨준다.

## 4. PC B (로봇 컴퓨터) 준비
### 4-1. Isaac ROS 컨테이너로 들어가기
🅱️ PC B · 호스트 터미널:
```bash
source /opt/ros/jazzy/setup.bash
```
```bash
isaac-ros activate
```
→ 프롬프트가 `admin@...:/workspaces/isaac_ros-dev$`로 바뀌면 컨테이너 안이다.

### 4-2. UNet 패키지 설치
🅱️ PC B · **컨테이너** 터미널:
```bash
sudo apt update
```
```bash
sudo apt-get install -y ros-jazzy-isaac-ros-unet
```
- **왜 또 설치?** 이 컨테이너는 닫으면 apt로 설치한 것이 사라진다(`--rm`). 6일차에 받은 **모델·엔진은 호스트 폴더에 남아 있으므로** 다시 받지 않는다. → [[03_Setup-Isaac-ROS-4.0]]

### 4-3. 보기 도구 설치
🅱️ PC B · **컨테이너** 터미널:
```bash
sudo apt-get install -y ros-jazzy-rqt-runtime-monitor
```
- **왜?** 진단 정보(`/diagnostics`)를 표로 보는 GUI 도구다 (공식 과정의 Diagnostics Viewer 역할).

### 4-4. 진단 노드 파일 복사
🅱️ PC B · **호스트** 터미널:
```bash
cp ~/nvidia_dli/day07/labs/gpu_diag_node.py ~/nvidia_dli/isaac_ros-dev/
```
- **왜 호스트에서 복사?** `~/nvidia_dli/isaac_ros-dev`(호스트) = `/workspaces/isaac_ros-dev`(컨테이너), **같은 폴더**다. 호스트에서 여기에 넣으면 컨테이너에서 바로 보인다.
- **왜 이 노드가 필요한가?**
  - 공식 과정: Jetson에 `jetson-stats`(`jtop`) + `isaac_ros_jetson_stats`를 깔아 Jetson 상태(GPU, CPU, 온도, 전력)를 ROS 2 `/diagnostics` 토픽으로 보낸다 → 데스크톱 rqt로 본다.
  - 이 수업: 일반 PC에는 `jtop`이 없다. 그래서 **같은 일을 하는** `gpu_diag_node.py`를 쓴다.
  - 이 노드는 NVIDIA 드라이버의 **NVML** 라이브러리(파이썬용 `pynvml`, 컨테이너에 이미 들어 있음)로 GPU 사용률·온도 등을 읽어 `/diagnostics`로 보낸다.
- **왜 자원 정보를 ROS 토픽으로 보내나?** 로봇 컴퓨터는 화면이 없다. 상태를 **ROS 2 토픽으로 내보내면** 다른 컴퓨터에서도, 기록(rosbag)에서도 볼 수 있다.

---

## 5. [실습 7-2] HIL — PC B에서 인식하고 자원 확인
### 5-0. 전체 순서
| 단계 | 어디서 | 무엇을 | 왜 |
|---|---|---|---|
| ① | 🅰️ PC A | Isaac Sim 5.1 → Sample Scene → Play | 센서(카메라 영상)를 만들어 줄 "가짜 세상" |
| ② | 🅱️ PC B | `isaac-ros activate` → 토픽 확인 → UNet 실행 | 인식을 **다른 컴퓨터**에서 돌린다 (HIL의 핵심) |
| ③ | 🅱️ PC B | `gpu_diag_node.py` 실행 | 그 컴퓨터의 **자원 사용량**을 본다 |
| ④ | 🅰️ PC A (또는 B) | rqt Runtime Monitor · Image View | 결과와 자원을 **눈으로** 확인 |
| ⑤ | 🅱️ PC B | 처리 속도 재기 → 자원 줄여서 다시 재기 | "저사양에서도 버티나?" |

### 5-1. 🅰️ PC A — Isaac Sim 샘플 장면
🅰️ PC A · 호스트 터미널 (한 줄씩):
```bash
export ROS_DISTRO=jazzy RMW_IMPLEMENTATION=rmw_fastrtps_cpp
```
```bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$HOME/nvidia_dli/isaacsim/exts/isaacsim.ros2.bridge/jazzy/lib
```
```bash
export ROS_DOMAIN_ID=<로봇 컴퓨터(PC B)와 같은 번호>
```
```bash
~/nvidia_dli/isaacsim/isaac-sim.sh
```
| 줄 | 왜 |
|---|---|
| `ROS_DISTRO=jazzy` | Isaac Sim의 ROS 2 브리지에게 **Jazzy**를 쓰라고 알려 준다 |
| `RMW_IMPLEMENTATION=rmw_fastrtps_cpp` | ROS 2의 통신 방식(DDS 종류)을 **Fast DDS**로 정한다. **두 PC가 같은 종류**여야 서로 말이 통한다 |
| `LD_LIBRARY_PATH=...isaacsim.ros2.bridge/jazzy/lib` | Isaac Sim에 **들어 있는** ROS 2 Jazzy 라이브러리 위치를 알려 준다 (시스템 ROS를 `source`하지 않고 내장 라이브러리로 실행하는 방법) |
| `ROS_DOMAIN_ID=...` | PC B와 같은 채널 |
| `isaac-sim.sh` | Isaac Sim 실행 |
- 장면: **Window > Examples > Robotics Examples > ROS2 > ISAAC ROS > Sample Scene > Load Sample Scene → ▶ Play** (6일차와 같음) → [[05_Lab-Isaac-Sim-SIL]]

### 5-2. 🅱️ PC B — 컨테이너에서 Isaac Sim 토픽 확인
🅱️ PC B · 호스트 터미널:
```bash
isaac-ros activate
```
🅱️ PC B · **컨테이너** 터미널:
```bash
ros2 topic list | grep -E 'front_stereo_camera|unet|diagnostics'
```
- **PC A의 Play 전**: 카메라 토픽이 없다.
- **PC A의 Play 후**: `/front_stereo_camera/left/image_rect_color`가 보여야 한다 (공식 L4의 첫 확인).
- **왜 이걸 먼저 확인?** 영상이 **네트워크를 건너 PC B까지 왔는지**를 확인하는 것이다. 안 보이면 UNet을 켜도 소용없다. → 3-3(ping), 3-6(DOMAIN_ID) 다시 확인

### 5-3. 🅱️ PC B — UNet 실행 (6일차 6-4와 같은 명령)
🅱️ PC B · **컨테이너** 터미널 (한 줄 명령):
```bash
ros2 launch isaac_ros_unet isaac_ros_unet_tensor_rt_isaac_sim.launch.py engine_file_path:=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/deployable_quantized_vanilla_unet_onnx_v2.0/1/model.plan input_binding_names:=['input_1:0']
```
- `Node was started` 같은 로그가 나오면 된다. **이 터미널은 그대로 둔다.**
- **왜 6일차와 똑같은 명령인가?** 그게 바로 HIL의 요점이다. **소프트웨어는 바꾸지 않고, 도는 장소(컴퓨터)만 바꾼다.** 그래야 "느려졌다면 그건 하드웨어·네트워크 때문"이라고 말할 수 있다.

### 5-4. 🅱️ PC B — 진단 노드 실행
🅱️ PC B · 새 호스트 터미널:
```bash
isaac-ros activate
```
🅱️ PC B · **컨테이너** 터미널:
```bash
python3 gpu_diag_node.py
```
- 출력의 `source: pynvml` → NVIDIA 드라이버에서 **직접** 읽은 값이다.
- 수업 예: **GPU 98% · 67 °C** → 한 PC에서 Isaac Sim과 UNet이 **GPU 하나를 함께** 쓰기 때문이다. 두 PC로 나누면 PC B의 GPU는 UNet 몫만큼만 올라간다.
- 공식 과정의 `ros2 launch isaac_ros_jetson_stats jtop.launch.py` 자리다.

무엇을 보내는지 보기 — 🅱️ PC B · **컨테이너** 터미널:
```bash
ros2 topic echo --once /diagnostics
```
- `--once`: 메시지 하나만 보고 끝낸다.
- 메시지 형식: 표준 **`diagnostic_msgs/DiagnosticArray`** = [이름, 상태(level), 메시지, 키-값 목록]
- `level`: 0 = OK, 1 = WARN, 2 = ERROR, 3 = STALE. 출력의 `level: "\x01"`은 **WARN**이다. 이 노드는 GPU 사용률이 **90%를 넘으면 경고**로 보내게 만들어졌다.
- **왜 표준 형식을 쓰나?** ROS 2의 **모든 진단 도구**(rqt, 집계기, 로봇 상태 모니터)가 이 형식을 읽는다. 표준을 따르면 도구를 새로 만들 필요가 없다.

### 5-5. rqt로 보기
**자원 보기** — 🅱️ PC B · **컨테이너** 터미널 (또는 같은 DOMAIN_ID인 PC A):
```bash
ros2 run rqt_runtime_monitor rqt_runtime_monitor
```
- 진단 노드 이름 `gpu_diag: NVIDIA GeForce RTX 5060 Ti` 아래 **GPU·CPU 값이 1초마다** 바뀐다.
- 공식 과정: `rqt` → Plugins > Robot Tools > **Diagnostics Viewer** (Jetson은 "jtop" 항목)
- **왜 `rqt_robot_monitor`가 아니라 Runtime Monitor?** `rqt_robot_monitor`는 `/diagnostics_agg`(여러 진단을 모아 정리하는 **집계기**의 출력)를 읽는다. 이 수업에는 집계기가 없어서 비어 보인다. Runtime Monitor는 `/diagnostics`를 직접 읽는다.

**결과 영상 보기** — 🅱️ PC B · **컨테이너** 터미널:
```bash
ros2 run rqt_image_view rqt_image_view /unet/colored_segmentation_mask
```
- 6-4와 같은 화면(사람이 빨갛게). PC A의 Isaac Sim에서 사람(Worker)을 옮기면 마스크가 따라 바뀌고, Stop하면 멈춘다.
- **이게 왜 HIL 성공의 증거인가?** 사람을 옮긴 곳은 **PC A**이고, 마스크를 계산한 곳은 **PC B**다. 두 컴퓨터 사이를 데이터가 **실시간으로 오갔다**는 뜻이다.

## 6. 처리 속도 재기 · 자원 줄여 보기 (오늘의 핵심 실험)
### 6-1. 처리 속도 재기
🅱️ PC B · **컨테이너** 터미널:
```bash
timeout 15 ros2 topic hz /unet/colored_segmentation_mask
```
- `ros2 topic hz`: 이 토픽이 **초당 몇 번** 오는지 (= 인식이 초당 몇 장 처리되나)
- `timeout 15`: 15초 뒤 자동으로 멈춘다 (Ctrl+C 안 눌러도 됨)
- **왜 Hz를 재나?** "카메라 속도를 따라가나?"의 직접적인 숫자다. 예: 인식 10 Hz = 0.1초마다 한 번씩 세상을 새로 본다.

### 6-2. CPU를 0.5코어로 줄이기 (저사양 로봇 컴퓨터 흉내)
🅰️ PC A에서 **SSH로 PC B에 접속한 터미널** (= 실제로는 🅱️ PC B 호스트에서 실행됨):
```bash
docker update --cpus 0.5 isaac_ros_dev_container
```
- `docker update`: **이미 떠 있는** 컨테이너의 설정을 바꾼다 (다시 시작할 필요 없음)
- `--cpus 0.5`: CPU를 **0.5코어**만 쓰게 제한 (`NanoCpus 500000000` = 0.5 × 10⁹)
- `isaac_ros_dev_container`: `isaac-ros activate`가 만든 컨테이너 이름
- **왜 이런 실험을?** PC B는 Jetson보다 훨씬 강하다(2절). CPU를 줄여 "**약한 로봇 컴퓨터라면 어떻게 될까?**"를 간단히 흉내 낸다.

끝나면 원래대로 — 🅱️ PC B 호스트 (또는 SSH 터미널):
```bash
docker update --cpus 16 isaac_ros_dev_container
```
- ⚠️ `--cpus 0`은 제한을 **풀지 못한다.** 원래 코어 수(예: 16)를 직접 준다. (내 PC 코어 수 확인: `nproc`)

### 6-3. 결과와 해석 (수업 측정값)
| 컨테이너 CPU | UNet 출력 | 진단 노드 CPU 사용률 |
|---|---|---|
| 제한 없음 (16코어) | 10.5 ~ 13.3 Hz | 3% |
| 2코어 | 10.8 Hz | 26% |
| 1코어 | 10.6 Hz | 52% |
| 0.5코어 | 9.2 ~ 11.8 Hz | 89 ~ 101% |
| **0.25코어** | **약 2 Hz** | 100% |

**이 표에서 배울 것 (왜 이런 결과가 나오나)**
1. **CPU를 0.5코어까지 줄여도 처리 속도가 거의 그대로다.**
   - Isaac ROS는 영상을 **GPU 메모리에 둔 채(NITROS)** GPU에서 계산(**TensorRT**)한다. CPU는 거의 쓰지 않는다 → [[02_Isaac-ROS-and-Acceleration]]
   - 일반적인 파이썬·CPU 방식이었다면 코어를 줄이는 순간 크게 느려졌을 것이다.
2. **0.25코어에서야 무너진다** (약 2 Hz). 데이터를 받고 넘기는 최소한의 CPU 일조차 못 하게 된 것이다.
3. **진짜 병목(bottleneck)은 GPU다.** 한 PC로 하면 Isaac Sim과 UNet이 GPU를 나눠 써서 98%까지 찬다.
   - 그래서 HIL은 인식을 **다른 장치의 GPU로 옮겨** "그 장치에서 몇 Hz가 나오나"를 잰다.
   - 두 PC로 하면 PC B의 GPU 사용률이 **UNet만큼만** 오르는 것을 Runtime Monitor로 확인할 수 있다.
4. ⚠️ **재는 도구도 같은 제한을 받는다.** `ros2 topic hz`도 컨테이너 안에서 돌면 같은 CPU 제한을 받아 느려진다. 숫자는 ±2 Hz 정도 흔들린다.

> 💡 "병목"이란? 병의 목처럼 **가장 좁은 곳**이 전체 속도를 정한다. CPU를 아무리 줄여도 속도가 그대로라면, CPU는 병목이 아니라는 증거다.

## 7. HIL 정리 (공식 L4 마무리)
- **HIL 구성**: PC A(시뮬레이터)가 센서를 흉내 내고, 인식은 PC B(로봇 컴퓨터)에서 돌고, 둘은 **ROS 2로 통신**한다.
- **자원 확인**: `jtop` / 진단 노드 → `/diagnostics` → rqt. 처리 속도: `ros2 topic hz`
- **기억할 질문 세 개**: ① 메모리에 올라가나? ② 카메라 속도를 따라가나(Hz)? ③ 네트워크 지연은 얼마인가?

---

# Part 2. 합성 데이터 생성(SDG)과 YOLO 미세조정 (7-3, 7-4, 7-5)

## 8. 왜 오후에는 "데이터 만들기"를 하나 — 이유를 하나씩
### 8-1. 로봇이 '보는' 일 = 인식(perception) 모델
- **인식 모델** = 카메라·라이다 같은 센서 데이터에서 **의미를 뽑는 신경망**
  - **물체 탐지**(detection): 어디에 무엇이 있나 (상자)
  - **분할**(segmentation): 어느 픽셀이 무엇인가 (6일차 PeopleSemSegNet)
  - **자세 추정**(pose estimation): 물체가 어떤 방향으로 놓였나
- 6일차에는 NVIDIA가 **이미 만들어 둔** 사람 분할 모델을 가져다 썼다.
- 오늘의 과제: 창고의 **팔레트잭**(pallet jack, 손수레형 지게차)을 찾는 **탐지 모델**을 **우리가 만든다.**
- **왜 우리가 만들어야 하나?** "팔레트잭 탐지기"는 기성품이 없다. 로봇이 할 일(내 창고, 내 물건)에 맞는 모델은 **직접 만들어야** 하는 경우가 대부분이다.

### 8-2. 처음부터 말고 미세조정(fine-tuning)
- 처음부터 학습하면 수십만~수백만 장과 긴 시간이 필요하다.
- 대신 **이미 많은 그림으로 학습된 모델**(예: 일반 물체 80종을 아는 YOLO)을 가져와 **내 과제(팔레트잭)에 맞게 조금 더 학습**한다 = **미세조정**
- **왜 이게 되나?** 이미 학습된 모델은 "모서리, 바퀴, 금속 질감" 같은 **기본 특징을 이미 안다.** 팔레트잭에 맞게 마지막 부분만 조정하면 되므로 **데이터·시간이 훨씬 적게** 든다.
- 비유: 영어를 이미 아는 사람에게 의학 용어만 가르치는 것 vs 아기에게 영어부터 가르치는 것

### 8-3. 그래도 데이터가 문제다
- 미세조정에도 **수천 장의 레이블 붙은 그림**이 필요하다. 레이블 = 그림마다 팔레트잭 위치에 **상자를 그린 정답**
- 실제 창고에서 사진을 찍고 사람이 상자를 그리면:
  - 💸 **비싸고 느리다** (사진 1장에 상자 그리기 수십 초 × 수천 장)
  - 😵 **사람이 실수**한다 (가려진 물체를 놓침, 상자를 대충 그림)
  - 🌙 **드문 상황은 모으기 어렵다** (아주 어두운 조명, 반쯤 가려진 팔레트잭, 특이한 색)
- → 그래서 **시뮬레이터로 그림과 정답을 함께 만든다** = SDG

## 9. 합성 데이터 생성 (SDG, Synthetic Data Generation) — 7-3
- **SDG** = 시뮬레이터로 장면을 만들고 렌더링해서 **학습용 그림을 만드는 것**
- **핵심 아이디어**: 시뮬레이터는 물체가 **어디 있는지 이미 안다** → 레이블(정답)이 **자동으로, 정확하게** 나온다.
  - 2D/3D 상자, 분할 마스크, 깊이 등을 동시에
- **장점**
| 장점 | 설명 |
|---|---|
| 비용·시간 절약 | 수천 장을 몇 분 만에 |
| 원하는 만큼, 원하는 상황을 | 어두운 조명, 가려짐, 특이한 색도 마음대로 |
| 사람 실수 없는 레이블 | 반쯤 가려진 물체도 정확히 상자 |
| 위험하거나 드문 장면 | 사고 직전 상황, 고장 난 조명 등 |
- Isaac Sim은 **RTX 렌더링**(사실적인 빛·그림자) + **SimReady 에셋**(물리·재질·의미 정보가 붙은 USD 모델)으로 **사실적인** 그림을 만든다.

## 10. 도메인 랜덤화 (Domain Randomization) — 7-3
- **정의**: 장면의 조건을 **계속 무작위로 바꿔서**, 모델이 **본질적인 특징만** 배우게 하는 것
- **왜 필요한가?** 매번 같은 배경·같은 색으로만 학습하면 모델이 "**회색 바닥 위에 있는 빨간 물체 = 팔레트잭**"처럼 **엉뚱한 지름길을 외운다(과적합).** 실제 창고 바닥이 다른 색이면 못 찾는다.
- 공식 과정의 네 가지 랜덤화:
| 무엇을 | 예 |
|---|---|
| 물체 | 자세(방향), 크기, 질감, 색 |
| 조명 | 세기, 시간대, 채도(색 조명) |
| 배경 | 그림, 질감 |
| 질감과 색 | 바닥·벽 재질 |
- 예: 컵 하나를 찾게 하려면 색·질감·자세·조명이 다른 수천 장이 필요하다.
- **12일차 Sim-to-Real과의 관계**: 같은 생각이다. 거기서는 **물리 값(질량, 마찰)**을 바꾸고, 여기서는 **보이는 것(색, 조명)**을 바꾼다 → [[Domain-Randomization]]

## 11. Replicator — 합성 데이터 생성 전용 도구 (7-3)
Isaac Sim 안의 **파이썬으로 조종하는** SDG 플러그인이다 (코드 이름 `omni.replicator.core`).
```
 ① 장면·물체 준비 ──▶ ② 도메인 랜덤화 (매 프레임 조명·배경·위치·색 변경)
                    ──▶ ③ 가상 촬영 (렌더링 + 정답 자동 생성: 상자, 마스크…)
                    ──▶ ④ 저장 (KITTI, COCO 같은 학습용 형식)
```

### 시뮬레이션과 현실의 차이 (domain gap)
- 합성 데이터로만 배운 모델은 **실제 사진에서 성능이 떨어질 수 있다** = **도메인 차이(domain gap)**
| 차이 종류 | 뜻 | 줄이는 방법 |
|---|---|---|
| **외관 차이** | 그림이 "CG 같다" (빛, 질감, 노이즈) | 더 사실적인 렌더링 |
| **내용 차이** | 현실에는 있는데 시뮬레이션에 없는 물체·상황 | 더 다양한 장면 |
| — | — | **도메인 랜덤화는 둘 다 줄인다** |
- 7-5에서 **실제 창고 사진(LOCO)**으로 확인한다.

## 12. [실습 7-4] Replicator로 팔레트잭 데이터셋 만들기
### 12-1. 왜 공식 스크립트를 그대로 안 쓰나
| | 공식 과정 | 이 수업 |
|---|---|---|
| 스크립트 | NVIDIA-AI-IOT/synthetic_data_generation_training_workflow의 `standalone_palletjack_sdg.py` (Isaac Sim 4.2·4.5용) | `~/nvidia_dli/day07/labs/sdg_palletjack.py` (같은 생각을 Isaac Sim **5.1**용으로 짧게 다시 씀) |
| 실행 | `local/generate_data.sh` | `~/nvidia_dli/isaacsim/python.sh sdg_palletjack.py ...` |
| 양 | 5000장 (A6000 GPU 약 1시간) | **600장 (약 2분)** |
| 레이블 | KITTI | KITTI (7-5에서 YOLO 형식으로 변환) |
- **이유 1 — 이름이 바뀌었다**: 4.x의 `omni.isaac.kit`, `omni.isaac.core.utils.*`가 5.1에서는 `isaacsim`, `isaacsim.core.utils.*`, `isaacsim.storage.native`로 바뀌었다.
- **이유 2 — 버그**: `--headless` 옵션이 `type=bool`로 되어 있어 `--headless False`를 줘도 켜진다 (파이썬의 `bool("False")`는 `True`).
- **이유 3 — 읽기 쉽게**: 구조를 이해하기 쉽도록 다시 썼다.
- 공식 저장소는 비교·참고용으로 받아 둔다. 그 안의 `images/loco_palletjacks/`에 **실제 창고 사진 42장**이 있다 (7-5에서 사용).

🅰️ 호스트 터미널 (참고용으로 받기):
```bash
git clone https://github.com/NVIDIA-AI-IOT/synthetic_data_generation_training_workflow.git
```

### 12-2. 스크립트 ① 장면과 물체
```python
omni.usd.get_context().open_stage(ROOT + "/Isaac/Environments/Simple_Warehouse/warehouse.usd")
jacks = rep.create.group([rep.create.from_usd(p, semantics=[("class", "palletjack")], count=2) for p in PALLETJACKS])
props = rep.create.group([rep.create.from_usd(p, count=2) for p in DISTRACTORS]) if a.distractors == "warehouse" else None
cam = rep.create.camera(clipping_range=(0.1, 1000000))
```
| 줄 | 뜻 | 왜 |
|---|---|---|
| `open_stage(.../Simple_Warehouse/warehouse.usd)` | 창고 장면 열기 | 팔레트잭이 실제로 있을 법한 배경 |
| `rep.create.from_usd(p, ..., count=2)` | SimReady 팔레트잭 **3종 × 2대** 불러오기 | 여러 모양을 보여 줘야 "팔레트잭이라는 종류"를 배운다 |
| `semantics=[("class", "palletjack")]` | 이 물체에 **의미 레이블** "palletjack"을 붙인다 | 레이블 상자가 이 이름으로 자동 생성된다. **이 한 줄이 "정답 자동 생성"의 비밀** |
| `DISTRACTORS` (방해물) | 콘, 젖은 바닥 표지, 통, 상자, 손수레 등 **10종 × 2개**, 레이블 없음 | "**팔레트잭이 아닌 것**"도 배우게 한다. 없으면 모델이 "창고에 있는 금속 물건 = 다 팔레트잭"이라고 배울 수 있다 (공식: warehouse / additional / None 세 가지) |
| `rep.create.camera(clipping_range=...)` | 가상 카메라 | 사진을 찍을 눈 |

### 12-3. 스크립트 ② 프레임마다 랜덤화 (도메인 랜덤화가 일하는 곳)
```python
with rep.trigger.on_frame(num_frames=a.num_frames):
    with cam:
        rep.modify.pose(position=rep.distribution.uniform((-9.0, -11.0, 0.5), (7.0, 15.0, 4.0)), look_at=(0, 0, 0))
    with jacks:
        rep.modify.pose(position=rep.distribution.uniform((-6, -6, 0), (6, 12, 0)), rotation=rep.distribution.uniform((0, 0, 0), (0, 0, 360)), scale=0.01)
    with rep.get.prims(path_pattern="SteerAxles"):
        rep.randomizer.color(colors=rep.distribution.uniform((0, 0, 0), (1, 1, 1)))
    with rep.get.prims(path_pattern="RectLight"):
        rep.modify.attribute("color", rep.distribution.uniform((0.3, 0.3, 0.3), (1, 1, 1)))
        rep.modify.attribute("intensity", rep.distribution.uniform(3000.0, 25000.0))
        rep.modify.visibility(rep.distribution.choice([True, True, False]))
```
| 코드 | 매 프레임 바뀌는 것 | 왜 |
|---|---|---|
| `rep.trigger.on_frame(num_frames=...)` | 이 블록 안의 랜덤화가 **매 프레임 새로** 뽑힌다 | 600장이 모두 다른 장면이 되도록 |
| 카메라 `position=uniform(...)`, `look_at=(0,0,0)` | 카메라 위치 (창고 안), 창고 가운데를 봄 | 로봇이 어느 위치·높이에서 봐도 찾도록 |
| 팔레트잭 `position`, `rotation` 0~360° | 자리와 방향 | 앞·옆·뒤 어느 방향이든 |
| `scale=0.01` | 크기를 0.01배 | 팔레트잭 에셋이 **cm 단위**로 만들어져 있어서 m로 맞추기 위해 (1 cm = 0.01 m) |
| `SteerAxles` 색 | 팔레트잭 몸통 색 | 색에 속지 않게 (빨간 것만 팔레트잭이라고 외우지 않게) |
| `RectLight` 색·세기·켜짐 | 천장 조명 | 밝은 장면, 어두운 장면, 색 조명 모두 |
| `choice([True, True, False])` | 조명 3개 중 2개 꼴로 켜기 | 일부를 꺼서 밝기를 다양하게 |
→ 7-3의 네 가지(물체·조명·배경·색)가 코드로 된 모습이다. 공식 스크립트는 여기에 바닥·벽 질감 랜덤화도 넣는다 (해 볼 것).

> ⚠️ **조명 값은 직접 맞춰 보는 것** (수업에서 겪은 일): 처음에 조명을 대부분 켜고 세기를 20000~200000으로 했더니 **그림이 하얗게 날아갔다.** 공식 스크립트는 조명을 7개 중 1개꼴로만 켠다. 이 수업은 **3000~25000 · 3개 중 2개 켜기**로 바꿔 밝은 장면·어두운 장면·색 조명이 고루 나오게 했다.
> → **랜덤화 범위는 결과 그림을 보면서 정하는 것**이다. 너무 넓으면 쓸모없는 그림(새하얗거나 새까만)이 생기고, 너무 좁으면 랜덤화 효과가 없다.

### 12-4. 스크립트 ③ 기록
```python
writer = rep.WriterRegistry.get("KittiWriter")
writer.initialize(output_dir=a.out, omit_semantic_type=True)
writer.attach(rep.create.render_product(cam, (a.width, a.height)))
rep.orchestrator.run_until_complete(num_frames=a.num_frames)
```
| 줄 | 뜻 |
|---|---|
| `KittiWriter` | 2D 상자 레이블을 **KITTI 형식** 텍스트로 저장하는 기록기 |
| `render_product(cam, (960, 544))` | 이 카메라를 **960 × 544**로 렌더링한 결과물 |
| `writer.attach(...)` | 그 결과물을 기록기에 연결 |
| `run_until_complete(num_frames=...)` | 정해진 프레임 수만큼 랜덤화 → 촬영 → 저장을 반복 |

### 12-5. 실행 — 방해물 있는 창고 500장 + 없는 창고 100장
🅰️ PC A · 호스트 터미널:
```bash
cd ~/nvidia_dli/day07/labs
```
```bash
~/nvidia_dli/isaacsim/python.sh sdg_palletjack.py --num_frames 500 --distractors warehouse --out ~/nvidia_dli/work/day07/sdg/v2_warehouse
```
```bash
~/nvidia_dli/isaacsim/python.sh sdg_palletjack.py --num_frames 100 --distractors none --seed 1 --out ~/nvidia_dli/work/day07/sdg/v2_no_distractors
```
| 조각 | 뜻 | 왜 |
|---|---|---|
| `~/nvidia_dli/isaacsim/python.sh` | **Isaac Sim에 들어 있는 파이썬**으로 실행 | Replicator 등 Isaac Sim 라이브러리는 이 파이썬에서만 불러올 수 있다 |
| `--num_frames 500` | 500장 생성 | — |
| `--distractors warehouse` / `none` | 방해물 넣기 / 빼기 | **두 데이터셋을 비교**하려고 (7-5) |
| `--seed 1` | 무작위 시작값 | 같은 seed면 **같은 랜덤 결과**가 다시 나온다 (재현). 첫 데이터셋과 다른 장면이 나오게 다른 값 |
| `--out ...` | 저장 폴더 | — |
| (선택) `--headless` | 창 없이 실행 | 조금 더 빠름 |
- 강사 PC: 500장 **71초**, 100장 **28초** (Isaac Sim 시작 시간 포함). 처음에는 에셋을 인터넷에서 받느라 더 걸린다.
- "**Force Quit / Wait**" 창이 뜨면 **Wait** (무거운 작업 중이라 응답이 늦을 뿐이다).
- 생성 중에는 화면이 **빠르게 바뀐다** — 도메인 랜덤화가 일하는 모습이다. 끝나면 창이 저절로 닫힌다.

### 12-6. 결과
**폴더** (`.../v2_warehouse/Camera/` 아래):
| 폴더 | 내용 |
|---|---|
| `rgb/N.png` | 학습에 쓸 **그림** |
| `object_detection/N.txt` | **KITTI 레이블** (그림마다 한 파일) |
| `semantic_segmentation/`, `instance_segmentation/`, `depth/` | KittiWriter가 함께 저장 (오늘은 안 씀. 분할·깊이 모델을 학습할 때 쓸 수 있다) |

**KITTI 레이블 한 줄 읽기**:
```text
palletjack 0.00 0 0.00 776 325 959 396 0.00 0.00 0.00 0.00 0.00 0.00 0.00
```
| 위치 | 값 | 뜻 |
|---|---|---|
| 1 | `palletjack` | 클래스 |
| 2 | `0.00` | 잘림(truncated): 화면 밖으로 잘린 정도 |
| 3 | `0` | 가림(occluded) 정도 |
| 4 | `0.00` | 관측 각도 |
| **5~8** | **`776 325 959 396`** | **상자: 왼쪽 위 (x1, y1) = (776, 325), 오른쪽 아래 (x2, y2) = (959, 396)** 픽셀 |
| 9~15 | `0.00 ...` | 3D 정보 (크기, 위치, 회전. 오늘은 안 씀) |
- 오늘 쓰는 것은 **클래스와 상자 숫자 4개**뿐이다.
- 창고 에셋에 원래 붙어 있던 레이블(`floor`, `wall`, `pillar` …)도 함께 나온다 → 7-5의 변환 스크립트가 `palletjack`만 남긴다 (공식 스크립트는 생성할 때 지움).

**통계**: 600장에 팔레트잭 상자 **1774개**, 팔레트잭이 안 찍힌 그림 **38장**.
- 가려져 **일부만 보이는 팔레트잭에도 상자가 있다** — 사람이라면 놓치기 쉬운 것까지 시뮬레이터는 정확히 안다. 이것이 SDG의 큰 장점이다.

### 12-7. 해 볼 것
- 공식 스크립트처럼 **바닥·벽 재질 랜덤화** 넣기 (`rep.create.material_omnipbr` + `rep.randomizer.materials`, 공식 스크립트 323~343줄)
- `--distractors none` 100장만으로 학습하면 실제 사진에서 어떻게 될까? → 7-5에서 비교

## 13. [실습 7-5] YOLO 미세조정 · 실제 사진으로 검증
### 13-1. 왜 공식(TAO) 대신 YOLO인가
| | 공식 과정 | 이 수업 |
|---|---|---|
| 모델 | DetectNet_v2 (ResNet18) | **YOLO11n** (Ultralytics) |
| 도구 | NVIDIA TAO Toolkit (Docker, TensorFlow 1) · `local_train.ipynb` | 파이썬 패키지 **`ultralytics`** (PyTorch) |
| 데이터 형식 | KITTI → TFRecords | KITTI → **YOLO txt** |
| 학습 시간 | 5000장 · A6000 약 1시간 | 600장 · 40 epoch · **86초** |
| 실제 사진 검증 | LOCO 팔레트잭 사진 | 같음 (공식 저장소의 42장) |
- **이유**: TAO 컨테이너는 크고, **RTX 50 시리즈 GPU 지원이 확인되지 않았다.** 같은 일을 파이썬 몇 줄로 하는 YOLO로 바꿨다.
- **흐름은 공식과 같다**: 미세조정 → mAP 검증 → 실제 사진 시험

### 13-2. 준비 (한 번) — YOLO 전용 가상환경
🅰️ PC A · 호스트 터미널 (한 줄씩):
```bash
cd ~/nvidia_dli
```
```bash
python3 -m venv venv_yolo
```
```bash
source ~/nvidia_dli/venv_yolo/bin/activate
```
```bash
pip install ultralytics
```
```bash
python -c "import torch, ultralytics; print(torch.__version__, torch.cuda.is_available(), ultralytics.__version__)"
```
- 기대 출력 (수업): PyTorch 2.15 (CUDA 13.2) · ultralytics 8.4.192 · `True` (GPU 사용 가능). 폴더 크기 약 **5.9 GB**
- **왜 가상환경(venv)을 따로?** Isaac Sim은 자기 안에 **PyTorch 2.7**을 갖고 있다. 같은 곳에 다른 버전을 깔면 서로 망가진다. 프로젝트마다 **독립된 상자**를 만든다 (Ubuntu 24.04는 시스템 파이썬에 직접 `pip install`도 막는다 → PEP 668).
- `source .../activate` 후에는 프롬프트 앞에 `(venv_yolo)`가 붙는다. **새 터미널을 열 때마다 다시 activate** 해야 한다.
- `torch.cuda.is_available()`이 `False`면 GPU를 못 쓰는 것이다 → 학습이 매우 느려진다.

### 13-3. KITTI → YOLO 형식 변환
🅰️ PC A · 호스트 터미널 (`(venv_yolo)` 켠 상태):
```bash
cd ~/nvidia_dli/work/day07
```
```bash
source ~/nvidia_dli/venv_yolo/bin/activate
```
```bash
python ~/nvidia_dli/day07/labs/kitti_to_yolo.py sdg/v2_warehouse sdg/v2_no_distractors --out yolo_all
```
```bash
python ~/nvidia_dli/day07/labs/kitti_to_yolo.py sdg/v2_no_distractors --out yolo_plain
```
**왜 변환하나?** 도구마다 원하는 레이블 형식이 다르다. KITTI는 **픽셀 좌표 상자(x1, y1, x2, y2)**, YOLO는 **중심과 크기를 그림 크기로 나눈 0~1 값**이다.
```
 YOLO 레이블 한 줄 = 클래스번호  x중심  y중심  너비  높이     (모두 그림 크기로 나눈 0~1)
```
**손으로 바꿔 보기** (위 KITTI 예, 그림 960 × 544):
| 값 | 계산 | 결과 |
|---|---|---|
| x중심 | (776 + 959) / 2 / 960 | **0.9036** |
| y중심 | (325 + 396) / 2 / 544 | **0.6627** |
| 너비 | (959 − 776) / 960 | **0.1906** |
| 높이 | (396 − 325) / 544 | **0.1305** |
→ `0 0.9036 0.6627 0.1906 0.1305` (클래스 0 = palletjack)
- **왜 0~1로 나누나?** 그림 크기가 달라도(640, 960…) 같은 레이블을 쓸 수 있다. 학습 때 YOLO가 그림 크기를 바꿔도 상자가 따라간다.
- 변환 스크립트가 추가로 하는 일:
  - `palletjack`만 남김 (클래스 0). `floor`, `wall` 등은 버림
  - **10%를 검증용(val)으로 떼어 둠** → 왜? 학습에 안 쓴 그림으로 시험해야 "외웠는지, 이해했는지"를 안다
  - 그림은 복사하지 않고 **링크** (디스크 절약)
- `yolo_plain` = 방해물 없는 100장만 → **비교용** (12일차처럼 **하나만 바꿔서** 비교해야 원인을 알 수 있다)

### 13-4. 학습
🅰️ PC A · 호스트 터미널 (`(venv_yolo)`):
```bash
~/nvidia_dli/venv_yolo/bin/yolo detect train model=yolo11n.pt data=yolo_all/data.yaml epochs=40 imgsz=640 batch=16 project=$PWD/runs name=all
```
```bash
~/nvidia_dli/venv_yolo/bin/yolo detect train model=yolo11n.pt data=yolo_plain/data.yaml epochs=40 imgsz=640 batch=16 project=$PWD/runs name=plain
```
| 조각 | 뜻 | 왜 |
|---|---|---|
| `yolo detect train` | 탐지 모델 학습 | — |
| `model=yolo11n.pt` | **COCO(물체 80종)로 미리 학습된 가장 작은 YOLO** (약 5 MB, 처음 실행 때 자동으로 받음) | 이걸 **팔레트잭 한 종으로 미세조정**한다 (8-2) |
| `data=yolo_all/data.yaml` | 데이터셋 설명 파일 (그림 폴더, 검증 폴더, 클래스 이름) | — |
| `epochs=40` | 전체 데이터를 **40번 반복**해서 학습 | 적으면 덜 배우고, 너무 많으면 외워 버린다(과적합) |
| `imgsz=640` | 그림을 640 크기로 맞춰 학습 | 작을수록 빠르고, 클수록 작은 물체를 잘 본다 |
| `batch=16` | 한 번에 16장씩 GPU에 넣음 | GPU 메모리가 모자라면 줄인다 |
| `project=$PWD/runs name=all` | 결과를 `./runs/all/`에 저장 | ⚠️ **절대 경로**(`$PWD`)로 줘야 한다. ultralytics 8.4는 상대 경로를 주면 `runs/detect/runs/...`처럼 한 단계 더 깊이 저장한다 (강사 PC에서 확인) |
- 강사 PC: 600장 **86초**, 100장 **28초**. 결과 모델: `runs/all/weights/best.pt` (검증 점수가 가장 좋았던 순간의 가중치)

### 13-5. 검증 — 합성 검증셋으로 점수 매기기 (mAP)
🅰️ PC A · 호스트 터미널:
```bash
~/nvidia_dli/venv_yolo/bin/yolo detect val model=runs/plain/weights/best.pt data=yolo_all/data.yaml
```
```bash
~/nvidia_dli/venv_yolo/bin/yolo detect val model=runs/all/weights/best.pt data=yolo_all/data.yaml
```
- **왜 둘 다 `yolo_all`의 검증셋으로?** 같은 시험지로 봐야 공정하게 비교된다 (방해물 있는 장면 포함).

| 학습 데이터 | 정밀도 P | 재현율 R | mAP50 | mAP50-95 |
|---|---|---|---|---|
| 방해물 없는 100장 | 0.75 | 0.54 | 0.66 | 0.48 |
| **전체 600장** | **0.92** | **0.86** | **0.93** | **0.83** |

**점수 읽는 법**
| 지표 | 뜻 | 쉬운 말 |
|---|---|---|
| **정밀도 (Precision, P)** | 맞힌 것 / 모델이 "팔레트잭"이라고 한 것 전부 | "찾았다고 한 것 중 **진짜**는 몇 %?" (헛것을 잡으면 낮아짐) |
| **재현율 (Recall, R)** | 맞힌 것 / 실제 팔레트잭 전부 | "진짜 중에 **몇 %를 찾았나**?" (놓치면 낮아짐) |
| **IoU** | 예측 상자와 정답 상자의 겹친 넓이 / 합친 넓이 | 상자가 얼마나 정확히 겹치나 |
| **mAP50** | IoU 50% 이상 겹치면 맞은 것으로 쳤을 때의 평균 정밀도 | 물체 탐지의 **대표 점수** |
| **mAP50-95** | IoU 기준을 50%~95%로 바꿔 가며 평균 | 상자 위치까지 **정확해야** 높음 (더 엄격) |
- 공식 과정의 예시 모델은 mAP 78%.
- **해석**: 100장 모델은 **방해물을 본 적이 없어서** 많이 놓치고(재현율 0.54) 헷갈린다. → **데이터의 양과 다양성**(방해물)이 성능을 크게 바꾼다.

### 13-6. 시험 — 실제 창고 사진 (LOCO)
🅰️ PC A · 호스트 터미널:
```bash
~/nvidia_dli/venv_yolo/bin/yolo detect predict model=runs/all/weights/best.pt source=~/nvidia_dli/day07/sdg_workflow/images/loco_palletjacks conf=0.4 project=$PWD/runs name=loco_all
```
| 조각 | 뜻 |
|---|---|
| `yolo detect predict` | 학습된 모델로 **새 그림에서 찾기** (추론) |
| `source=.../loco_palletjacks` | 실제 창고 사진 42장 폴더 |
| `conf=0.4` | 확신도 40% 이상인 것만 상자로 표시 |
| 결과 | `runs/loco_all/`에 상자가 그려진 그림 |

- **LOCO** = 실제 물류 창고에서 찍은 공개 데이터셋. 공식 저장소에 팔레트잭 사진 42장이 있다.
- **이 시험이 왜 중요한가?** 모델은 **실제 사진을 한 장도 보지 않고** 합성 그림만으로 학습했다. 그래도 실제 사진에서 찾는다면 → **SDG가 통한다**는 증거다.

| 학습 데이터 | 42장 중 무언가를 찾은 사진 | 찾은 상자 |
|---|---|---|
| 방해물 없는 100장 | 19장 | 33개 |
| 전체 600장 | 42장 | 111개 |
- 600장 모델은 실제 팔레트잭을 찾는다 (확신도 예: 0.82, 0.60). 100장 모델은 같은 사진에서 놓치거나 엉뚱한 곳을 잡는다.
- ⚠️ **하지만 600장 모델도 오탐(false positive)이 있다**: 랩으로 싼 짐 더미, 선반을 팔레트잭으로 잡는다.
  - 왜? 합성 장면에 **그런 물체가 없었기 때문** = **내용 차이** (11절)
  - 그래서 "**상자를 많이 찾았다 = 좋다**"가 아니다. 111개 중 일부는 틀린 상자다.
- LOCO 사진에는 이 저장소에 **정답 상자가 없어서** mAP를 계산할 수 없다 → 눈으로 확인한다 (공식 과정도 실제 사진은 시각 확인).

### 13-7. 더 좋게 하려면 (공식 L5)
> 🧪 공식 과정의 5000장을 직접 해 보는 순서: [2026-12-02_Day07-SDG-5000/README.md](2026-12-02_Day07-SDG-5000/README.md)

| 방법 | 왜 효과가 있나 |
|---|---|
| 데이터를 더 많이, 도메인 랜덤화를 더 강하게 (조명·질감·방해물 종류) | 더 다양한 상황을 본다 |
| **랩 씌운 팔레트, 선반 짐을 방해물로 추가** | 오늘 생긴 오탐의 원인(내용 차이)을 직접 막는다 |
| 다른 모델 구조 | 더 큰 모델은 더 정확하지만 느리다 (HIL에서 속도 확인 필요!) |
| 실제 사진을 조금 섞기 | 외관 차이를 줄인다 |
| "생성 → 학습 → 평가"를 반복 | 약점을 찾아 데이터를 고치는 고리 |

**로봇에 넣기 (배치, deployment)**:
- 공식 과정은 TAO 모델을 **Jetson의 Isaac ROS·DeepStream**으로 옮긴다.
- YOLO도 같은 길을 간다: `yolo export format=onnx` → **TensorRT** 엔진 → Isaac ROS → 6일차처럼 SIL로 시험 → 오늘 오전처럼 HIL로 속도 확인
```
 SDG (오늘 오후) → 학습 → ONNX → TensorRT 엔진 → Isaac ROS 노드 → SIL (6일차) → HIL (오늘 오전) → 실제 로봇
```
→ **7일차 오전과 오후가 이렇게 하나의 고리로 이어진다.**

---

# Part 3. 7일차 마무리 (7-6) — 오늘 배운 것 · 공식 과정과 다르게 한 것

> 7-6은 하루를 정리하는 짧은 자료다. 여기서는 그 내용을 하나씩 풀어서, **"무엇을 배웠고, 공식 과정과 무엇이 왜 달랐으며, 그 차이가 결과 해석에 어떤 영향을 주는지"**를 적었다.

## 14. 오늘 배운 것 — 핵심 4줄을 풀어서
### 14-1. HIL: 센서는 PC A가 만들고, 인식은 PC B의 GPU가 한다
> 7-6 원문 요지: 시뮬레이터(PC A)가 센서를 만들고, 인식은 로봇 컴퓨터(PC B)의 GPU에서. 유선 · 같은 `ROS_DOMAIN_ID`로 연결, `/diagnostics`로 자원을 보고 `ros2 topic hz`로 처리 속도를 잰다.

| 요소 | 무엇 | 왜 | 본문 |
|---|---|---|---|
| PC A = 센서 | Isaac Sim이 카메라 영상을 ROS 2 토픽으로 발행 | 실제 로봇·카메라 없이도 **같은 형식의 데이터**를 만들 수 있다 | 5-1 |
| PC B = 인식 | Isaac ROS UNet이 **PC B의 GPU**에서 사람 분할 | 실제 로봇에서는 인식이 **로봇 안의 컴퓨터(Jetson)**에서 돌기 때문 | 5-3 |
| 유선 연결 | 같은 공유기, 고정 IP | 영상이 커서(1장 약 6.9 MB) 무선으로는 끊기고 지연이 들쭉날쭉 | 3-1, 3-2 |
| 같은 `ROS_DOMAIN_ID` | 짝끼리 같은 번호 | ROS 2는 같은 번호끼리만 토픽이 보인다 | 3-6 |
| `/diagnostics` | GPU·CPU·온도를 ROS 표준 진단 메시지로 | 화면 없는 로봇 컴퓨터의 상태를 **다른 PC에서** 보려고 | 5-4, 5-5 |
| `ros2 topic hz` | 결과 토픽이 초당 몇 번 오나 | "카메라 속도를 따라가나?"를 숫자로 | 6-1 |

### 14-2. Isaac ROS는 GPU 위주 → 병목은 GPU → 그래서 장치를 나눠 시험한다
> 7-6 원문 요지: Isaac ROS 인식은 GPU 위주라 CPU를 0.5코어로 줄여도 거의 그대로 → 병목은 GPU, 그래서 장치를 분리해 시험.

생각의 순서로 풀면:
1. **관찰**: CPU를 16코어 → 0.5코어로 줄였는데 UNet 출력은 약 10~12 Hz로 거의 그대로였다 (0.25코어에서야 약 2 Hz).
2. **이유**: Isaac ROS는 영상을 GPU 메모리에 둔 채(NITROS) GPU에서 계산(TensorRT)한다. CPU는 "데이터를 넘겨주는 심부름" 정도만 한다.
3. **결론**: 이 인식 파이프라인의 속도를 정하는 것은 **GPU**다.
4. **그래서**: 성능을 제대로 알려면 **실제로 인식을 돌릴 장치의 GPU**에서 재야 한다. 개발 PC의 GPU(예: RTX 5060 Ti)와 Jetson의 GPU는 성능이 전혀 다르다. → 이것이 HIL로 **장치를 분리해 시험하는 이유**다.
5. **덤**: 한 PC에서 Isaac Sim과 인식을 같이 돌리면 GPU를 나눠 쓰느라(98%) 숫자가 왜곡된다. 나누면 각자의 몫이 분명해진다.

### 14-3. SDG: Replicator로 장면·랜덤화·기록을 파이썬 몇십 줄로, 레이블은 자동·정확
> 7-6 원문 요지: Replicator로 장면 · 랜덤화 · 기록을 Python 몇십 줄로. 레이블은 자동이고 정확함.

| 스크립트 부분 | 줄 수 감각 | 하는 일 | 본문 |
|---|---|---|---|
| ① 장면 | 몇 줄 | 창고 열기, 팔레트잭(레이블 있음)·방해물(레이블 없음)·카메라 만들기 | 12-2 |
| ② 랜덤화 | 십여 줄 | 매 프레임 카메라·팔레트잭 위치/방향, 색, 조명을 무작위로 | 12-3 |
| ③ 기록 | 몇 줄 | KittiWriter로 그림 + 레이블 저장 | 12-4 |
- **"자동"인 이유**: `semantics=[("class", "palletjack")]`로 물체에 이름표를 붙여 두면, 렌더링할 때 시뮬레이터가 그 물체의 픽셀 위치를 이미 알기 때문에 상자를 저절로 계산한다.
- **"정확"한 이유**: 사람이 눈으로 그리는 게 아니라 **3D 장면의 실제 위치**로 계산한다. 반쯤 가려진 팔레트잭도 놓치지 않는다 (600장에 상자 1774개).

### 14-4. 다양성이 성능을 만든다 — 그래도 "내용 차이"는 남는다
> 7-6 원문 요지: 도메인 랜덤화 · 방해물로 다양성을 넣은 600장 모델이 100장 모델보다 합성 검증(mAP50 0.93 vs 0.66) · 실제 사진 모두에서 좋음. 그래도 실제 사진의 오탐이 남음 = 내용 차이.

| 시험 | 100장 (방해물 없음) | 600장 (방해물 + 랜덤화) | 무엇을 말해 주나 |
|---|---|---|---|
| 합성 검증 mAP50 | 0.66 | **0.93** | 같은 종류의 그림에서 잘 찾나 |
| 합성 검증 재현율 | 0.54 | **0.86** | 진짜 팔레트잭을 놓치지 않나 |
| 실제 사진(LOCO 42장) | 19장에서만 반응 | **42장 모두**에서 반응 | 현실에서도 통하나 |
| 남은 문제 | — | 랩 씌운 짐·선반을 팔레트잭으로 잡음 | **내용 차이**: 합성 장면에 그런 물체가 없었음 |

⚠️ 이 비교를 읽을 때 주의할 점 (정직하게):
- 두 모델은 **양(100 vs 600)**과 **방해물 유무**가 **동시에** 다르다. 그래서 "방해물 덕분인지, 양 덕분인지"는 이 실험만으로 나눌 수 없다. 정확히 나누려면 "방해물 없는 600장"이나 "방해물 있는 100장"도 만들어 비교해야 한다 (하나만 바꾸는 원칙).
- 실제 사진은 **정답 상자가 없어서** mAP가 아니라 **눈으로** 본 결과다. "42장 모두 반응"에는 오탐도 섞여 있다.

## 15. 공식 과정과 다르게 한 것 — 무엇을, 왜, 그래서 무엇이 달라지나
| 항목 | 공식 과정 (NVIDIA DLI) | 이 과정 (PinkLAB) | 왜 바꿨나 | 결과를 읽을 때 주의 |
|---|---|---|---|---|
| **HIL 장치** | Jetson Orin Nano · JetPack 6.1 | 두 번째 PC의 Isaac ROS 4.0 컨테이너 (강사 PC는 한 대로 구조만 확인) | 강의장에 Jetson이 없음. 구조(연산 분리·네트워크·자원 확인)는 같게 만들 수 있음 | PC GPU가 Jetson보다 훨씬 강함 → 여기서 잰 Hz는 **Jetson에서의 Hz가 아니다** |
| **자원 확인** | `jtop` · Isaac ROS Jetson Stats | `gpu_diag_node.py`(pynvml) + rqt Runtime Monitor | `jtop`은 Jetson 전용. 일반 PC는 NVML로 GPU 값을 읽음 | 둘 다 결국 `/diagnostics` 표준 메시지 → **보는 방법은 같다** |
| **저사양 흉내** | (Jetson 자체가 저사양) | `docker update --cpus` | PC를 Jetson처럼 약하게 만들 쉬운 방법 | CPU만 줄였고 **GPU는 그대로** → GPU 위주인 Isaac ROS의 저사양 성능은 완전히 재현되지 않음 |
| **SDG 스크립트** | 공식 저장소 (Isaac Sim 4.x 이름) | `sdg_palletjack.py` (5.1용으로 다시 씀) | 5.1에서 모듈 이름이 바뀜 (`omni.isaac.*` → `isaacsim.*`), `--headless` 버그 | 생각(장면·랜덤화·기록)은 같음. 공식은 바닥·벽 재질 랜덤화가 더 있음 |
| **데이터 양** | 5000장 (A6000 약 1시간) | 600장 (약 2분) | 수업 시간 안에 끝내려고 | 데이터가 적어 점수가 공식보다 불안정할 수 있음 |
| **학습** | TAO DetectNet_v2 (ResNet18) | Ultralytics YOLO11n (86초) | TAO 컨테이너가 크고 RTX 50 지원 미확인 | 모델이 달라 **점수를 공식(mAP 78%)과 직접 비교하면 안 됨** (검증셋도 다름) |
| **비교 실험** | — | 방해물 없는 100장 vs 전체 600장 | "다양성이 왜 중요한가"를 눈으로 보려고 | 14-4의 주의점 (두 가지가 동시에 바뀜) |

### 15-1. 공식 과정 그대로 해 보고 싶다면 (Jetson이 있을 때, 참고)
공식 과정은 **Ubuntu 22.04 · ROS 2 Humble · Isaac ROS 3.2** 기준이다. 버전이 이 수업(24.04 · Jazzy · 4.0)과 다르니 섞지 않는다.

🅱️ Jetson · 터미널 — 자원 보기 도구 설치:
```bash
sudo pip3 install -U jetson-stats
```
🅱️ Jetson · 터미널 — 화면에서 바로 보기 (설치 후 재부팅이 필요할 수 있음):
```bash
jtop
```
🅱️ Jetson · Isaac ROS 컨테이너 (Humble) — Jetson 상태를 `/diagnostics`로 보내기:
```bash
ros2 launch isaac_ros_jetson_stats jtop.launch.py
```
→ 데스크톱에서 `rqt` → Plugins > Robot Tools > Diagnostics Viewer로 본다. 이 수업의 `gpu_diag_node.py` + Runtime Monitor와 **같은 역할**이다.

## 16. 실습 파일 (`day07_labs.zip`) — 무엇을, 어디서, 어떻게
압축을 `~/nvidia_dli/day07/labs/`에 푼다고 가정한다.

| 파일 | 쓰는 곳 | 하는 일 | 입력 → 출력 | 어떤 파이썬으로 실행 |
|---|---|---|---|---|
| `gpu_diag_node.py` | 7-2 · 🅱️ PC B | GPU·CPU 사용률, 온도를 읽어 `/diagnostics`로 발행 (GPU 90% 넘으면 WARN) | NVML 값 → `/diagnostics` 토픽 | **Isaac ROS 컨테이너**의 `python3` (pynvml·rclpy가 들어 있음) |
| `sdg_palletjack.py` | 7-4 · 🅰️ PC A | 창고 장면에 팔레트잭·방해물을 놓고 랜덤화하며 그림·레이블 생성 | 옵션(`--num_frames`, `--distractors`, `--seed`, `--out`) → `rgb/*.png` + `object_detection/*.txt`(KITTI) | **Isaac Sim의** `~/nvidia_dli/isaacsim/python.sh` |
| `kitti_to_yolo.py` | 7-5 · 🅰️ PC A | KITTI → YOLO 형식, `palletjack`만 남김, 10% 검증용 분리 | SDG 폴더(여러 개 가능) → `yolo_*/` + `data.yaml` | **`venv_yolo`** 가상환경의 `python` |

**왜 파일마다 다른 파이썬으로 실행하나?** (초보자가 가장 많이 헷갈리는 부분)
- 파이썬 코드는 필요한 **라이브러리가 깔린 파이썬**에서만 돈다.
  - `rclpy`(ROS 2)·`pynvml` → Isaac ROS 컨테이너 안에 있다
  - `omni.replicator.core`(Replicator) → Isaac Sim 안의 파이썬에만 있다
  - `ultralytics`·PyTorch 최신판 → 우리가 만든 `venv_yolo`에 있다
- 다른 파이썬으로 실행하면 `ModuleNotFoundError: No module named ...`가 난다. 이 에러가 보이면 **"파이썬을 잘못 골랐다"**부터 의심한다.

각 파일 실행 명령 다시 보기 (한 줄씩):

🅱️ PC B · **컨테이너** 터미널 (`gpu_diag_node.py`는 4-4에서 `~/nvidia_dli/isaac_ros-dev/`로 복사해 둔 상태):
```bash
python3 gpu_diag_node.py
```
🅰️ PC A · 호스트 터미널:
```bash
cd ~/nvidia_dli/day07/labs
```
```bash
~/nvidia_dli/isaacsim/python.sh sdg_palletjack.py --num_frames 500 --distractors warehouse --out ~/nvidia_dli/work/day07/sdg/v2_warehouse
```
🅰️ PC A · 호스트 터미널 (`venv_yolo` 켠 상태):
```bash
cd ~/nvidia_dli/work/day07
```
```bash
python ~/nvidia_dli/day07/labs/kitti_to_yolo.py sdg/v2_warehouse sdg/v2_no_distractors --out yolo_all
```

## 17. 다음 시간 (8일차) 미리 보기 — Kit App Streaming
> 📒 8일차 수업 정리: [2026-12-03_Day08-Kit-App-Streaming.md](2026-12-03_Day08-Kit-App-Streaming.md)

> 7-6 원문 요지: Omniverse Kit 앱을 브라우저로 스트리밍하는 디지털 트윈 앱 만들기 · 배포, 그리고 DLI 2 통합 리뷰.

- **Omniverse Kit**: Isaac Sim도 이 Kit 위에 만들어진 **앱 개발 틀**이다. 필요한 기능(확장, extension)만 골라 **나만의 앱**을 만들 수 있다.
- **스트리밍**: 무거운 3D 앱을 **GPU 서버에서 돌리고**, 사용자는 **웹 브라우저로 화면만** 받아 본다 (게임 스트리밍과 같은 원리).
- **왜 필요한가?**
  - 공장·창고 관리자는 RTX GPU도, Isaac Sim 설치 지식도 없다. 브라우저만 있으면 **디지털 트윈**(실제 시설을 똑같이 옮긴 가상 공간)을 볼 수 있어야 한다.
  - 오늘 만든 것(로봇 인식, 합성 데이터)을 **다른 사람에게 보여 주고 배포하는 단계**다.
- **DLI 2 통합 리뷰**: 5~7일차(OmniGraph·SIL·Isaac ROS·HIL·SDG)를 하나로 묶어 복습한다.
  - 복습 포인트: 이 노트의 0절 그림 — **SDG → 학습 → TensorRT → Isaac ROS → SIL → HIL → 실제 로봇** — 을 자기 말로 설명할 수 있으면 된다.

---

## 18. 오늘 하루 한 장 요약 (질문과 답)
| 질문 | 답 |
|---|---|
| HIL은 왜 하나? | 시뮬레이션에서 되던 소프트웨어가 **실제 로봇 컴퓨터**에서도 메모리·속도·네트워크 문제없이 도는지 확인하려고 |
| 왜 PC 두 대인가? | 강의장에 Jetson이 없어서. 구조(연산 분리·네트워크·자원 확인)는 같고, 저사양은 CPU 제한으로 흉내 |
| CPU를 줄여도 왜 안 느려지나? | Isaac ROS가 NITROS + TensorRT로 **GPU에서** 일하기 때문. 병목은 GPU |
| SDG는 왜 하나? | 내 일에 맞는 인식 모델을 만들려면 레이블 데이터 수천 장이 필요한데, 실제로 모으기는 비싸고 느리고 드문 상황이 없어서 |
| 도메인 랜덤화는 왜? | 모델이 배경·색 같은 엉뚱한 지름길을 외우지 않고 **본질적 특징**을 배우게 하려고 |
| 방해물은 왜? | "팔레트잭이 **아닌 것**"도 배워야 헷갈리지 않으니까 (100장 vs 600장 비교로 확인) |
| 왜 실제 사진(LOCO)으로 시험? | 합성만으로 배운 모델이 **현실에서도** 통하는지(도메인 차이) 확인하려고 |
| 다음에 할 일? | 오탐을 줄이게 데이터 보강 → 재학습 → ONNX/TensorRT로 Isaac ROS에 넣어 SIL·HIL 시험 |

## 19. 스스로 확인 (퀴즈)
1. SIL과 HIL에서 **바뀌는 것**과 **바뀌지 않는 것**은?
2. 두 PC를 왜 유선으로, 왜 고정 IP로 연결하나?
3. 짝끼리 `ROS_DOMAIN_ID`를 같게 하는 이유는?
4. CPU 0.5코어에서도 UNet이 약 10 Hz를 유지한 이유는?
5. `rqt_robot_monitor`가 비어 보이는 이유는?
6. `semantics=[("class", "palletjack")]` 한 줄은 무슨 역할을 하나?
7. 팔레트잭 에셋에 `scale=0.01`을 주는 이유는?
8. KITTI 상자 (100, 50, 300, 250), 그림 960 × 544를 YOLO 형식으로 바꾸면?
9. 정밀도와 재현율의 차이를 "놓침"과 "헛것"으로 설명하면?
10. 600장 모델이 랩 씌운 짐을 팔레트잭으로 잡은 이유와 해결책은?
11. 이 수업에서 잰 UNet 속도(약 10~12 Hz)를 "Jetson에서의 속도"라고 말하면 안 되는 이유는?
12. `sdg_palletjack.py`를 일반 `python3`로 실행하면 어떤 에러가 나고, 왜 그런가?

<details><summary>정답 보기</summary>

1. 바뀌는 것: 소프트웨어가 도는 컴퓨터(개발 PC → 로봇 컴퓨터), 네트워크가 끼어듦 / 바뀌지 않는 것: 센서 입력은 여전히 시뮬레이터, 소프트웨어(같은 launch 명령)
2. 유선: 큰 영상 데이터, 안정성, 일정한 지연 / 고정 IP: 재부팅해도 주소가 안 바뀌어 ssh·ping 대상이 고정됨
3. ROS 2는 같은 DOMAIN_ID끼리만 토픽이 보여서. PC A의 영상을 PC B가 받아야 하니까
4. Isaac ROS가 영상을 GPU 메모리에 둔 채(NITROS) GPU에서 계산(TensorRT)해서 CPU를 거의 안 씀. 병목은 GPU
5. `/diagnostics_agg`(집계기 출력)를 읽는데 집계기를 안 띄워서. Runtime Monitor는 `/diagnostics`를 직접 읽음
6. 그 물체에 의미 레이블 "palletjack"을 붙여, 렌더링할 때 정답 상자가 자동으로 생기게 함
7. 에셋이 cm 단위라 m 단위 장면에 맞추려고 (1 cm = 0.01 m)
8. x중심 = 200/960 = 0.2083, y중심 = 150/544 = 0.2757, 너비 = 200/960 = 0.2083, 높이 = 200/544 = 0.3676 → `0 0.2083 0.2757 0.2083 0.3676`
9. 정밀도: 찾았다고 한 것 중 진짜 비율 (헛것을 잡으면 낮아짐) / 재현율: 진짜 중 찾은 비율 (놓치면 낮아짐)
10. 합성 장면에 그런 물체가 없었음(내용 차이). 랩 씌운 짐·선반을 레이블 없는 방해물로 추가해 다시 생성·학습
11. PC B의 GPU가 Jetson보다 훨씬 강하고, `docker update --cpus`는 CPU만 줄일 뿐 GPU는 그대로라서. 병목이 GPU이므로 Jetson 속도는 실제 Jetson에서 재야 함
12. `ModuleNotFoundError` (예: `omni.replicator`). Replicator는 Isaac Sim 안의 파이썬에만 있으므로 `~/nvidia_dli/isaacsim/python.sh`로 실행해야 함
</details>

## 20. 연결된 노트
- SIL·HIL 개념과 실습 코드: [04_Simulation-and-Data/SIL-HIL](../04_Simulation-and-Data/SIL-HIL/README.md) — 특히 [03_HIL.md](../04_Simulation-and-Data/SIL-HIL/03_HIL.md) (두 PC 연결, 지연 측정 `latency_probe.py`)
- 6일차 Isaac ROS 영상 분할: [05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation](../05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/README.md)
- Docker (`docker update`, 컨테이너 개념): [05_Tools-and-Platforms/Docker](../05_Tools-and-Platforms/Docker/README.md)
- 센서와 합성 데이터의 정답 출력: [02_Robotics-Core/Perception/Vision-Sensors.md](../02_Robotics-Core/Perception/Vision-Sensors.md) 7절

## 참고 자료
- NVIDIA DLI — Leveraging ROS 2 and HIL in Isaac Sim: https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-sim/latest/leveraging-ros-2-and-hil-in-isaac-sim/index.html
- NVIDIA DLI — Synthetic Data Generation for Perception Model Training in Isaac Sim: https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-sim/latest/synthetic-data-generation-for-perception-model-training-in-isaac-sim/index.html
- 공식 SDG 워크플로 저장소: https://github.com/NVIDIA-AI-IOT/synthetic_data_generation_training_workflow
