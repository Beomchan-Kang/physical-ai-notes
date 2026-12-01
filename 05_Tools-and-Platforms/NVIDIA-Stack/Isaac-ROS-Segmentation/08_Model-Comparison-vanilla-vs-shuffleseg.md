---
title: "모델 비교 — PeopleSemSegNet vanilla U-Net vs ShuffleSeg"
aliases: [vanilla vs shuffleseg, ShuffleSeg, ShuffleNet, 채널 셔플, 그룹 합성곱, depthwise separable, use_planar_input, NCHW NHWC, 모델 경량화]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation
level: 입문~중급
status: growing
source:
  - 개인 학습자료 6-5 '해 볼 것' 2번 가벼운 모델과 비교 (PinkLAB) — 강사 PC 측정값
  - NVIDIA-ISAAC-ROS/isaac_ros_image_segmentation (GitHub main) — isaac_ros_unet_tensor_rt_isaac_sim.launch.py 인자 목록, README 성능표
  - NVIDIA-ISAAC-ROS/isaac_ros_benchmark (release-5.1) — isaac_ros_unet_graph.py (ShuffleSeg 입력 모양·정밀도)
  - Gamal et al., "ShuffleSeg: Real-time Semantic Segmentation Network", arXiv:1803.03816 (2018)
updated: 2026-12-01
---

# 모델 비교 — PeopleSemSegNet vanilla U-Net vs ShuffleSeg

> 같은 "사람 찾기" 일을 하는 두 모델을 **이론(구조) → 실행 방법(설정 차이) → 측정 방법 → 로봇에 주는 영향** 순서로 비교합니다.
> 실습: 교재 6-5 "해 볼 것" 2번. 이 노트의 측정 결과를 쓰는 곳: [사람 인식 감속 실습](../../../08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/README.md)

