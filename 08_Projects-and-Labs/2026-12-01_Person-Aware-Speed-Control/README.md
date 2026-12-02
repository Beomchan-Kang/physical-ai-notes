---
title: 사람을 보면 스스로 느려지고 멈추는 로봇 (교재 6-5 '해 볼 것' 확장)
aliases: [Person-Aware Speed Control, speed_hint, mask_counter, speed_controller, SLOW GO STOP, 사람 인식 감속]
category: 08_Projects-and-Labs
level: 입문
status: growing
source:
  - 개인 학습자료 6-5 마스크 세기 노드·sim time과 지연·정리 (PinkLAB) — 3절 '해 볼 것'
  - 2026-12-01 실습 진행 기록 (LEO-PC, Isaac ROS 컨테이너)
updated: 2026-12-01
---

# 사람을 보면 스스로 느려지고 멈추는 로봇

> 교재 6-5 "해 볼 것" 1번(**사람 비율 5 % 넘으면 `SLOW`, 아니면 `GO`를 `/speed_hint`로 발행**)을 풀고,
> 한 걸음 더 나가 **로봇이 앞으로 가다가 사람을 보면 스스로 속도를 줄이고 멈추게** 만든 실습 기록입니다.
> 실습 환경: **Isaac Sim 5.1 · Isaac ROS 4.0 · ROS 2 Jazzy · Ubuntu 24.04 · Docker 개발 컨테이너**
> 코딩·터미널 초보 기준으로, **어느 터미널에서 무엇을 치는지** 하나하나 나눠 적었습니다.

![pipeline](images/psc_01_pipeline.png)

## 읽는 순서

| # | 노트 | 내용 |
|---|---|---|
| 1 | [01_Terminal-Basics.md](01_Terminal-Basics.md) | **터미널 기초**: 호스트 vs 컨테이너, 프롬프트 읽는 법, 터미널 4개 배치, 파일 만드는 법(VS Code), 붙여 넣기 주의, Claude 터미널 |
| 2 | [02_Step-by-Step.md](02_Step-by-Step.md) | **따라 하기**: 파일 만들기 → UNet → 과제(GO/SLOW) → 문턱 맞추기 → 자동 주행 → 끄기. GPU 없이 연습하는 법 |
| 3 | [03_Code-Explained.md](03_Code-Explained.md) | `mask_counter.py`, `speed_controller.py` **줄별 설명** |
| 4 | [04_Must-Know-Concepts.md](04_Must-Know-Concepts.md) | **꼭 알아야 할 개념**: 픽셀 비율과 거리, 히스테리시스, 가감속 제한, 워치독, 정지 거리, sim time, `/cmd_vel` 한 명만 보내기, 실제 로봇과의 차이 + Isaac Sim에서 해 보기 |
| 5 | [05_Troubleshooting.md](05_Troubleshooting.md) | 이번 실습에서 **실제로 막혔던 것**과 해결 (오류 메시지 그대로) |

모델 비교 (vanilla vs shuffleseg)는 이론 노트 쪽에 따로 정리했습니다 → [08_Model-Comparison-vanilla-vs-shuffleseg.md](../../05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/08_Model-Comparison-vanilla-vs-shuffleseg.md)

## 1. 목표

| 단계 | 할 일 | 결과 |
|---|---|---|
| 과제 (교재) | 사람 비율 > 5 % → `"SLOW"`, 아니면 `"GO"` 를 `/speed_hint`(std_msgs/String)로 | Worker를 로봇 앞으로 옮기면 힌트가 바뀌는지 확인 |
| 확장 1 | 사람 비율 > 15 % → `"STOP"` 추가, 경계에서 깜빡이지 않게 | `mask_counter.py` |
| 확장 2 | 힌트를 받아 실제 속도(`/cmd_vel`)로 바꾸기 | `speed_controller.py` → 로봇이 **출발 → 감속 → 정지 → 다시 출발** |

## 2. 환경

| 항목 | 값 |
|---|---|
| PC | Ubuntu 24.04 (호스트), Isaac ROS 개발 컨테이너 `isaac_ros_dev_container` |
| 공유 폴더 | 호스트 `~/nvidia_dli/isaac_ros-dev` = 컨테이너 `/workspaces/isaac_ros-dev` (같은 폴더) |
| 장면 | 6-4와 같음: Nova Carter + Worker, 5일차 OmniGraph로 `/cmd_vel` 을 받아 바퀴를 돌림 |
| 분할 모델 | PeopleSemSegNet **vanilla** (`deployable_quantized_vanilla_unet_onnx_v2.0`) — shuffleseg로 바꿔 비교도 함 |

UNet 실행 명령 (Isaac Sim 장면용, 6-4):
```bash
ros2 launch isaac_ros_unet isaac_ros_unet_tensor_rt_isaac_sim.launch.py engine_file_path:=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/deployable_quantized_vanilla_unet_onnx_v2.0/1/model.plan input_binding_names:=['input_1:0']
```

## 3. 만든 것 ([code/](code/))

| 파일 | 어디서 실행 | 역할 |
|---|---|---|
| [mask_counter.py](code/mask_counter.py) | 컨테이너 | 마스크 → 사람 비율 → `/speed_hint` (GO/SLOW/STOP), `/person_ratio` |
| [speed_controller.py](code/speed_controller.py) | 컨테이너 | `/speed_hint` → 부드러운 속도 → `/cmd_vel` (20 Hz), 안전 장치 |
| [fake_robot_world.py](code/fake_robot_world.py) | ROS 2 Jazzy 아무 곳 | **GPU·Isaac Sim 없이 연습**용 가짜 세계 (로봇이 움직이면 가짜 마스크 속 사람이 커짐) |
| [place_worker.py](code/place_worker.py) | **Isaac Sim Script Editor** | Worker를 로봇 앞 정해진 자리에 세우기 (매번 같은 조건으로 시험) |
| [make_figures.py](code/make_figures.py) | 호스트 `.venv` | 이 노트의 그림 5장 생성 |
| [sample_run.csv](code/sample_run.csv) | — | 아래 그림 3의 실제 실행 기록 |

