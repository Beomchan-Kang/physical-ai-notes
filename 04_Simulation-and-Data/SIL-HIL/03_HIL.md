---
title: HIL (Hardware-in-the-Loop)과 Jetson
aliases: [HIL, 하드웨어 인 더 루프, Jetson, 에지 컴퓨팅]
category: 04_Simulation-and-Data/SIL-HIL
level: 입문
status: growing
source:
  - 개인 학습자료 5-2 HIL과 Jetson (PinkLAB, NVIDIA DLI S-OV-32 L1~L2 기반)
  - NVIDIA DLI "Hardware-in-the-Loop (HIL) Fundamentals"
updated: 2026-11-30
---

# HIL (Hardware-in-the-Loop)과 Jetson

## 1. 한 문장 정의
> **환경은 여전히 시뮬레이션, 소프트웨어는 실제 로봇 컴퓨터(하드웨어) 위에서 돌린다.**
> 시뮬레이터가 만든 센서 데이터(카메라 영상 등)를 **실제 로봇 컴퓨터로 보내고**, 그 컴퓨터가 낸 결과(분할 마스크, 속도 명령)를 **다시 시뮬레이터로 돌려받는다.**

```
 ┌──── PC A: 시뮬레이터 ────┐      유선 LAN       ┌──── 로봇 컴퓨터 (Jetson) ────┐
 │ Isaac Sim                 │  /camera/image ───▶ │  진짜 소프트웨어                │
 │  가상 로봇 + 가상 세상     │                     │  (영상 분할 AI, 주행 노드)     │
 │  가상 카메라·LiDAR        │ ◀─── /cmd_vel ───── │  → 실제 칩·메모리·전력으로 실행 │
 └───────────────────────────┘    ROS 2 토픽       └───────────────────────────────┘
```

## 2. SIL과 HIL 비교
| | SIL | HIL |
|---|---|---|
| 환경 | 시뮬레이션 | 시뮬레이션 |
| 소프트웨어가 도는 곳 | **개발 PC** (시뮬레이터와 같은 PC도 가능) | **실제 로봇 컴퓨터** (Jetson 등) |
| 확인하는 것 | 알고리즘·논리가 맞는가 | **실제 하드웨어에서도 돌아가는가** (속도·메모리·전력·통신) |
| 순서 | 먼저 | SIL 다음 |
| 비유 | 게임형 비행 시뮬레이터 | 실제 조종석 장비가 달린 시뮬레이터 |

## 3. HIL에서만 보이는 문제 (가장 중요)
SIL에서 잘 돌던 소프트웨어가 실제 로봇 컴퓨터에서 실패하는 대표적인 이유들이다.
| 문제 | 왜 SIL에서는 안 보이나 | 예 | 확인 방법 |
|---|---|---|---|
| **메모리 부족** | 개발 PC는 RAM·VRAM이 크다 | 6 GB 모델이 8 GB Jetson에서 OS·다른 노드와 함께 못 올라감 | `tegrastats`, `jtop`의 RAM |
| **처리 속도 부족** | 개발 PC GPU가 훨씬 빠르다 | 카메라는 30 FPS인데 분할 모델이 12 FPS → 영상이 밀리고 판단이 늦어짐 | `ros2 topic hz /segmentation` |
| **네트워크 지연** | 같은 PC 안에서는 거의 0 | 영상 한 장(900 KB)을 보내는 데 수~수십 ms | `latency_probe.py` |
| **대역폭 부족** | 같은 PC에서는 메모리 복사 | 640×480 RGB 30 FPS ≈ **27 MB/s ≈ 221 Mbps** → 100 Mbps 랜으로는 불가 | `ros2 topic bw` |
| **전력·발열** | 데스크톱은 전원·냉각 충분 | 배터리 모드(낮은 전력)에서 속도 저하, 뜨거워지면 스로틀링 | `nvpmodel`, `tegrastats`의 온도 |
| **CPU 구조 차이** | PC는 x86, Jetson은 ARM(aarch64) | x86용으로만 배포된 라이브러리가 설치 안 됨 | 설치 단계에서 확인 |