## 목차
1. [한 줄 요약](#1-한-줄-요약)
2. [이론 — 왜 하나는 무겁고 하나는 가벼운가](#2-이론--왜-하나는-무겁고-하나는-가벼운가)
3. [실행할 때 무엇이 다른가 (launch 인자)](#3-실행할-때-무엇이-다른가-launch-인자)
4. [알려진 숫자](#4-알려진-숫자)
5. [직접 비교하는 법 (터미널별)](#5-직접-비교하는-법-터미널별)
6. [로봇에 주는 영향 — 감속·정지 실습과 연결](#6-로봇에-주는-영향--감속정지-실습과-연결)
7. [어떤 모델을 고를까](#7-어떤-모델을-고를까)
8. [Isaac Sim에서 해 보기 (예제)](#8-isaac-sim에서-해-보기-예제)
9. [퀴즈](#9-퀴즈)

---

## 1. 한 줄 요약

| | **vanilla** | **shuffleseg** |
|---|---|---|
| 한 줄 | 정확하지만 무거운 **원래 U-Net** | 가볍고 빠른 **ShuffleNet 기반 분할**, AMR(이동 로봇)용 |
| 실습 폴더 | `deployable_quantized_vanilla_unet_onnx_v2.0` | `optimized_deployable_shuffleseg_unet_amr_v1.0` |
| 입력 이름 (`input_binding_names`) | `['input_1:0']` | `['input_2']` |
| 입력 배치 (`use_planar_input`) | `True` (기본값, 채널 먼저) | **`False`** (픽셀 먼저) |
| 입력 크기 | 960 × 544 | 960 × 544 |
| 출력 | 픽셀마다 0 = 배경, 1 = 사람 (`argmax`) | 같음 |
| 강사 PC, 같은 rosbag 사람 비율 | 22.3 % | 21.0 % |
| 잘하는 것 | 팔·다리·머리카락 같은 **경계** | **속도**, 작은 GPU(Jetson)에서도 여유 |

> 출력 형식이 같아서 **mask_counter.py · speed_controller.py 는 하나도 안 고치고** 모델만 바꿔 끼울 수 있습니다.

---

## 2. 이론 — 왜 하나는 무겁고 하나는 가벼운가

### 2-1. 공통 뼈대: 인코더-디코더 + 스킵 연결
둘 다 U-Net 계열입니다 ([01 노트](01_Segmentation-Basics.md)의 U-Net 설명).
- **인코더**: 그림을 점점 작게 줄이며 "이게 사람인가" 같은 뜻을 뽑음
- **디코더**: 다시 원래 크기로 키우며 픽셀마다 답을 냄
- **스킵 연결**: 인코더의 세밀한 정보를 디코더로 바로 넘겨 경계를 살림

![structure](images/seg_05_unet_vs_shuffleseg.png)

**다른 점은 인코더 안의 '합성곱 층'을 어떻게 만들었는가**입니다.

### 2-2. 일반 합성곱은 왜 무거운가
3×3 합성곱 한 층이 입력 128 채널 → 출력 128 채널이면 가중치 수:
```
3 × 3 × 128(입력) × 128(출력) = 147,456 개
```
그리고 이 계산을 **화면의 모든 위치에서** 합니다. 특징 지도가 136 × 240 이면 곱셈 횟수는
```
147,456 × 136 × 240 ≈ 48억 번   (층 하나에서!)
```
→ vanilla U-Net 처럼 넓은 일반 합성곱을 여러 층 쌓으면 계산량이 큽니다. 대신 표현력이 커서 경계가 세밀합니다.

### 2-3. ShuffleSeg 가 계산을 줄이는 세 가지 방법

**① 그룹 합성곱 (group convolution)** — 채널을 g 묶음으로 나눠 묶음 안에서만 계산
```
g = 4 → 147,456 ÷ 4 = 36,864 개  (4배 적음)
```

**② depthwise separable 합성곱** — "공간 섞기"와 "채널 섞기"를 따로
```
depthwise 3×3 : 채널마다 따로 3×3      → 3 × 3 × 128 = 1,152
pointwise 1×1 : 1×1 로 채널끼리 섞기   → 128 × 128   = 16,384
합계 17,536 개  (일반의 1/8.4)
```

![conv params](images/seg_03_conv_params.png)

**③ 채널 셔플 (channel shuffle)** — 그룹 합성곱의 약점 보완
- 그룹으로 나누면 A 그룹은 A 채널만, B 그룹은 B 채널만 봅니다 → **서로 정보를 못 나눔**.
- 그래서 층 사이에 채널 순서를 섞어서, 다음 층의 각 그룹이 A·B 를 모두 보게 합니다.
- 계산은 거의 0 (순서만 바꿈).

![channel shuffle](images/seg_04_channel_shuffle.png)

numpy 로 직접 해 보기:
```python
import numpy as np
x = np.array(["a1", "a2", "a3", "b1", "b2", "b3"])   # 그룹 2개 × 채널 3개
print(x.reshape(2, 3).T.flatten())                     # ['a1' 'b1' 'a2' 'b2' 'a3' 'b3']
```

**ShuffleNet 유닛** = 1×1 그룹 합성곱 → 채널 셔플 → 3×3 depthwise → 1×1 그룹 합성곱 (+ 지름길 연결).
**ShuffleSeg** = 이 ShuffleNet 을 인코더로 쓰고, 가벼운 디코더 + 스킵 연결을 붙인 실시간 분할 구조입니다 (Gamal et al., 2018).

### 2-4. 가벼움의 대가
| 줄어든 것 | 대가 |
|---|---|
| 곱셈 수 · 가중치 수 | 표현력 ↓ → 얇은 부분(손가락, 머리카락, 팔 사이 틈)·작은(먼) 사람이 덜 정확 |
| 메모리 | 큰 모델보다 학습 데이터의 특성에 더 민감할 수 있음 |
→ 강사 PC 에서 shuffleseg 의 사람 비율이 조금 작게 나온 것(21.0 % vs 22.3 %)은 **경계를 덜 칠한** 결과로 해석할 수 있습니다 (어느 쪽이 '정답'에 가까운지는 정답 마스크가 있어야 알 수 있음).

### 2-5. 이름에 붙은 말들
| 말 | 뜻 |
|---|---|
| `deployable` | 학습용이 아니라 **배포(실행)용**으로 내보낸 모델 |
| `quantized` | 숫자를 짧게(INT8 등) 계산할 수 있게 준비된 모델. 실제로 엔진이 어떤 정밀도로 만들어졌는지는 엔진을 만든 `trtexec` 옵션으로 확인 (5-3절) |
| `optimized` | 실행 속도를 위해 정리된 버전 |
| `amr` | Autonomous Mobile Robot — 이동 로봇 카메라 시점 용도 |
| `onnx` | 모델 파일 형식 → 각자 GPU 에서 `trtexec` 로 `model.plan`(TensorRT 엔진)으로 바꿔 씀 ([02 노트](02_Isaac-ROS-and-Acceleration.md)) |

---

## 3. 실행할 때 무엇이 다른가 (launch 인자)

### 3-1. `use_planar_input` — 같은 그림, 다른 줄 세우기
모델마다 **입력 텐서의 숫자 순서**가 다릅니다.

| | planar (NCHW, 채널 먼저) | interleaved (NHWC, 픽셀 먼저) |
|---|---|---|
| 순서 | RRRR…GGGG…BBBB… | RGB RGB RGB … |
| 모양 | 1 × 3 × 544 × 960 | 1 × 544 × 960 × 3 |
| 모델 | vanilla → `use_planar_input:=True` (기본값) | shuffleseg → `use_planar_input:=False` |

> ShuffleSeg 입력이 `input_2: 1x544x960x3` (픽셀 먼저)인 것은 NVIDIA 공식 벤치마크 코드(isaac_ros_benchmark)에서 확인했습니다.

**틀리면?** 텐서 모양이 안 맞는다는 에러로 멈추거나, 에러 없이 돌더라도 모델이 뒤섞인 그림을 받아 **사람을 거의 못 찾습니다** (`classes=[0]`, `person=0.0%`). 뒤쪽은 조용히 틀리는 경우라 더 조심!
`input_binding_names` 가 틀리면 "binding 을 찾을 수 없다"는 **에러**가 납니다.

### 3-2. 두 가지 launch
| 입력 | launch | 모델 바꾸기 |
|---|---|---|
| rosbag (6-3) | `isaac_ros_examples.launch.py launch_fragments:=unet` + `interface_specs_file` | 엔진 경로 + `input_binding_names` + `use_planar_input` |
| Isaac Sim (6-4) | `isaac_ros_unet_tensor_rt_isaac_sim.launch.py` | 같음. 이 launch 도 `use_planar_input` 인자를 받음 (GitHub 소스 기준. 내 버전은 `--show-args` 로 확인) |

나머지 설정은 두 모델이 같습니다: 입력 정규화 `mean 0.5 / std 0.5`, 출력 이름 `argmax_1`, 출력 형식 `argmax`, 마스크 960 × 544 (모두 launch 기본값).

---

## 4. 알려진 숫자

| 출처 | 내용 | vanilla | shuffleseg |
|---|---|---|---|
| 교재 6-5, 강사 PC, 같은 rosbag | 사람 비율 | **22.3 %** | **21.0 %** |
| 〃 | 처리 속도 | rosbag 재생 속도(약 7 Hz)를 그대로 따라감 | 같음 |
| Isaac ROS 공식 성능표 (U-Net TensorRT 그래프 = **ShuffleSeg**, FP16, 544p) | 초당 처리 | (표에 없음) | RTX 5090 **1200 fps** · RTX 5070 **1010 fps** · AGX Orin **316 fps** · Orin Nano Super **155 fps** |

**숫자 읽는 법**
- rosbag 비교에서 **Hz 가 같게 나오는 이유**: 입력이 1 초에 7 장밖에 안 들어오니, 모델이 아무리 빨라도 7 Hz. "누가 더 빠른가"는 이 방법으로는 안 보입니다 → 5-3 의 `trtexec` 로 모델만 따로 재거나, 입력이 빠른 Isaac Sim 에서 봅니다.
- 1010 fps ≈ 한 장에 **약 1 ms**. 그런데 6-5 에서 잰 전체 지연은 **67 ms** → 데스크톱 GPU 에서는 **모델 계산이 지연의 아주 작은 부분**이고, 나머지는 렌더링·전송·전처리입니다. 모델을 바꿔도 지연이 크게 안 줄 수 있습니다.
- 모델 차이가 크게 드러나는 곳은 **Jetson 같은 작은 로봇 컴퓨터** (7일차 HIL 의 '로봇 컴퓨터' 역할).

---

## 5. 직접 비교하는 법 (터미널별)

> 🖥️ 호스트 (`leo@LEO-PC:~$`) · 🐳 컨테이너 (`isaac-ros activate` 후) · 🎮 Isaac Sim
> **규칙: UNet launch 는 한 번에 하나만.** 모델을 바꿀 때는 터미널 2 를 Ctrl+C 로 끄고 새로 띄웁니다 (둘이 같은 토픽에 결과를 섞음).
> 처음이면 [터미널 기초](../../../08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/01_Terminal-Basics.md) 부터.

### 5-0. 엔진 파일이 있는지 (🐳)
```bash
ls -lh ${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/*/1/model.plan
```
두 줄(vanilla, shuffleseg)이 나와야 합니다. 없으면 [03 노트](03_Setup-Isaac-ROS-4.0.md) 의 모델 설치(`install_peoplesemsegnet_shuffleseg.sh`)를 먼저.

### 5-1. A — rosbag 으로 비교 (교재가 시키는 방법, Isaac Sim 필요 없음)

| 터미널 | 할 일 |
|---|---|
| 🐳 터미널 2 | UNet (모델 A → 모델 B 로 바꿔 가며) |
| 🐳 터미널 3 | rosbag 재생 (계속 켜 둠) |
| 🐳 터미널 4 | mask_counter 로 숫자 재기 (계속 켜 둠) |
| 🐳 터미널 5 | (선택) 눈으로 보기 |

**🐳 터미널 2 — shuffleseg**
```bash
ros2 launch isaac_ros_examples isaac_ros_examples.launch.py launch_fragments:=unet interface_specs_file:=${ISAAC_ROS_WS}/isaac_ros_assets/isaac_ros_unet/quickstart_interface_specs.json engine_file_path:=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/optimized_deployable_shuffleseg_unet_amr_v1.0/1/model.plan input_binding_names:=['input_2'] use_planar_input:=False
```
(교재에서는 `\` 로 네 줄에 나눠 썼는데, 위는 같은 명령을 한 줄로 합친 것. 붙여 넣기 실수가 적습니다.)

**🐳 터미널 3 — rosbag (녹화 시각을 /clock 으로)**
```bash
ros2 bag play -l --clock ${ISAAC_ROS_WS}/isaac_ros_assets/isaac_ros_unet/quickstart.bag
```
- `-l` 반복 재생, `--clock` 녹화 시각을 `/clock` 으로 → 지연이 의미 있는 값이 됨 ([06 노트](06_Mask-Counter-and-sim-time.md) 4절)

**🐳 터미널 4 — 숫자 재기**
```bash
python3 /workspaces/isaac_ros-dev/mask_counter.py --ros-args -p use_sim_time:=true
```
`person=`, `rate=`, `delay=` 를 30 초쯤 보고 대표값을 적습니다. (이 bag 은 사람이 커서 hint 는 STOP — 정상)

**🐳 터미널 2 — vanilla 로 바꾸기** (Ctrl+C 후)
```bash
ros2 launch isaac_ros_examples isaac_ros_examples.launch.py launch_fragments:=unet interface_specs_file:=${ISAAC_ROS_WS}/isaac_ros_assets/isaac_ros_unet/quickstart_interface_specs.json engine_file_path:=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/deployable_quantized_vanilla_unet_onnx_v2.0/1/model.plan input_binding_names:=['input_1:0']
```
터미널 3·4 는 그대로 두고 터미널 4 의 숫자를 다시 적습니다.

**🐳 터미널 5 — 경계 눈으로 보기**
```bash
ros2 run rqt_image_view rqt_image_view /unet/colored_segmentation_mask
```
팔·다리 사이 틈, 손, 머리카락, 멀리 있는 작은 사람을 두 모델에서 스크린샷으로 비교 → 발표 자료.

### 5-2. B — Isaac Sim 장면에서 비교 (확장)

🎮 Isaac Sim Play, Worker 를 로봇 앞 **같은 자리**에 (`place_worker.py` 로 고정하면 공정).

**🐳 터미널 2 — 먼저 인자 확인**
```bash
ros2 launch isaac_ros_unet isaac_ros_unet_tensor_rt_isaac_sim.launch.py --show-args
```
목록에 `'use_planar_input'` 이 있으면 ↓ (GitHub 소스에는 있음)
```bash
ros2 launch isaac_ros_unet isaac_ros_unet_tensor_rt_isaac_sim.launch.py engine_file_path:=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/optimized_deployable_shuffleseg_unet_amr_v1.0/1/model.plan input_binding_names:=['input_2'] use_planar_input:=False
```
vanilla 는:
```bash
ros2 launch isaac_ros_unet isaac_ros_unet_tensor_rt_isaac_sim.launch.py engine_file_path:=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/deployable_quantized_vanilla_unet_onnx_v2.0/1/model.plan input_binding_names:=['input_1:0']
```
**🐳 터미널 3**
```bash
python3 /workspaces/isaac_ros-dev/mask_counter.py --ros-args -p use_sim_time:=true
```
> 교재: "Isaac Sim 쪽 조합은 강사 PC 에서 아직 확인 전". shuffleseg 에서 `person=0.0%` 만 나오면 `use_planar_input:=False` 가 빠졌는지 먼저 확인.

### 5-3. C — 모델 계산 시간만 따로 재기 (trtexec)
입력 속도에 막히지 않고 **엔진 자체의 속도**를 잽니다. UNet launch 는 꺼 둔 상태에서 (GPU 를 나눠 쓰지 않게).

🐳 trtexec 위치 찾기:
```bash
which trtexec || ls /usr/src/tensorrt/bin/trtexec
```
🐳 shuffleseg:
```bash
/usr/src/tensorrt/bin/trtexec --loadEngine=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/optimized_deployable_shuffleseg_unet_amr_v1.0/1/model.plan --iterations=200
```
🐳 vanilla:
```bash
/usr/src/tensorrt/bin/trtexec --loadEngine=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/deployable_quantized_vanilla_unet_onnx_v2.0/1/model.plan --iterations=200
```
(`which` 가 다른 경로를 알려 주면 그 경로로 바꿈.) 출력 끝의 `Throughput: ... qps` 와 `Latency: ... mean = ... ms` 를 적습니다.

엔진이 어떤 정밀도(INT8/FP16)로 만들어졌는지 보려면 — 모델 설치 스크립트의 `trtexec` 옵션 확인 🐳:
```bash
grep -rn "trtexec\|--int8\|--fp16" $(ros2 pkg prefix isaac_ros_peoplesemseg_models_install)
```

### 5-4. GPU 사용률 (🖥️ 호스트)
```bash
nvidia-smi dmon -s u
```
`sm` 칸 = GPU 계산 사용률(%). 모델을 바꿔 가며 비교 → Ctrl+C 로 끔.

### 5-5. 기록표

| 항목 | vanilla | shuffleseg | 어떻게 잼 |
|---|---|---|---|
| rosbag 사람 비율 (%) | | | 5-1, 터미널 4 |
| rosbag rate (Hz) | | | 5-1 (bag 속도에 묶임) |
| rosbag delay (ms) | | | 5-1 (`--clock` + sim time) |
| Isaac Sim 사람 비율, Worker 2 m (%) | | | 5-2 |
| Isaac Sim rate (Hz) / delay (ms) | | | 5-2 |
| trtexec 평균 지연 (ms) / qps | | | 5-3 |
| GPU 사용률 sm (%) | | | 5-4 |
| 경계 품질 (팔·손·작은 사람) | | | 5-1 터미널 5 스크린샷 |

---

## 6. 로봇에 주는 영향 — 감속·정지 실습과 연결

### 6-1. 같은 거리에서 비율이 다르다 → 정지 거리가 달라진다
강사 PC rosbag 기준 shuffleseg 비율이 vanilla 의 21.0 / 22.3 = **0.94 배**.
사람 픽셀은 거리²에 반비례하므로 ([실습 노트 04](../../../08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/04_Must-Know-Concepts.md) 1절), 같은 `stop_ratio` 를 쓰면
```
멈추는 거리 배율 = √0.94 ≈ 0.97   → vanilla 로 1.50 m 에서 서던 로봇이 shuffleseg 로는 약 1.46 m 에서 섬
```
4 cm 차이라 이 경우는 작지만, **모델을 바꾸면 문턱을 다시 재서 맞추는 습관**이 중요합니다.

### 6-2. 경계가 거칠면 깜빡임이 늘 수 있다
프레임마다 경계가 조금씩 다르게 칠해지면 비율이 더 흔들립니다 → 히스테리시스·연속 프레임 확인의 중요성 ↑ ([04](../../../08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/04_Must-Know-Concepts.md) 3절).
확인법: 로봇과 Worker 를 세워 두고 `ros2 topic echo /person_ratio` 값이 얼마나 흔들리는지 두 모델에서 비교.

### 6-3. 빠르면 반응 시간이 준다 (특히 Jetson)
정지 거리 = 속도 × 반응 시간 + 속도² / (2 × 감속도).
예) 0.5 m/s, 다른 조건이 같고 모델 때문에 반응 시간이 50 ms 줄면 → 0.5 × 0.05 = **2.5 cm** 덜 감.
데스크톱 GPU 에서는 모델 시간 자체가 작아(약 1 ms) 차이가 미미하고, **작은 로봇 컴퓨터에서 Hz 가 낮아질 때** 차이가 커집니다. 마스크가 10 Hz 면 `up_frames=2` 만으로도 0.2 초!

---

## 7. 어떤 모델을 고를까

| 상황 | 추천 | 이유 |
|---|---|---|
| 데스크톱 GPU 로 SIL 실습 | vanilla | 계산 여유가 많으니 정확한 쪽 |
| Jetson 등 로봇 컴퓨터 (HIL, 실제 로봇) | shuffleseg | 다른 일(위치 추정, 경로 계획)과 GPU 를 나눠 써야 함 |
| 카메라 여러 대 | shuffleseg | 카메라 수만큼 계산이 늘어남 |
| 사람의 정확한 윤곽이 중요 (예: 손 근처 작업) | vanilla 또는 더 큰 모델 | 경계 품질 |
| "사람이 있나/대충 얼마나 가깝나"만 필요 (이 실습) | 둘 다 충분 | 비율·문턱 판단은 경계 오차에 크게 민감하지 않음 |

**결정 순서:** ① 지연·Hz 예산 정하기 (정지 거리에서 거꾸로) → ② 그 예산을 만족하는 모델 중 → ③ 가장 정확한 것.

---

## 8. Isaac Sim에서 해 보기 (예제)

### 예제 1 — 같은 자리, 두 모델
🎮 `place_worker.py` 로 Worker 를 2 m 에 고정 → 5-2 대로 모델만 바꿔 `person=` 비교. 1 m, 3 m 도 반복해 표로.

### 예제 2 — 멀리 있는 작은 사람
🎮 Worker 를 6 m, 8 m 로 → 어느 모델이 먼저 사람을 놓치는지 (`classes=[0]` 이 되는 거리).
→ 작은 물체에 약한 가벼운 모델의 특징을 직접 확인.

### 예제 3 — 흔들림 비교
🎮 로봇·Worker 정지 상태에서 🐳 `ros2 topic echo /person_ratio` 를 10 초 → 최대·최소 차이 비교.

### 예제 4 — 감속·정지 주행을 두 모델로
[실습 노트 02](../../../08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/02_Step-by-Step.md) 6단계를 모델만 바꿔 두 번 → 🎮 멈춘 위치(Stage 창의 로봇 Translate) 비교. 6-1 의 계산과 맞는지.

### 예제 5 — 잘못된 설정 일부러 해 보기
shuffleseg 에서 `use_planar_input:=False` 를 **빼고** 실행 → 터미널 2 에 에러가 나는지, 안 나면 `person` 이 어떻게 되는지 → 다시 넣고 비교. 설정 실수가 어떻게 보이는지 경험하기.

---

## 9. 퀴즈

1. 두 모델 중 출력 형식이 다른 것은? → mask_counter 를 고쳐야 하나?
2. 128 → 128 채널 3×3 합성곱의 가중치 수는? depthwise separable 로 바꾸면?
3. 그룹 합성곱만 쓰면 생기는 문제와, 채널 셔플이 그것을 푸는 방법은?
4. shuffleseg 에 `use_planar_input:=False` 를 빼면 어떤 증상이 생기나? 에러가 나나?
5. rosbag 으로 비교했을 때 두 모델의 Hz 가 같게 나온 이유는?
6. 같은 `stop_ratio` 로 shuffleseg 비율이 0.94 배면 멈추는 거리는 몇 배가 되나?

<details><summary>정답</summary>

1. 없음. 둘 다 960×544, 0/1 마스크 → 그대로 씀.
2. 3×3×128×128 = 147,456 / 1,152 + 16,384 = 17,536 (약 1/8.4).
3. 그룹끼리 정보를 못 나눔 → 채널 순서를 섞어 다음 층의 각 그룹이 모든 그룹의 정보를 보게 함.
4. 텐서 모양 에러로 멈추거나, 돌더라도 입력 순서가 뒤섞여 사람을 거의 못 찾음 (`person≈0%`). 어느 쪽인지 예제 5 로 직접 확인.
5. 입력(rosbag 재생)이 약 7 Hz 라서. 모델 속도와 상관없이 입력 속도에 묶임.
6. √0.94 ≈ 0.97 배 (약간 더 가까이 가서 멈춤).
</details>

## 연결된 노트
- [01 분할 기초 (U-Net, IoU)](01_Segmentation-Basics.md) · [02 Isaac ROS · TensorRT](02_Isaac-ROS-and-Acceleration.md) · [03 설치 · 모델](03_Setup-Isaac-ROS-4.0.md) · [04 rosbag 실습](04_Lab-rosbag.md) · [05 Isaac Sim 실습](05_Lab-Isaac-Sim-SIL.md) · [06 mask_counter · sim time](06_Mask-Counter-and-sim-time.md)
- 실습: [사람을 보면 느려지고 멈추는 로봇](../../../08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/README.md)
- 참고: [Isaac ROS image segmentation (GitHub)](https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_image_segmentation) · [Isaac ROS benchmark (GitHub)](https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_benchmark) · [ShuffleSeg 논문 (arXiv:1803.03816)](https://arxiv.org/abs/1803.03816) · [ShuffleNet 논문 (arXiv:1707.01083)](https://arxiv.org/abs/1707.01083) · [NGC PeopleSemSegNet 모델 카드](https://catalog.ngc.nvidia.com/orgs/nvidia/teams/tao/models/peoplesemsegnet)