## 4. 결과

### ✅ 실제 ROS 2 Jazzy에서 끝까지 돌려 확인 (GPU 없이, `fake_robot_world.py` 사용)

`ros:jazzy-ros-core` Docker 컨테이너에서 세 노드(`fake_robot_world` + `mask_counter` + `speed_controller`)를 함께 돌린 실제 기록입니다.

![closed loop](images/psc_03_closed_loop_run.png)

```
[mask_counter]:     speed_hint: None -> GO   (person=0.7%)
[mask_counter]:     speed_hint: GO -> SLOW   (person=5.2%)     ← 거리 약 2.2 m
[mask_counter]:     speed_hint: SLOW -> STOP (person=15.4%)    ← 거리 약 1.04 m 에서 정지
[fake_robot_world]: t=17.5s person steps aside (gap was 1.04 m)
[mask_counter]:     speed_hint: STOP -> GO   (person=0.0%)     ← 사람이 비킨 뒤 약 0.6 초 후 다시 출발
```

| 확인한 것 | 결과 |
|---|---|
| 처음 힌트가 오기 전 | `TIMEOUT` → 속도 0 (출발 안 함) |
| GO → SLOW | 0.5 → 0.2 m/s 로 약 0.5 초 동안 부드럽게 감속 |
| SLOW → STOP | 0.2 → 0 m/s 로 약 0.15 초 만에 정지 |
| 사람이 비킨 뒤 | 10 프레임(약 0.6 초) 확인 후 다시 GO, 약 1.7 초 만에 0.5 m/s |
| `speed_controller.py` 를 Ctrl+C | 마지막 `/cmd_vel` 값이 `0.5 0.5 0.5 → 0.0 0.0 0.0` (정지 명령을 보내고 끝남) |

> 가짜 세계의 카메라는 가정값(화각 90°, 높이 0.5 m)이라 **"몇 m에서 멈추는지"는 Isaac Sim 장면과 다릅니다.**
> Isaac Sim에서는 [02](02_Step-by-Step.md) 5단계처럼 직접 재서 `stop_ratio` 를 맞춥니다.

### Isaac Sim 장면 (LEO-PC)
- 실행 순서와 명령은 [02_Step-by-Step.md](02_Step-by-Step.md) 그대로.
- 측정값 기록란 (직접 채우기):

| Worker 거리 | person % (vanilla) | person % (shuffleseg) | hint |
|---|---|---|---|
| 4 m | | | |
| 3 m | | | |
| 2 m | | | |
| 1.5 m | | | |
| 1 m | | | |

## 5. 회고

| 잘 된 것 | 어려웠던 것 → 배운 것 |
|---|---|
| 판단(mask_counter)과 운전(speed_controller)을 **두 노드로 나눈** 덕분에, 운전 노드를 `enabled:=false`(연습 모드)로 먼저 확인할 수 있었다 | 호스트 터미널에서 `ros2` 를 쳐서 `command not found` → **ROS 명령은 컨테이너에서만** ([01](01_Terminal-Basics.md)) |
| GPU 없이 가짜 세계로 전체 흐름을 먼저 확인할 수 있었다 | 긴 코드를 터미널에 붙여 넣다가 줄이 뒤섞임 → **파일은 VS Code로 만든다** ([01](01_Terminal-Basics.md) 5절) |
| 히스테리시스 덕분에 경계에서 힌트가 깜빡이지 않았다 (그림 4: 32번 → 2번) | `rqt_plot` 설치 직후 플러그인을 못 찾음 → `--force-discover` ([05](05_Troubleshooting.md)) |

**다음에 해 볼 것**
1. Isaac Sim 장면에서 거리별 비율을 재서 `stop_ratio` 를 "1.5 m에서 정지"가 되게 맞추기
2. ROI(`roi_x_min:=0.25 roi_x_max:=0.75`)로 옆 통로의 사람은 무시하게 하기
3. shuffleseg로 바꿔서 같은 시험 → 정지 거리 차이 비교 ([모델 비교 노트](../../05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/08_Model-Comparison-vanilla-vs-shuffleseg.md))
4. 7일차 HIL: 두 노드를 로봇 컴퓨터 역할 PC로 옮겨서 지연이 늘면 정지 거리가 어떻게 되는지 ([04](04_Must-Know-Concepts.md) 5절 계산)

## 연결된 노트
- 앞 실습: [Isaac ROS 영상 분할 6-1~6-5](../../05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/README.md) · [6-5 mask_counter와 sim time](../../05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/06_Mask-Counter-and-sim-time.md)
- 로봇 운전: [OmniGraph로 Nova Carter 구동하기 (5-3)](../2026-11-30_Nova-Carter-OmniGraph-ROS2.md)
- 개념: [SIL](../../04_Simulation-and-Data/SIL-HIL/02_SIL.md) · [HIL](../../04_Simulation-and-Data/SIL-HIL/03_HIL.md) · [AMR 센서·안전 필드](../../02_Robotics-Core/Perception/AMR-Sensors.md) · [Docker](../../05_Tools-and-Platforms/Docker/README.md) · [ROS 2 기초](../../05_Tools-and-Platforms/ROS2/01_ROS2-Basics.md)