**대역폭 계산 예** (손으로):
- 640 × 480 픽셀 × 3바이트(RGB) = 921,600 바이트 ≈ **0.9 MB / 장**
- × 30 FPS = **27.6 MB/s** = 27.6 × 8 = **약 221 Mbps**
- → 1 Gbps 유선 LAN에서는 가능하지만, 무선(Wi-Fi)이나 100 Mbps 랜에서는 밀린다. 그래서 영상을 압축하거나, 해상도를 낮추거나, 로봇 안에서 처리(에지 컴퓨팅)한다.

## 4. HIL의 이점과 쓰임
| 이점 | 설명 |
|---|---|
| 💰 비용·시간 | 시제품을 덜 만들고 문제를 일찍 찾는다 |
| 🛡️ 안전 | 악천후, 고장 같은 위험한 상황을 **실제 장비**로 시험 |
| 📈 성능 | 여러 조건에서 시험하며 알고리즘을 다듬는다 |

| 분야 | HIL로 시험하는 것 |
|---|---|
| 산업 자동화 | 생산 라인을 멈추지 않고 새 제어기(PLC)를 시험 |
| 자동차 | 차량 없이 **ECU**(엔진·브레이크 제어 컴퓨터)와 하위 시스템 검증 |
| 항공 우주 | 비행 역학·비행 제어 컴퓨터 시험 |
| 로봇 | Jetson에서 인식·주행 소프트웨어를 실시간으로 돌려 보기 |

## 5. HIL 구성을 설계할 때 (순서)
1. **가상으로 먼저**: 실제 시스템이 다 갖춰지기 전부터 시뮬레이션 환경으로 시험을 시작한다 (= SIL).
2. **부품 통합**: 하드웨어(Jetson)를 시뮬레이션 환경에 연결해 소프트웨어를 돌리고, **연산 능력·메모리가 충분한지** 확인한다.
3. **반복**: 시험 결과로 고치고 다시 시험하기를 실제 현장 시험 전까지 반복한다.

### 체크리스트 (HIL 시험 때 기록할 것)
- [ ] 모든 토픽이 연결되나 (`ros2 topic list`가 양쪽에서 같은가)
- [ ] 입력 FPS와 처리 FPS (`ros2 topic hz`)
- [ ] 네트워크 왕복 지연: 평균, p95, 최대 (`latency_probe.py`)
- [ ] 대역폭 (`ros2 topic bw`)
- [ ] CPU·GPU 사용률, RAM, 온도, 전력 (`tegrastats` / `jtop`)
- [ ] 전력 모드를 바꿨을 때 (최대 성능 vs 배터리 절약)
- [ ] 오래(30분 이상) 돌렸을 때 느려지거나 메모리가 계속 늘지 않나

## 6. NVIDIA Jetson
**Jetson** = 로봇, 드론, 카메라 안에 넣는 **작은 GPU 컴퓨터**다. 클라우드로 보내지 않고 **로봇 안에서(에지에서)** AI를 바로 돌려 지연을 줄인다.
- 쓰임: 자율 주행, 사람과의 상호작용(음성·몸짓), 영상 분할(예: 정밀 농업), 몸짓 인식
- SIL에서는 시뮬레이션 데이터를 처리하는 컴퓨터로, **HIL에서는 시뮬레이터와 연결된 실제 로봇 컴퓨터**로 쓴다.

### 모듈 비교 (공식 표)
| 모듈 | AI 성능 | GPU | 메모리 | 쓰임 |
|---|---|---|---|---|
| Jetson Orin Nano 4GB | 34 TOPS | Ampere 512코어, Tensor 16 | 4 GB | 기본 영상 분할 같은 입문용 |
| Jetson Orin Nano 8GB | 67 TOPS | Ampere 1024코어, Tensor 32 | 8 GB | 메모리가 더 필요한 가벼운 로봇 |
| Jetson Orin NX 8GB | 최대 117 TOPS | Ampere 1024코어, Tensor 32 | 8 GB | 실시간 처리가 필요한 로봇 |
| Jetson Orin NX 16GB | 최대 157 TOPS | Ampere 1024코어, Tensor 32 | 16 GB | 실시간 처리가 필요한 로봇 |
| Jetson AGX Orin 32GB | 최대 200 TOPS | Ampere 1792코어, Tensor 56 | 32 GB | 자율 주행, 여러 센서 융합 |
| Jetson AGX Orin 64GB | 최대 275 TOPS | Ampere 2048코어, Tensor 64 | 64 GB | 자율 주행, 여러 센서 융합 |
| Jetson AGX Thor | 2070 FP4 TFLOPS | Blackwell 2560코어, 5세대 Tensor 96 | 128 GB | 피지컬 AI, 휴머노이드 |

