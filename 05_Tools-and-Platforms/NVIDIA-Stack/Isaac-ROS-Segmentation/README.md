# Isaac ROS 영상 분할 (Image Segmentation)

> 로봇 카메라 영상을 받아 **AI로 사람 픽셀을 찾는다** (PeopleSemSegNet + Isaac ROS U-Net).
> 같은 분할 노드를 **① 녹화 영상(rosbag) → ② Isaac Sim 카메라(SIL)** 순서로 시험하고, 결과를 **내 노드로 숫자로** 만든다.
> 기준: Isaac ROS **4.0** · ROS 2 **Jazzy** · Isaac Sim **5.1** · Ubuntu 24.04 · Docker 개발 컨테이너

![pipeline](images/seg_01_pipeline.png)

## 읽는 순서
| # | 노트 | 내용 |
|---|---|---|
| 0 | [00_Terms.md](00_Terms.md) | **용어 사전**: 의미/인스턴스 분할, 마스크, U-Net, 텐서, ONNX, TensorRT, 엔진, NITROS, rosbag, launch… |
| 1 | [01_Segmentation-Basics.md](01_Segmentation-Basics.md) | 분류·검출·분할 비교(그림), 로봇에서의 쓰임, U-Net 원리, **PeopleSemSegNet**, Isaac ROS 분할 패키지(U-Net·SegFormer·SAM), IoU |
| 2 | [02_Isaac-ROS-and-Acceleration.md](02_Isaac-ROS-and-Acceleration.md) | Isaac ROS, **파이프라인 노드와 토픽**, **NITROS**(zero-copy), **TensorRT**(onnx → plan), 왜 rosbag 먼저인가 |
| 3 | [03_Setup-Isaac-ROS-4.0.md](03_Setup-Isaac-ROS-4.0.md) | [실습 6-2] Docker·Toolkit → Isaac ROS CLI → `isaac-ros activate` → 패키지 → 모델·엔진 (명령 한 줄씩 설명) |
| 4 | [04_Lab-rosbag.md](04_Lab-rosbag.md) | [실습 6-3] 녹화 영상으로 분할, 터미널 3개, 토픽으로 파이프라인 확인 |
| 5 | [05_Lab-Isaac-Sim-SIL.md](05_Lab-Isaac-Sim-SIL.md) | [실습 6-4] Isaac Sim Nova Carter 카메라로 분할, 사람 옮기며 동적 시험 = **SIL** |
| 6 | [06_Mask-Counter-and-sim-time.md](06_Mask-Counter-and-sim-time.md) | [실습 6-5] **mask_counter.py**(사람 비율·Hz·지연·SLOW/GO), **sim time과 지연**, shuffleseg 비교 |
| 7 | [07_FAQ-and-Quiz.md](07_FAQ-and-Quiz.md) | 자주 묻는 질문 9개, 막힐 때 확인 표, 퀴즈 10문제(정답 포함) |
| 8 | [08_Model-Comparison-vanilla-vs-shuffleseg.md](08_Model-Comparison-vanilla-vs-shuffleseg.md) | [6-5 해 볼 것 2] **vanilla U-Net vs ShuffleSeg**: 그룹 합성곱·depthwise·채널 셔플 이론, `use_planar_input`(NCHW/NHWC), 알려진 숫자, 터미널별 비교 방법(rosbag·Isaac Sim·trtexec), 정지 거리에 주는 영향 |

## 코드 ([code/](code/))
| 파일 | 역할 | 실행 |
|---|---|---|
| `mask_counter.py` | 분할 마스크 → 사람 비율·Hz·지연, `/speed_hint`(SLOW/GO) 발행 | Isaac ROS 컨테이너에서 `python3 mask_counter.py --ros-args -p use_sim_time:=true` |
| `fake_mask_publisher.py` | **GPU 없이 연습**용 가짜 마스크 발행 | `python3 fake_mask_publisher.py` (ROS 2 Jazzy) |
| `make_figures.py` | 이 폴더의 그림 2장 생성 | `.venv/bin/python <경로>` |
| `make_model_figures.py` | 모델 비교 노트(08)의 그림 3장 생성 | `.venv/bin/python <경로>` |
> ✅ `mask_counter.py` + `fake_mask_publisher.py`는 `ros:jazzy-ros-core` Docker 컨테이너에서 실제로 실행해 확인했다 (결과: [06](06_Mask-Counter-and-sim-time.md) 3절).

## 연결된 노트
- **이어지는 실습**: [사람을 보면 느려지고 멈추는 로봇 (6-5 해 볼 것 확장)](../../../08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/README.md) — `/speed_hint` 를 `/cmd_vel` 로 이어 자동 감속·정지
- SIL·HIL 개념: [../../../04_Simulation-and-Data/SIL-HIL/](../../../04_Simulation-and-Data/SIL-HIL/)
- Docker: [../../Docker/](../../Docker/) · ROS 2 기초: [../../ROS2/01_ROS2-Basics.md](../../ROS2/01_ROS2-Basics.md)
- 센서와 분할 출력 이미지: [../../../02_Robotics-Core/Perception/Vision-Sensors.md](../../../02_Robotics-Core/Perception/Vision-Sensors.md)

## 필수 참고 자료
| 자료 | 왜 보나 |
|---|---|
| [NVIDIA DLI — Developing Robots with SIL in Isaac Sim](https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-sim/latest/developing-robots-with-sil-in-isaac-sim/index.html) | 이 실습의 원래 공식 과정 (L5~L8) |
| [DLI — Foundations of Image Segmentation, ROS 2, and Isaac ROS](https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-sim/latest/developing-robots-with-sil-in-isaac-sim/05-foundations-of-image-segmentation-ros-2-and-isaac-ros.html) | 개념 편 |
| [Isaac ROS Image Segmentation](https://nvidia-isaac-ros.github.io/repositories_and_packages/isaac_ros_image_segmentation/index.html) | U-Net·SegFormer·SAM 패키지 문서 |
| [Tutorial: DNN Image Segmentation with Isaac Sim](https://nvidia-isaac-ros.github.io/concepts/segmentation/unet/tutorial_isaac_sim.html) | 6-4 실습의 공식 튜토리얼 |
| [Isaac ROS — NITROS](https://nvidia-isaac-ros.github.io/concepts/nitros/index.html) | NITROS 원리와 제약 |
| [Isaac ROS Getting Started](https://nvidia-isaac-ros.github.io/getting_started) | 설치·개발 환경 |
| [NGC — PeopleSemSegNet 모델 카드](https://catalog.ngc.nvidia.com/orgs/nvidia/teams/tao/models/peoplesemsegnet) | 입력 크기, 클래스, 변형 모델 |
| [TAO — PeopleSemSegNet 문서](https://docs.nvidia.com/tao/tao-toolkit/text/model_zoo/cv_models/peoplesemsegnet.html) | 모델 구조, 재학습 |
| [GitHub — isaac_ros_image_segmentation](https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_image_segmentation) | 소스 코드, launch 파일 |
