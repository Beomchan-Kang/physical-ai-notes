---
title: Isaac ROS 영상 분할 — 기초 용어 (초보자용)
aliases: [영상 분할 용어, Isaac ROS 용어]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation
level: 입문
status: growing
updated: 2026-12-01
---

# 기초 용어 (모르는 말이 나오면 여기로)

## 1. 영상 분할(AI) 용어
| 용어 | 쉬운 말 | 정확한 뜻 | 예 |
|---|---|---|---|
| **영상 분할 (Image Segmentation)** | 픽셀마다 이름표 붙이기 | 이미지의 **모든 픽셀**에 클래스를 정해 주는 작업 | 이 픽셀은 사람, 저 픽셀은 배경 |
| **의미 분할 (Semantic)** | 종류만 구분 | 같은 클래스면 같은 값 (사람 두 명이 겹치면 한 덩어리) | PeopleSemSegNet |
| **인스턴스 분할 (Instance)** | 종류 + 몇 번째인지 | 같은 사람이라도 사람 A, 사람 B를 따로 구분 | Mask R-CNN, SAM |
| **파놉틱 분할 (Panoptic)** | 둘 다 | 배경(하늘·바닥)은 의미 분할, 물체(사람·차)는 인스턴스 분할 | — |
| **클래스 (Class)** | 이름표 종류 | 모델이 구분하는 범주. 번호로 표시 | 0 = 배경, 1 = 사람 |
| **마스크 (Mask)** | 칠한 그림 | 픽셀 값이 클래스 번호인 이미지 | `/unet/raw_segmentation_mask` |
| **모델 (Model)** | 학습된 두뇌 | 데이터로 학습한 신경망과 그 가중치 | PeopleSemSegNet |
| **사전 학습 모델 (Pre-trained)** | 이미 공부한 두뇌 | 다른 사람이 큰 데이터로 미리 학습해 둔 모델 | NVIDIA NGC에서 받음 |
| **추론 (Inference)** | 시험 보기 | 학습이 끝난 모델에 새 입력을 넣어 답을 얻는 것 | 영상 → 마스크 |
| **U-Net** | U자 모양 신경망 | 이미지를 줄여 가며 특징을 뽑고(인코더) 다시 키워 픽셀 단위 답을 만드는(디코더) 분할 모델 구조 | PeopleSemSegNet의 구조 |
| **텐서 (Tensor)** | 숫자 상자 | 여러 차원의 숫자 배열. 이미지는 (높이, 너비, 채널) 텐서 | 544 × 960 × 3 |
| **전처리 (Preprocessing)** | 입력 손질 | 모델이 원하는 크기·형식·범위로 이미지를 바꾸는 것 | 크기 조절, 정규화 |
| **정규화 (Normalization)** | 숫자 범위 맞추기 | 픽셀 값(0~255)을 모델이 학습할 때 쓴 범위(예: 0~1)로 바꾸는 것 | — |
| **후처리 (Postprocessing)** | 결과 손질 | 모델이 낸 숫자를 사람이 쓰기 좋은 형태로 바꾸는 것 | 확률 → 클래스 번호 → 색칠 |
| **IoU / mIoU** | 겹친 정도 | 정답 영역과 예측 영역의 (교집합 / 합집합). 분할 성능 지표 | IoU 0.8 = 80% 겹침 |