**표 읽는 법**
- **TOPS** (Tera Operations Per Second): 1초에 몇 조 번 연산하나. AI 처리량의 **대략적인** 척도다. 숫자가 2배라고 내 모델이 꼭 2배 빠르지는 않다 (메모리 속도, 정밀도(INT8/FP16)에 따라 다름).
- **Tensor 코어**: 딥러닝의 행렬 곱을 빠르게 하는 전용 코어
- **메모리**: Jetson은 CPU와 GPU가 **같은 메모리를 나눠 쓴다**(통합 메모리). "8 GB" 안에 OS + ROS 2 + 모델이 모두 들어가야 한다.
- Thor의 "FP4 TFLOPS"는 4비트 부동소수 기준이라 Orin의 TOPS와 **단위가 달라** 직접 비교하기 어렵다.

**고르는 기준**: 할 일(영상 분할 하나면 Orin Nano, 여러 센서 융합이면 AGX Orin) · 전력과 크기 · 소프트웨어 지원
> 참고: Nova Carter(5-3에서 운전하는 로봇)의 실제 제품은 **Jetson AGX Orin**을 쓴다 → [[AMR-Sensors]] 6절

### Jetson 상태를 보는 명령 (Jetson 위에서)
```bash
sudo tegrastats                 # 1초마다 RAM, CPU 코어별 사용률, GPU(GR3D) 사용률, 온도, 전력 출력
sudo pip3 install jetson-stats  # jtop 설치 (처음 한 번)
jtop                            # 보기 좋은 화면으로 모니터링 (htop의 Jetson 버전)
sudo nvpmodel -q                # 현재 전력 모드 확인
sudo nvpmodel -m 0              # 최대 성능 모드 (모드 번호는 모듈마다 다름)
sudo jetson_clocks              # 클럭 최대로 고정 (벤치마크할 때)
```
일반 PC에서는 `nvidia-smi`(GPU), `htop`(CPU·RAM)으로 비슷하게 본다.

## 7. Jetson 없이 HIL 연습하기: PC 두 대 (이 과정의 7일차 방식)
강의장에 Jetson이 없으므로 **PC 두 대**로 HIL 구조를 재현한다.
- **PC A** = 시뮬레이터 (Isaac Sim)
- **PC B** = 로봇 컴퓨터 역할 (Isaac ROS 영상 분할 실행)
- 두 PC를 **유선 LAN의 ROS 2 토픽**으로 연결한다.
- "네트워크로 센서 데이터를 보내고, 다른 컴퓨터가 처리하고, 자원 사용량을 본다"는 HIL의 핵심은 그대로다.

### 두 PC를 ROS 2로 연결하는 순서 (Ubuntu 24.04, ROS 2 Jazzy)
```bash
# ① 두 PC 모두: 같은 네트워크(같은 공유기/스위치)에 유선 연결 후 IP 확인
ip -4 addr                       # 예: PC A 192.168.0.10, PC B 192.168.0.20
ping 192.168.0.20                # PC A에서 PC B로 핑이 가는지

# ② 두 PC 모두: 같은 ROS_DOMAIN_ID (같은 채널 번호)
echo 'export ROS_DOMAIN_ID=7' >> ~/.bashrc     # 7은 예시. 팀마다 다른 번호를 쓰면 섞이지 않음
source ~/.bashrc
# ROS 2 Jazzy에서는 이 설정이 있으면 지우거나 SUBNET 으로 (LOCALHOST면 다른 PC가 안 보임)
echo $ROS_AUTOMATIC_DISCOVERY_RANGE

# ③ 연결 확인: 한쪽에서 보내고 다른 쪽에서 받기
#    PC A
source /opt/ros/jazzy/setup.bash && ros2 run demo_nodes_cpp talker
#    PC B
source /opt/ros/jazzy/setup.bash && ros2 run demo_nodes_cpp listener    # "I heard: Hello World" 가 보이면 성공
```
안 보일 때 확인할 것:
| 원인 | 해결 |
|---|---|
| `ROS_DOMAIN_ID`가 다름 | 양쪽 `echo $ROS_DOMAIN_ID` 비교 |
| 방화벽이 DDS 통신(UDP)을 막음 | 시험할 때만 `sudo ufw disable`, 또는 같은 서브넷의 UDP 허용 |
| 공유기가 멀티캐스트(자동 찾기)를 막음 | 다른 스위치 사용, 또는 DDS 설정으로 상대 IP 직접 지정 |
| 한쪽만 다른 RMW(DDS 종류) | 양쪽 `echo $RMW_IMPLEMENTATION`를 같게 (비어 있으면 기본 Fast DDS) |

