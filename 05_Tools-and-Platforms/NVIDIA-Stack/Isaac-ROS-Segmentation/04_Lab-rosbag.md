---
title: "[실습] 녹화 영상(rosbag)으로 영상 분할"
aliases: [rosbag 영상 분할, isaac_ros_examples launch, rqt_image_view]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation
level: 입문
status: growing
source: [개인 학습자료 6-3 녹화 영상(rosbag)으로 영상 분할 (PinkLAB)]
updated: 2026-12-01
---

# [실습] 녹화 영상(rosbag)으로 영상 분할

## 터미널 세 개
| 터미널 | 할 일 | 들어가는 법 |
|---|---|---|
| 1 | 영상 분할 노드 실행 (launch) | [[03_Setup-Isaac-ROS-4.0]]의 컨테이너 터미널 그대로 |
| 2 | rosbag 재생 | 새 터미널 → `isaac-ros activate` |
| 3 | 결과 보기 (`rqt_image_view`) | 새 터미널 → `isaac-ros activate` |
→ 두 번째부터는 이미 떠 있는 컨테이너에 붙는다 ("Attaching to running container"). 같은 컨테이너라 ⑤ apt 설치를 다시 할 필요 없다.

```
 [터미널 2] ros2 bag play ──/image_rect──▶ [터미널 1] 인코더 → TensorRT → U-Net 디코더 ──/unet/...──▶ [터미널 3] rqt_image_view
```

## 1. 터미널 1 — 영상 분할 노드 실행
```bash
ros2 launch isaac_ros_examples isaac_ros_examples.launch.py launch_fragments:=unet \
    interface_specs_file:=${ISAAC_ROS_WS}/isaac_ros_assets/isaac_ros_unet/quickstart_interface_specs.json \
    engine_file_path:=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/deployable_quantized_vanilla_unet_onnx_v2.0/1/model.plan \
    input_binding_names:=['input_1:0']
```
| 조각 | 뜻 |
|---|---|
| `ros2 launch <패키지> <launch 파일>` | 여러 노드를 한 번에 실행 |
| `isaac_ros_examples.launch.py` | 여러 예제 부품(fragment)을 조합하는 **공용 launch** |
| `launch_fragments:=unet` | 그중 **U-Net 분할** 부품을 쓴다 (인코더 + TensorRT + 디코더) |
| `interface_specs_file:=...json` | **입력 영상 크기**(이 rosbag은 1200×632)를 알려 주는 파일. 인코더가 얼마나 줄이고 자를지 정한다 |
| `engine_file_path:=.../model.plan` | [[03_Setup-Isaac-ROS-4.0]] ⑥에서 만든 **TensorRT 엔진** |
| `input_binding_names:=['input_1:0']` | 엔진의 **입력 텐서 이름** (vanilla 모델) |
| 줄 끝 `\` | 다음 줄에 이어서 한 명령 |
| `${ISAAC_ROS_WS}` | 작업 폴더 환경 변수 (컨테이너 안에서는 `/workspaces/isaac_ros-dev`) |
→ 메시지가 많이 지나가고 **`Node was started`가 여러 번** 나오면 준비 완료. 아직 입력이 없어서 아무것도 하지 않는다.

## 2. 터미널 2 — rosbag 재생
```bash
isaac-ros activate
```
```bash
ros2 bag play -l ${ISAAC_ROS_WS}/isaac_ros_assets/isaac_ros_unet/quickstart.bag
```
| 옵션 | 뜻 |
|---|---|
| `-l` (`--loop`) | 끝나면 처음부터 다시 (무한 반복). 끝내려면 `Ctrl+C` |
| (참고) `--clock` | 녹화 시각을 `/clock` 토픽으로 내보낸다 → 지연 측정할 때 필요 ([[06_Mask-Counter-and-sim-time]]) |
| (참고) `-r 0.5` | 0.5배속 재생 |
- rosbag 정보 보기: `ros2 bag info <파일>` → 어떤 토픽이, 몇 개, 몇 초 들어 있나

## 3. 터미널 3 — 결과 보기
```bash
isaac-ros activate
```
```bash
ros2 run rqt_image_view rqt_image_view /unet/colored_segmentation_mask
```
왼쪽 위 드롭다운에서 토픽을 바꿔 가며 본다.
| 토픽 | 보이는 것 |
|---|---|
| `/image_rect` | **입력 영상** (거리를 걷는 사람들) |
| `/unet/colored_segmentation_mask` | **분할 결과** (빨강 = 사람) |
| `/segmentation_image_overlay` | **원본 + 마스크 겹치기** |
| `/unet/raw_segmentation_mask` | 픽셀 값이 0/1이라 **거의 까맣게** 보인다 (계산용. 사람이 볼 용도가 아님) |
- 공식 과정은 "1분쯤 지나면 창이 뜬다"고 하는데, 강사 PC에서는 10여 초 안에 나왔다.
- **관찰 포인트**: 멀리 있는 작은 사람, 겹쳐 걷는 사람까지 분할되나? 들고 있는 **쇼핑백은 대부분 칠해지지 않는다** (사람이 아니니까).

## 4. 토픽 목록으로 파이프라인 확인 (아무 컨테이너 터미널)
```bash
ros2 topic list | grep -E "image_rect|unet|overlay" | grep -v nitros
```
```
/image_rect                              ← 입력
/segmentation_image_overlay              ← 겹치기 결과
/unet/colored_segmentation_mask          ← 출력(색칠)
/unet/raw_segmentation_mask              ← 출력(계산용)
/unet_encoder/converted/image            ┐
/unet_encoder/crop/camera_info           │
/unet_encoder/crop/image                 │ 인코더 단계별 중간 결과
/unet_encoder/image_tensor               │ (크기 조절 → 자르기 → 변환 → 정규화 → 텐서)
/unet_encoder/normalized_tensor          │
/unet_encoder/resize/camera_info         │
/unet_encoder/resize/image               ┘
```
| 명령 조각 | 뜻 |
|---|---|
| `\| grep -E "a\|b\|c"` | a, b, c 중 하나라도 들어간 줄만 |
| `\| grep -v nitros` | `nitros`가 들어간 줄은 **빼고** (NITROS용 짝 토픽 숨기기) |
→ [[02_Isaac-ROS-and-Acceleration]] 2절의 그림과 같은 순서다.

더 들여다보기:
```bash
ros2 topic hz /unet/colored_segmentation_mask      # 1초에 몇 장? (rosbag 재생 속도 ≈ 7 Hz를 따라감)
```
```bash
ros2 node list                                     # 인코더·TensorRT·디코더 노드
```
```bash
ros2 topic info /unet/raw_segmentation_mask -v     # 메시지 형식(sensor_msgs/msg/Image), QoS
```

## 5. 끝내기
터미널 **3 → 2 → 1** 순서로 `Ctrl+C`. 터미널 1은 컨테이너 안에 그대로 둔다 (다음 실습에서 씀).

## 왜 이 단계가 필요했나
같은 입력(rosbag)으로 몇 번이고 돌려서 **분할 소프트웨어 자체가 제대로 동작하는지**만 먼저 확인했다. 다음 단계에서 입력을 Isaac Sim 카메라로 바꾼다 → [[05_Lab-Isaac-Sim-SIL]]
