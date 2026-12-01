---
title: "[실습] Isaac Sim 카메라로 영상 분할 — SIL"
aliases: [Isaac Sim 영상 분할, isaac_ros_unet_tensor_rt_isaac_sim, Nova Carter 카메라 분할]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation
level: 입문
status: growing
source: [개인 학습자료 6-4 Isaac Sim 카메라로 영상 분할 — SIL (PinkLAB), Isaac ROS "Tutorial for DNN Image Segmentation with Isaac Sim"]
updated: 2026-12-01
---

# [실습] Isaac Sim 카메라로 영상 분할 — SIL

> **이번 실습의 핵심**: [[04_Lab-rosbag]]과 **같은 분할 노드**에 **입력만 바꾼다** — 녹화 영상 대신 Isaac Sim의 Nova Carter 카메라. 분할 노드는 실제 로봇에서 돌 때와 **한 줄도 다르지 않다.** 이것이 SIL이다 → [[02_SIL]]

```
 [호스트] Isaac Sim 5.1 ─ Nova Carter 카메라 ─/front_stereo_camera/left/image_rect_color─▶ [컨테이너] 분할 노드 ─▶ /unet/...
          (--network host + 같은 ROS_DOMAIN_ID 라서 호스트 토픽이 컨테이너에서 그대로 보임)
```

## 공식 과정과 다른 점 (Isaac Sim 4.2 → 5.1)
| | 공식 과정 (4.2) | 이 실습 (5.1) |
|---|---|---|
| Isaac Sim 실행 | `~/.local/share/ov/pkg/isaac-sim-4.2.0` + ROS 2 Humble 브리지 경로를 직접 지정 | 시스템 ROS 2 Jazzy를 `source`하고 `isaac-sim.sh` |
| 예제 메뉴 | Isaac Examples > ROS2 > Isaac ROS > Sample Scene | **Window > Examples > Robotics Examples** 창 |
| 모델 폴더 이름 | `deployable_quantized_vanilla_unet_v2.0` | `..._unet_onnx_v2.0` |

## 1. Isaac Sim 띄우기 — 호스트 터미널 4
```bash
source /opt/ros/jazzy/setup.bash
```
```bash
~/nvidia_dli/isaacsim/isaac-sim.sh
```
- 컨테이너 터미널 1 (6-3의 launch는 `Ctrl+C`로 끈 상태)은 그대로 둔다.
- `ROS_DOMAIN_ID`는 `~/.bashrc`에 넣어 두었으므로 Isaac Sim과 컨테이너가 **같은 번호**를 쓴다 (`isaac-ros activate`가 호스트 값을 컨테이너로 넘김).

## 2. Isaac ROS 예제 장면 열기
1. **Window > Examples > Robotics Examples**
2. 아래 Robotics Examples 창에서 **ROS2** 왼쪽 `+`를 눌러 펼치기
3. **ISAAC ROS** 고르기
4. 가운데 **Sample Scene** 고르기
5. 오른쪽 **Load Sample Scene** → 약 30초 (처음엔 창고 에셋을 받느라 더 걸린다. 아래 상태 줄의 진행이 멈출 때까지 기다린다)
6. 장면: **창고 · 지게차 · 작업자 두 명(Worker, Worker_2) · Nova Carter**
   - `Nova_Carter_ROS`: 카메라·라이다의 ROS 2 그래프가 **이미 들어 있는** 로봇 → [[90_Isaac-SIL-HIL]] 2절 OmniGraph
   - 둘러보기: 오른쪽 버튼을 누른 채 W/A/S/D, 휠로 확대

## 3. 토픽 확인 — 컨테이너 터미널 1
```bash
ros2 topic list
```
| 상태 | 보이는 토픽 |
|---|---|
| ⏹ 멈춤 | 기본 토픽 2개뿐 (`/parameter_events`, `/rosout`) |
| ▶ Play | 카메라 · 라이다 · IMU · **`/clock`** 토픽이 나타난다 |
- 분할에 쓸 토픽: **`/front_stereo_camera/left/image_rect_color`** (앞 스테레오 카메라의 왼쪽, **1920 × 1200**)
- 확인: `ros2 topic hz /front_stereo_camera/left/image_rect_color` (큰 영상이라 `ros2 topic hz` 자체가 못 따라가 실제보다 낮게 나올 수 있다)

