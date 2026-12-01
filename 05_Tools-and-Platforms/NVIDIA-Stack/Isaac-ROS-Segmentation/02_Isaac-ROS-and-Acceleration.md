---
title: Isaac ROS와 가속 기술 (NITROS, TensorRT)
aliases: [Isaac ROS, NITROS, TensorRT, ONNX, model.plan, DNN Image Encoder]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation
level: 입문~중급
status: growing
source:
  - 개인 학습자료 6-1 (PinkLAB)
  - Isaac ROS 문서 (NITROS 개념, Image Segmentation), NVIDIA 기술 블로그 (NITROS)
updated: 2026-12-01
---

# Isaac ROS와 가속 기술

## 1. Isaac ROS란?
- ROS 2는 여러 **노드**가 **토픽**을 주고받는 구조다. 영상 분할도 "영상 받기 → 전처리 → 추론 → 후처리" 노드로 나뉜다.
- **Isaac ROS** = 이런 ROS 2 노드들이 **NVIDIA GPU를 최대한 활용해 빠르게** 돌도록 만든 패키지 모음이다.
  - 물체 검출, 분할, 깊이 추정(스테레오), Visual SLAM, 자세 추정(FoundationPose) 등
- 버전: **Isaac ROS 4.0** = ROS 2 **Jazzy**, CUDA 13, TensorRT 10, Isaac Sim 5.1과 짝 (이 과정에서 사용). 3.x는 Humble.
- PC(x86)와 **Jetson**에서 같은 패키지가 돈다 → SIL(PC)과 HIL(Jetson)에 같은 소프트웨어 → [[03_HIL]]

## 2. 영상 분할 파이프라인 (노드가 이어진 모양)

![pipeline](images/seg_01_pipeline.png)

| 단계 | 노드 (패키지) | 하는 일 | 실습에서 보이는 토픽 |
|---|---|---|---|
| ① 입력 | (카메라 / rosbag / Isaac Sim) | RGB 영상 발행 | `/image_rect` (rosbag, 1200×632), `/front_stereo_camera/left/image_rect_color` (Isaac Sim, 1920×1200) |
| ② 인코더 | DNN Image Encoder | 크기 조절 → 자르기 → 색 변환 → **정규화** → 이미지를 **텐서**로 (960×544) | `/unet_encoder/resize/image`, `/crop/image`, `/converted/image`, `/normalized_tensor`, `/image_tensor` |
| ③ 추론 | TensorRT 노드 (`isaac_ros_tensor_rt`) | PeopleSemSegNet 엔진(`model.plan`)으로 GPU 추론 | (텐서 토픽) |
| ④ 디코더 | U-Net 디코더 (`isaac_ros_unet`) | 픽셀마다 점수 → 클래스 번호, 색칠 | `/unet/raw_segmentation_mask`, `/unet/colored_segmentation_mask` |
| (+) 겹치기 | (예제 launch) | 원본 + 마스크 합성 | `/segmentation_image_overlay` |

> 실습(6-3)에서 `ros2 topic list | grep -E "image_rect|unet|overlay" | grep -v nitros`로 보이는 토픽이 위 순서 그대로다.

## 3. NITROS — GPU 안에서 바로 넘기기
### 문제: 보통 ROS 2는 복사를 많이 한다
```
 일반 ROS 2:   노드 A ─(CPU 메모리로 복사)─▶ 노드 B ─(GPU로 복사)─ 계산 ─(CPU로 복사)─▶ 노드 C ...
               1920×1200 RGB ≈ 6.9 MB를 노드마다 복사 → 느리다
```
### 해결: NITROS (NVIDIA Isaac Transport for ROS)
```
 Isaac ROS:    인코더 ══(GPU 메모리 주소만 넘김)══▶ TensorRT ══▶ 디코더      ← 복사 없음(zero-copy)
```
- ROS 2의 표준 기능 두 가지를 NVIDIA가 구현한 것이다.
  - **Type adaptation (REP-2007)**: 노드가 ROS 메시지 대신 **가속기에 맞는 형식**(GPU 텐서)으로 데이터를 다룬다.
  - **Type negotiation (REP-2009)**: 노드끼리 "나는 이런 형식을 지원해"를 알리고 **가장 좋은 형식을 고른다.**
- **조건**: zero-copy는 NITROS 노드들이 **같은 프로세스**(component container) 안에 있어야 된다. 그래서 launch가 노드들을 `component_container_mt` 하나에 담는다.
- **바깥 노드와의 호환**: `rqt_image_view`, 우리가 짠 파이썬 노드(`mask_counter.py`)는 NITROS를 몰라도 된다. NITROS가 **보통 ROS 2 메시지로도** 같이 내보내 주기 때문이다. `/nitros`가 붙은 짝 토픽은 NITROS용 통로다.