## 2. 가속(속도) 관련 용어
| 용어 | 쉬운 말 | 정확한 뜻 |
|---|---|---|
| **Isaac ROS** | NVIDIA판 ROS 2 가속 패키지 모음 | GPU로 빠르게 돌도록 만든 ROS 2 패키지들 (분할, 검출, 깊이, SLAM…) |
| **GPU 메모리 / CPU 메모리** | 그래픽카드의 책상 / 본체의 책상 | 따로 있어서, 둘 사이에 데이터를 옮기려면 복사 시간이 든다 |
| **NITROS** | GPU 안에서 바로 넘기기 | NVIDIA Isaac Transport for ROS. Isaac ROS 노드끼리 데이터를 **GPU 메모리에 둔 채** 넘겨서 복사를 없앤다 |
| **Zero-copy** | 복사 없이 넘기기 | 데이터 자체가 아니라 "어디 있는지(주소)"만 넘기는 것 |
| **ONNX** | 모델 표준 파일 | 어떤 프레임워크(PyTorch 등)에서 만든 모델이든 저장할 수 있는 공용 형식 (`model.onnx`) |
| **TensorRT** | NVIDIA 모델 최적화기 | ONNX 모델을 **내 GPU에 맞게** 최적화한 실행 파일(엔진)로 바꿔 빠르게 추론 |
| **엔진 (Engine, `.plan`)** | 내 GPU 전용 실행 파일 | TensorRT가 만든 결과물. **GPU 종류·TensorRT 버전에 묶여** 다른 PC로 복사해 쓰면 안 된다 |
| **trtexec** | 엔진 만드는 명령 | ONNX → 엔진 변환·성능 측정 도구. 성공하면 `&&&& PASSED` |
| **양자화 (Quantization, INT8/FP16)** | 숫자를 짧게 | 32비트 소수 대신 16비트·8비트로 계산해 빠르고 가볍게 (정확도는 조금 손해) |
| **Binding name** | 모델 입구 이름 | 엔진의 입력·출력 텐서 이름 (`input_1:0`). launch 인자로 맞춰 줘야 한다 |
| **CUDA** | GPU 프로그래밍 플랫폼 | GPU에서 계산을 돌리는 NVIDIA의 기반 기술 |

## 3. ROS 2·실습 도구 용어
| 용어 | 쉬운 말 | 정확한 뜻 |
|---|---|---|
| **rosbag (`ros2 bag`)** | ROS 토픽 녹화 파일 | 토픽 메시지를 시간과 함께 저장. 다시 재생하면 그때 그 메시지가 그대로 나온다 |
| **launch 파일** | 여러 노드 한 번에 실행 | 노드·파라미터를 묶어 실행하는 파이썬 파일 (`ros2 launch 패키지 파일.launch.py`) |
| **launch 인자** | 실행 옵션 | `이름:=값` 꼴. 예: `engine_file_path:=...` |
| **Composable node / Component container** | 한 프로세스 안의 여러 노드 | 노드 여러 개를 한 프로그램(`component_container_mt`) 안에 담아 메모리 공유·복사 감소 (NITROS가 이 구조를 쓴다) |
| **interface_specs_file** | 입력 영상 크기 안내서 | rosbag의 영상 크기(1200×632) 등을 알려 주는 JSON 파일 |
| **rqt_image_view** | 이미지 토픽 보기 창 | 이미지 토픽을 골라 화면에 띄우는 GUI 도구 |
| **`header.stamp`** | 촬영 시각 도장 | 메시지 데이터가 만들어진(카메라가 찍은) 시각 |
| **sim time / `use_sim_time`** | 시뮬레이션 시계 | 노드가 실제 시계 대신 `/clock` 토픽의 시각을 쓰게 하는 설정 → [[01_ROS2-Basics]] |
| **Dev container (개발 컨테이너)** | 개발용 Docker 상자 | Isaac ROS가 권장하는 개발 환경. CUDA·TensorRT·ROS 2가 맞춰져 있다 → [[90_Docker-for-Robotics]] |
| **isaac-ros CLI** | Isaac ROS 명령 도구 | Isaac ROS 4.0의 `isaac-ros activate` 등. 컨테이너를 만들고 들어가게 해 준다 |
| **`ISAAC_ROS_WS`** | 작업 폴더 이름표 | Isaac ROS가 작업 폴더를 찾는 환경 변수 |
| **NGC** | NVIDIA의 모델·컨테이너 창고 | catalog.ngc.nvidia.com. PeopleSemSegNet 같은 모델을 내려받는 곳 |
| **TAO Toolkit** | NVIDIA 모델 재학습 도구 | 사전 학습 모델을 내 데이터로 다시 학습(전이 학습)하는 도구 |

## 다음
→ [[01_Segmentation-Basics]]: 영상 분할 개념