## 4. 영상 분할 실행 — 컨테이너 터미널 1
```bash
ros2 launch isaac_ros_unet isaac_ros_unet_tensor_rt_isaac_sim.launch.py \
    engine_file_path:=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/deployable_quantized_vanilla_unet_onnx_v2.0/1/model.plan \
    input_binding_names:=['input_1:0']
```
| 6-3과 비교 | 6-3 (rosbag) | 6-4 (Isaac Sim) |
|---|---|---|
| launch | `isaac_ros_examples.launch.py launch_fragments:=unet` | `isaac_ros_unet_tensor_rt_isaac_sim.launch.py` |
| 입력 토픽 | `/image_rect` (1200×632) | `/front_stereo_camera/left/image_rect_color` (1920×1200) — launch 안에 이미 정해져 있음 |
| 입력 크기 알려 주기 | `interface_specs_file` | launch 안에 정해져 있음 |
| 엔진 · 바인딩 이름 | 같음 | 같음 |
| `/segmentation_image_overlay` | 나옴 | 강사 PC에서는 안 나옴 → 마스크와 입력을 따로 본다 |

## 5. 결과 보기 — 컨테이너 터미널 3
```bash
ros2 run rqt_image_view rqt_image_view /front_stereo_camera/left/image_rect_color
```
- 먼저 **로봇 카메라 입력**을 보고, 왼쪽 위 칸을 **`/unet/colored_segmentation_mask`**로 바꾼다.
- 처음 장면에서는 **두 작업자가 겹쳐 한 덩어리**로 칠해진다 → 의미 분할의 특성 ([[01_Segmentation-Basics]] 1절)

## 6. 사람을 옮겨 보기 (동적 시험 = SIL의 힘)
1. Stage에서 **Worker** 클릭 → 뷰포트에서 **`W`** (이동 도구)
   - 화살표 손잡이: **빨강 = X, 초록 = Y** 방향
   - Worker는 Property에 Translate 칸이 없다 (위치를 4×4 행렬로 가진 캐릭터) → 뷰포트에서 손잡이를 끈다 → [[01_Frames-and-Rotations]] (동차 변환 행렬)
2. **초록(Y) 화살표**를 끌어 옆으로 약 1.2 m
3. 마스크가 **두 사람으로 나뉜다**
4. **Play 중에 옮겨도** 마스크가 곧바로 따라온다
5. 다른 위치에서도 시험: 다른 작업자 뒤, **지게차 앞**, **로봇 바로 앞** → 사람이 아닌 것(지게차·상자)은 칠해지지 않는지 본다
6. **Stop** → 카메라 토픽이 더 나오지 않으므로 마스크도 멈춘다 (`ros2 topic hz /unet/colored_segmentation_mask`가 아무것도 못 받음). 다시 Play하면 이어진다.

### 이것이 SIL
| rosbag (6-3) | Isaac Sim (6-4) |
|---|---|
| 정해진 장면뿐 | 사람 수 · 위치 · **조명** · 로봇 경로를 마음대로 |
| 재현성 최고 | 극단 상황을 만들 수 있음 (역광, 어둠, 많은 사람, 가려짐) |
- 분할 노드와 엔진 파일은 그대로이고 **입력 토픽만** 바뀌었다.
- 실제 Nova Carter에서도 **같은 토픽 이름**의 카메라 영상을 받으면 그대로 돈다.

### 더 해 볼 것 (극단 상황 시험)
- 조명 바꾸기: Stage의 Light 세기를 낮춰 어둡게 → 분할이 얼마나 버티나
- 작업자를 카메라에서 아주 멀리 / 아주 가까이 (일부만 보이게)
- 작업자 여러 명을 겹치게 → 의미 분할의 한계 확인
- 결과를 [[06_Mask-Counter-and-sim-time]]의 노드로 **숫자로** 기록

## 7. 끝내기
rqt (`Ctrl+C`) → launch (`Ctrl+C`) → Isaac Sim **Stop**. 컨테이너 터미널 1은 다음 실습(6-5)에서 다시 쓴다.

## 참고 자료
- Isaac ROS — Tutorial for DNN Image Segmentation with Isaac Sim: https://nvidia-isaac-ros.github.io/concepts/segmentation/unet/tutorial_isaac_sim.html