## 4. TensorRT — 이 GPU에 맞게 모델 바꾸기
```
 학습(PyTorch/TAO) ──▶ model.onnx (공용 형식) ──(TensorRT, trtexec)──▶ model.plan (이 GPU 전용 엔진)
                       NGC에서 받음                  실습 6-2에서 PC마다 한 번          추론에 사용
```
| | ONNX (`model.onnx`) | TensorRT 엔진 (`model.plan`) |
|---|---|---|
| 정체 | 모델 구조 + 가중치의 **공용 형식** | ONNX를 **내 GPU에 맞게 최적화**한 실행 파일 |
| 이식성 | 어디서나 읽힘 | **GPU 종류 + TensorRT 버전에 묶임** |
| 속도 | 기준 | 훨씬 빠름 (층 합치기, 정밀도 낮추기, 커널 선택) |
- TensorRT가 하는 최적화 예: 여러 층을 하나로 합치기(layer fusion), **FP16/INT8**로 계산(양자화), 내 GPU에 가장 빠른 계산 방법 고르기
- ⚠️ 다른 PC에서 만든 `model.plan`을 복사해 쓰면 안 된다. 강사 PC(RTX 5060 Ti)에서 만든 엔진은 다른 GPU에서 실패하거나 느리다 → **각자 만든다.**
- 엔진 만들기에 걸린 시간 (학습자료): 강사 PC에서 두 모델 합쳐 1분 36초 (공식 과정 "약 5분")
- 엔진을 만들면 `&&&& PASSED`가 나오면 성공이다.

### launch에 넘기는 엔진 관련 인자
| 인자 | 뜻 | vanilla | shuffleseg |
|---|---|---|---|
| `engine_file_path` | 만든 엔진 파일 경로 | `.../deployable_quantized_vanilla_unet_onnx_v2.0/1/model.plan` | `.../optimized_deployable_shuffleseg_unet_amr_v1.0/1/model.plan` |
| `input_binding_names` | 엔진의 입력 텐서 이름 (모델마다 다름) | `['input_1:0']` | `['input_2']` |
| `use_planar_input` | 텐서 배치 방식 (채널 먼저 CHW vs 나중 HWC) | 기본값 | `False` |
→ 이름이 틀리면 "binding을 찾을 수 없다"는 에러가 난다. 모델 카드나 `trtexec` 출력에서 확인한다.

## 5. 왜 Docker 개발 컨테이너인가
- Isaac ROS 4.0은 **CUDA 13 · TensorRT 10**을 쓴다. 9일차 Isaac Lab(PyTorch) 등과 버전이 섞이지 않게 **Docker 컨테이너 안에서** 쓴다 (공식 권장).
- 컨테이너 개념: [[01_About-Docker]], 로봇용 옵션: [[90_Docker-for-Robotics]]
- 실습 설정: [[03_Setup-Isaac-ROS-4.0]]

## 6. 녹화 데이터(rosbag)로 먼저 시험하는 이유 (DLI L6)
1. **rosbag** = ROS 2 토픽을 녹화한 파일. 재생하면 **그때 그 메시지가 똑같이** 나온다.
2. 같은 입력으로 몇 번이고 시험할 수 있다 → 시뮬레이션·실제 로봇 문제와 섞이지 않게 **소프트웨어만 먼저 검증**
3. 그다음 입력만 **Isaac Sim 카메라로 바꾸면**(L7) 사람 위치·조명·로봇 움직임을 마음대로 바꿔 시험할 수 있다 = **SIL** → [[02_SIL]]
```
 1단계: rosbag (고정된 입력)  ──▶  2단계: Isaac Sim (바꿀 수 있는 입력, SIL)  ──▶  (7일차) HIL: 다른 컴퓨터에서
          같은 분할 노드                      같은 분할 노드, 입력 토픽만 다름
```

## 참고 자료
- Isaac ROS — NITROS 개념: https://nvidia-isaac-ros.github.io/concepts/nitros/index.html
- NVIDIA 블로그 — Improve Perception Performance with NITROS: https://developer.nvidia.com/blog/improve-perception-performance-for-ros-2-applications-with-nvidia-isaac-transport-for-ros/
- Isaac ROS Image Segmentation: https://nvidia-isaac-ros.github.io/repositories_and_packages/isaac_ros_image_segmentation/index.html
- DLI — Foundations of Image Segmentation, ROS 2, and Isaac ROS: https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-sim/latest/developing-robots-with-sil-in-isaac-sim/05-foundations-of-image-segmentation-ros-2-and-isaac-ros.html