### 지연 재기: `latency_probe.py`
```bash
# PC B (로봇 컴퓨터 역할)
python3 latency_probe.py pong
# PC A (시뮬레이터)
python3 latency_probe.py ping                                   # 1 KB 작은 메시지
python3 latency_probe.py ping --ros-args -p payload_kb:=900     # 카메라 영상 1장 크기
```
출력 예와 읽는 법:
```
received 100/100 | RTT ms: mean 1.85, median 1.60, p95 3.90, max 7.20 | one-way ~ 0.80 ms
```
| 값 | 뜻 |
|---|---|
| received 100/100 | 100개 보내서 100개 돌아옴 (잃어버린 메시지 없음) |
| RTT median | 왕복 시간의 중간값 (보통 상황) |
| p95 | 100번 중 95번은 이보다 빠름 → **가끔 생기는 느림**을 본다 |
| max | 가장 느렸던 한 번 → 안전에 중요 |
| one-way ≈ median/2 | 편도 지연 대략값 |
→ [[02_SIL]]의 지연 실험 결과와 비교하면, 내 소프트웨어가 이 지연을 견딜 수 있는지 판단할 수 있다.

### 토픽 성능 보기
```bash
ros2 topic hz /front_stereo_camera/left/image_raw      # 1초에 몇 장 오나 (토픽 이름은 ros2 topic list로 확인)
ros2 topic bw /front_stereo_camera/left/image_raw      # 1초에 몇 MB 오나
ros2 topic delay /some_topic                           # 메시지 header.stamp 기준 지연 (header가 있는 메시지만)
```
> ⚠️ `ros2 topic delay`처럼 **보낸 시각(stamp)과 받은 시각을 다른 컴퓨터끼리 비교**하는 측정은 두 PC 시계가 맞아야 정확하다(`chrony`/NTP로 시간 동기화). `latency_probe.py`의 왕복 방식은 한 컴퓨터 시계만 쓰므로 이 문제가 없다.

## 8. 정리: SIL → HIL → 실제
| 질문 | 어디서 답하나 |
|---|---|
| 내 알고리즘이 맞나? 극단 상황에서도? | **SIL** |
| 실제 로봇 컴퓨터에서 제시간에, 메모리 안에서 돌아가나? 네트워크 지연을 견디나? | **HIL** |
| 진짜 바닥, 진짜 조명, 진짜 센서 잡음에서도 되나? | **실제 시험** |

## 다음 읽을 것
- [[05_Step-by-Step]]: 단계별로 따라 하기 (HIL은 단계 5)
- [[06_FAQ]]: 자주 묻는 질문과 퀴즈
- [[04_Code-Explained]]: 코드 한 줄씩 설명
- [[90_Isaac-SIL-HIL]]: Isaac Sim에서 실제로 해 보기

## 참고 자료
- NVIDIA DLI — Hardware-in-the-Loop (HIL) Fundamentals: https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-sim/latest/leveraging-ros-2-and-hil-in-isaac-sim/01-hardware-in-the-loop-hil-fundamentals.html
- MathWorks — What is Hardware-in-the-Loop: https://www.mathworks.com/discovery/hardware-in-the-loop-hil.html
