---
title: 영상 분할 기초 (Image Segmentation)
aliases: [Image Segmentation, 의미 분할, 인스턴스 분할, U-Net, PeopleSemSegNet, SegFormer, SAM]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation
level: 입문
status: growing
source:
  - 개인 학습자료 6-1 영상 분할·Isaac ROS·개발 컨테이너 (PinkLAB, NVIDIA DLI S-OV-31 L5 기반)
  - NVIDIA TAO PeopleSemSegNet 모델 카드, Isaac ROS Image Segmentation 문서
updated: 2026-12-01
---

# 영상 분할 기초

## 1. 분류 · 검출 · 분할 — 무엇이 다른가

![tasks](images/seg_02_tasks.png)
*(이해를 돕기 위한 합성 예시 그림)*

| | 분류 (Classification) | 검출 (Detection) | 의미 분할 (Semantic) | 인스턴스 분할 (Instance) |
|---|---|---|---|---|
| 답 | 사진 한 장에 이름 하나 | 물체마다 네모 상자 | **픽셀마다** 클래스 | 픽셀마다 클래스 + **몇 번째 물체인지** |
| 알 수 있는 것 | 무엇이 있나 | 무엇이, 대략 어디 | 무엇이, **정확히 어느 픽셀** | + 겹친 물체도 하나씩 |
| 예 | "사람 있음" | 사람 3명의 상자 | 사람 픽셀 전부 빨강 | 사람 A 빨강, B 초록, C 노랑 |
| 대표 모델 | ResNet | YOLO, DETR | U-Net, **PeopleSemSegNet**, SegFormer | Mask R-CNN, SAM |

- 오늘 쓰는 **PeopleSemSegNet**은 **의미 분할** 모델이다. 픽셀마다 "사람(1) / 배경(0)"을 정한다.
- 그래서 **사람 두 명이 겹쳐 서 있으면 한 덩어리**로 나온다 (위 그림 세 번째 칸). Isaac Sim 실습(6-4)에서 작업자 두 명이 한 덩어리로 보이다가, 한 명을 옆으로 옮기면 둘로 나뉘는 것이 바로 이 특성이다.

## 2. 로봇은 영상 분할을 어디에 쓰나
| 쓰임 | 설명 |
|---|---|
| 사람 근처에서 감속 | 사람 픽셀이 많거나 가까우면 속도를 줄인다 (6-5의 `SLOW/GO`) → [[AMR-Sensors]] 경고 필드와 같은 생각 |
| 지도에서 사람 빼기 | 사람은 움직이는 물체라 지도(SLAM)에 넣으면 안 된다. 사람 픽셀의 깊이 점을 지운다 |
| 사람과 함께 일하기 | 작업자 위치를 알아 팔이나 로봇이 피하거나 따라간다 |
| 주행 가능 영역 | 바닥·도로 픽셀을 찾아 갈 수 있는 곳 판단 (자율주행) |
| 물체 잡기 | 집을 물체의 정확한 윤곽 → 잡을 위치 계산 (조작) |

> 💡 분할 마스크 + **깊이 카메라**를 합치면 "사람이 **몇 m 앞에** 있다"까지 알 수 있다 → [[Vision-Sensors]]

## 3. 분할 모델은 어떻게 동작하나 (U-Net의 직관)
```
 입력 영상 960×544×3
    │  인코더(줄이기): "무엇이 있나"를 알아내며 크기는 점점 작게
    ▼   960×544 → 480×272 → 240×136 → ... → 작은 특징 지도 (의미는 풍부, 위치는 흐릿)
    │  디코더(키우기): 다시 원래 크기로 늘리며 "어느 픽셀인지"를 되살림
    ▼   + 스킵 연결(skip connection): 인코더의 같은 크기 층에서 세밀한 위치 정보를 받아 옴
 출력: 픽셀마다 [배경 점수, 사람 점수] → 더 큰 쪽(argmax)이 그 픽셀의 클래스
```
- 모양이 **U자**라서 U-Net이다. 원래 의료 영상용으로 2015년에 나와 분할의 기본 구조가 됐다.
- **스킵 연결**이 핵심이다. 줄이는 동안 잃어버린 경계(머리카락, 팔다리 윤곽)를 되살린다.

## 4. PeopleSemSegNet (오늘 쓰는 모델)
| 항목 | 내용 |
|---|---|
| 만든 곳 | NVIDIA (TAO Toolkit으로 학습, NGC에서 배포) |
| 하는 일 | **사람 의미 분할** (실시간) |
| 입력 | RGB 이미지, **960 × 544** (너비 × 높이). 원본 영상은 이 크기로 줄여서 넣는다 |
| 출력 | 픽셀마다 클래스: **0 = 배경, 1 = 사람** |
| 구조 | U-Net 계열 인코더-디코더 |
| 변형 | **Vanilla UNet** (정확도 높음, 무거움) / **ShuffleSeg** (가볍고 빠름, 정확도 조금 낮음, AMR용) |
| 학습 데이터 | 사람 객체 500만 개 이상이 담긴 NVIDIA 자체 데이터 (모델 카드 기준) |
| 실습에서 쓰는 폴더 | `deployable_quantized_vanilla_unet_onnx_v2.0` (양자화된 vanilla), `optimized_deployable_shuffleseg_unet_amr_v1.0` |
| 라이선스 | 받을 때 `--eula`로 **모델 사용 약관에 동의**해야 한다 (직접 읽고 동의) |

## 5. Isaac ROS의 분할 패키지 가족 (Isaac ROS Image Segmentation 저장소)
| 패키지 | 모델 | 특징 |
|---|---|---|
| `isaac_ros_unet` | **U-Net** (PeopleSemSegNet 등) | 오늘 실습. 가볍고 빠름 |
| `isaac_ros_segformer` | **SegFormer** (PeopleSemSegFormer) | 트랜스포머 기반, 더 정확. 후처리는 U-Net 디코더를 같이 씀 |
| `isaac_ros_segment_anything` / `_anything2` | **SAM / SAM 2** | "이 점·이 상자 안의 물체"처럼 **프롬프트**를 주면 무엇이든 분할 (인스턴스 분할) |

## 6. 성능은 어떻게 재나
- **IoU** (Intersection over Union) = 정답과 예측이 겹친 넓이 / 둘을 합친 넓이
  - 예: 정답 사람 픽셀 1000개, 예측 900개, 겹친 것 800개 → IoU = 800 / (1000 + 900 − 800) = 800 / 1100 ≈ **0.73**
- **mIoU**: 클래스별 IoU의 평균
- 로봇에서는 정확도와 함께 **속도(FPS)와 지연(ms)**이 똑같이 중요하다 → [[06_Mask-Counter-and-sim-time]]

## 7. 데이터가 부족하면? 시뮬레이션의 역할
- 분할 모델을 학습하려면 **픽셀 단위 정답(라벨)**이 필요한데, 사람이 칠하기엔 너무 비싸다.
- Isaac Sim은 렌더링할 때 **정답 분할 마스크를 공짜로** 만든다 (Replicator, `semantic_segmentation` 출력) → [[Vision-Sensors]] 7절, [[Synthetic-Data]]
- 사전 학습 모델을 내 환경(창고 작업자 등)에 맞추려면 TAO Toolkit 등으로 **재학습(파인튜닝)**한다.

## 다음
→ [[02_Isaac-ROS-and-Acceleration]]: Isaac ROS, NITROS, TensorRT
