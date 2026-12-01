---
title: 로봇·모빌리티의 비전 센서 (Vision Sensors)
aliases: [비전 센서, 카메라 종류, RGB-D, LiDAR, 열화상, 이벤트 카메라, Sensor Fusion]
category: 02_Robotics-Core/Perception
level: 입문~중급
status: growing
source:
  - 사용자 메모 (2026-11-29, 5가지 비전 시스템 요약)
  - 공개 문서·제조사 자료 (본문 하단 참고 자료)
  - 예시 이미지: scripts/render_vision_sensors.py 로 직접 생성한 시뮬레이션
updated: 2026-11-29
---

# 로봇·모빌리티의 비전 센서

## 한 줄 정의
로봇과 자율주행 모빌리티는 **RGB 카메라, 깊이(Depth) 카메라, LiDAR, 열화상 카메라, 이벤트 카메라** 같은 센서를 목적에 맞게 **조합(Sensor Fusion)**해서 주변을 인식하고 사물을 구분한다.

## 한눈에 보기: 같은 장면을 센서별로 보면

![같은 장면을 8가지 방식으로 본 결과](images/00_overview.png)

> ⚠️ 이 노트의 그림은 **실제 센서 촬영본이 아니다.** 원리를 보여 주려고 하나의 3D 장면(자동차, 보행자, 콘, 상자, 벽, 건물)을 직접 시뮬레이션해서 만든 **예시 이미지**다.
> 생성 코드: [scripts/render_vision_sensors.py](scripts/render_vision_sensors.py)
> 다시 그리기 (Ubuntu): 저장소 최상위에서 `./tools/setup_linux.sh` 한 번 → `.venv/bin/python 02_Robotics-Core/Perception/scripts/render_vision_sensors.py` · 실제 시뮬레이터(Isaac Sim/Lab) 출력은 [7장](#7-시뮬레이터에서는-어떻게-보이나-isaac-simlab) 참고

---

## 1. RGB 카메라 (단안 · 스테레오)

사람의 눈처럼 빛의 삼원색(R·G·B)을 받아 **색상, 질감, 형태, 글자(표지판·신호등)**를 가장 직관적으로 파악하는 핵심 센서다.

### 작동 방식
| 종류 | 원리 | 얻는 정보 |
|---|---|---|
| **단안(Monocular)** | 렌즈 하나로 2D 영상 | 색·형태. 거리는 직접 알 수 없음 (AI로 추정만 가능 → Monocular Depth Estimation) |
| **스테레오(Stereo)** | 카메라 두 대를 나란히(기준선 B) 두고 **양안 시차(disparity)** 계산 | 색 + 거리 |
| 어안(Fisheye)·서라운드 뷰 | 화각 180° 안팎의 광각 렌즈 여러 대 | 차량 주변 360° 영상 (주차 보조 등) |

스테레오 거리 공식:
$$Z = \frac{f \cdot B}{d}$$
($Z$: 거리, $f$: 초점거리[픽셀], $B$: 두 카메라 사이 거리, $d$: 시차[픽셀])
→ **멀수록 시차가 작아져 거리 오차가 급격히 커진다.** 기준선 B를 넓히면 먼 거리 정확도가 좋아진다.

### 인식 결과물
RGB 영상 위에 AI 모델이 결과를 덧그린 형태로 나온다.

| 출력 | 설명 | 대표 모델 |
|---|---|---|
| **바운딩 박스(Detection)** | 사물의 종류와 위치를 사각형으로 표시 | YOLO 계열, DETR |
| **시맨틱 분할(Semantic Segmentation)** | 픽셀마다 클래스(도로, 사람, 차 등)를 칠함 | DeepLab, SegFormer |
| **인스턴스 분할(Instance Segmentation)** | 같은 클래스라도 **개체별로** 구분 | Mask R-CNN, SAM 계열 |
| **6D 포즈** | 물체의 3D 위치+회전 (로봇 팔이 집을 때) | FoundationPose 등 |

| 원본 RGB | 2D 검출 (Bounding Box) |
|---|---|
| ![RGB](images/01_rgb.png) | ![Detection](images/02_rgb_detection.png) |

| 시맨틱 분할 | 스테레오: 좌·우 영상과 시차 맵 |
|---|---|
| ![Segmentation](images/03_segmentation.png) | ![Stereo](images/04_stereo_disparity.png) |

- 시차 맵에서는 **가까운 곳이 밝고(시차 큼), 먼 곳이 어둡다.** 하늘처럼 질감이 없거나 무한히 먼 곳은 값을 구할 수 없다.

### 장단점
- ✅ 저렴하고, 사물 **종류**와 표지판·신호등 **색**을 알아보는 데 가장 뛰어나다. AI 모델과 학습 데이터가 가장 많다.
- ❌ 야간, 역광, 비·안개에 약하다. 단안은 거리를 모르고, 스테레오도 먼 거리 정확도가 낮다.
- 💡 빠르게 움직이는 로봇에는 **Global Shutter**(모든 픽셀을 동시에 노출) 카메라가 유리하다. Rolling Shutter는 줄 단위로 찍어서 빠른 움직임이 기울어져 보인다.

---

## 2. 깊이 카메라 (RGB-D: ToF · 구조광 · 액티브 스테레오)

실내 자율이동 로봇(AMR)이나 로봇 팔이 **물체를 집거나 장애물을 피할 때** 주로 쓰는 근거리 3D 비전 시스템이다. 보통 RGB 영상과 깊이 영상을 함께 준다(RGB-D).

### 작동 방식: 세 가지
| 방식 | 원리 | 특징 | 예 |
|---|---|---|---|
| **ToF (Time-of-Flight)** | 적외선을 쏘고 돌아오는 **시간(또는 위상차)**을 픽셀마다 측정 | 조밀하고 빠름. 직사광선과 다중 반사에 약함 | Orbbec Femto, (단종) Azure Kinect |
| **구조광 (Structured Light)** | 정해진 **적외선 패턴**을 쏘고, 물체에 맞아 일그러진 모양으로 거리 계산 | 근거리 고정밀. 햇빛 아래에서 패턴이 안 보임 | (초기) Kinect v1, 산업용 3D 스캐너 |
| **액티브 스테레오 (Active Stereo)** | **스테레오 카메라 + 적외선 점 패턴 프로젝터** (질감 없는 벽에도 패턴을 입혀 시차 계산) | 실외에서도 비교적 잘 동작 | **RealSense D400 계열 (D435, D455, D555)**, Orbbec Gemini |

> 📌 많이 쓰는 RealSense D435/D455는 ToF나 구조광이 아니라 **액티브 스테레오** 방식이다.
> RealSense는 2025년 7월 Intel에서 분사해 독립 회사가 되었고, 같은 해 NVIDIA Jetson Thor와 연동되는 D555(PoE, 글로벌 셔터)를 발표했다.

### 인식 결과물: 깊이 맵 (Depth Map)
픽셀마다 거리값이 들어 있고, 사람이 보기 쉽게 **거리에 따라 색을 칠해서** 보여준다.

![Depth map](images/05_depth.png)

- 위 그림의 색 규칙: **가까울수록 빨강·노랑, 멀수록 파랑.** 다만 이 규칙은 정해진 것이 아니다. 흑백이나 반대 색으로 그리는 경우도 많으니 **항상 컬러바를 확인**한다.
- **검은 영역 = 데이터 없음.** 측정 거리(여기서는 10 m)를 넘는 차·건물과 하늘은 값이 없다. 물체 **경계에도 구멍과 튀는 점(flying pixels)**이 생긴다. 실제 센서에서 흔한 현상이다.
- 깊이 맵에 카메라 내부 파라미터를 적용하면 **포인트 클라우드**로 바꿀 수 있다 → 로봇 팔 파지, 장애물 회피에 사용.

### 장단점
- ✅ 소형·저전력이고, 근거리 3D 형상을 실시간으로 얻는다.
- ❌ 측정 거리가 짧다(보통 수 m). 직사광선에 약하다. **유리·거울·검은 물체·반짝이는 금속**에서 값이 틀리거나 비어 있다.

---

## 3. LiDAR (Light Detection and Ranging)

레이저 펄스를 사방으로 쏘고 **되돌아오는 시간**을 재서 주변 공간을 정밀한 3D 점들로 그려내는 센서다.

### 작동 방식
- 빛의 속도를 이용해 수십~수백 m 떨어진 물체의 거리를 **cm 단위 정확도**로 측정한다. 스스로 빛을 쏘는 능동 센서라 **밤에도 똑같이 동작**한다.

| 종류 | 설명 |
|---|---|
| **기계식 회전형 (Spinning)** | 여러 채널(16/32/64/128)의 레이저가 회전하며 360° 스캔. 로보택시 지붕의 원통형 센서 |
| **솔리드 스테이트 / MEMS** | 움직이는 부품을 줄여 작고 저렴. 화각이 제한적(전방 120° 등) |
| **Flash LiDAR** | 한 번에 넓은 영역을 비춤. 근거리용 |
| **FMCW (4D) LiDAR** | 거리뿐 아니라 **속도(도플러)**까지 측정하는 차세대 방식 |
| **2D LiDAR** | 한 평면만 스캔. 실내 AMR의 SLAM·장애물 감지에 표준 |

- 파장: 905 nm(저렴, 출력 제한) vs 1550 nm(눈 안전 기준상 더 강하게 쏠 수 있어 장거리)
- 대표 제품: Ouster OS 시리즈, Hesai, Livox Mid-360(로봇에 많이 씀), SICK(산업용 2D)

### 인식 결과물: 포인트 클라우드 (Point Cloud)
수만~수십만 개의 점(x, y, z, 반사강도)이 3D 공간에서 사물의 윤곽을 그린다. 점들을 **군집(cluster)**으로 묶거나 딥러닝 모델(PointPillars, CenterPoint 등)로 분석해 **3D 박스**로 사물을 구분한다.

![LiDAR point cloud](images/06_lidar.png)

- 왼쪽: 3D 보기 (색 = 높이). 오른쪽: 위에서 내려다본 **BEV (Bird's-Eye View)**와 물체별 박스
- 땅에 생기는 **동심원**은 각 레이저 채널이 바닥에 닿은 자국이다. 센서 바로 아래 **가운데 빈 원**은 레이저가 닿지 않는 사각지대다.
- 차는 **카메라 쪽을 향한 면에만** 점이 찍힌다. LiDAR는 **가려진 뒤쪽을 볼 수 없다(Occlusion).**
- 멀어질수록 점 간격이 넓어져 작은 물체는 점 몇 개로만 잡힌다.

### 장단점
- ✅ 밤에도 동작하고, 장거리 3D를 정밀하게 측정한다.
- ❌ 비싸다. 비·눈·안개에서 레이저가 산란한다. **색은 모른다.** 반사 강도(intensity)는 측정하므로 차선이나 반사 표지판은 어느 정도 구분하지만, 신호등 색은 알 수 없다.

---

## 4. 열화상 카메라 (Thermal / LWIR)

가시광선이 아니라 **물체 스스로 내뿜는 적외선(열)**을 감지하는 카메라다. 장파장 적외선(LWIR, 약 8~14 µm)을 마이크로볼로미터 센서로 측정한다.

### 작동 방식
- 빛이 전혀 없는 밤, 연기, 옅은 안개, **맞은편 차량 헤드라이트 역광**에서도 체온과 엔진 열로 사람·동물·차량을 찾아낸다.

### 인식 결과물: 열 분포 영상
**온도가 높은 물체**(사람, 동물, 주행 중인 차의 엔진·바퀴)는 밝은 흰색·노랑·주황으로 도드라지고, 차가운 배경과 하늘은 어둡게 보인다.

![Thermal](images/07_thermal.png)

**밤에 RGB와 비교하면 차이가 확실하다.** RGB는 헤드라이트 빛 번짐 때문에 사람이 거의 안 보이지만, 열화상에서는 보행자가 선명하다.

![Night: RGB vs Thermal](images/09_night_rgb_vs_thermal.png)

### 장단점
- ✅ 완전한 어둠과 악천후 속 **보행자 탐지에 가장 강하다.**
- ❌ 해상도가 낮다(보통 320×256~640×512). **유리를 투과하지 못해** 차 유리 안쪽에 달 수 없다. 글자와 색(표지판, 신호등)을 읽지 못한다. 비싸다.
- 대표 제품: Teledyne FLIR Boson/Lepton
- 주 사용처: 야간 ADAS, 순찰·보안 로봇, 소방·재난 로봇

---

## 5. 이벤트 카메라 (Event / Neuromorphic Vision)

일반 카메라처럼 초당 30~60장의 **전체 화면(프레임)**을 찍지 않는다. 인간의 망막처럼 **밝기가 변한 픽셀만** 마이크로초 단위로 따로따로(비동기) 보고하는 차세대 센서다.

### 작동 방식
- 각 픽셀이 독립적으로 밝기(로그 스케일) 변화를 감시하다가, 일정 이상 변하면 **이벤트 (x, y, 시간, 극성)**를 출력한다.
  - **ON 이벤트**: 밝아짐 · **OFF 이벤트**: 어두워짐
- 변화가 없는 곳은 데이터를 내지 않아 **데이터량과 전력이 작다.** 반응 지연이 µs 수준이라 빠른 움직임에도 **잔상(Motion Blur)이 없다.** 밝기 범위(HDR)도 매우 넓다.

### 인식 결과물: 움직이는 경계선만 보이는 영상
배경은 비어 있고, 움직이는 사물의 **테두리만** 파랑(ON)·빨강(OFF) 점으로 찍힌다. 아래 예시는 카메라는 고정하고 보행자만 오른쪽으로 걸을 때다.

![Event camera](images/08_event.png)

- 사람이 이동하는 방향의 앞쪽 경계와 뒤쪽 경계에서 극성(색)이 반대로 나타난다.
- 시각화 색은 제품과 소프트웨어마다 다르다(흰/검, 파/빨 등).

### 장단점
- ✅ 초고속 반응, 잔상 없음, 초저전력, 넓은 HDR
- ❌ **카메라와 물체가 둘 다 멈춰 있으면 아무것도 보이지 않는다.** (카메라가 움직이면 정지한 물체의 경계도 이벤트로 잡힌다.) 기존 영상용 AI 모델을 그대로 쓸 수 없어 전용 알고리즘이 필요하다.
- 대표 제품: Prophesee(Sony IMX636 센서), iniVation DAVIS
- 주 사용처: 고속 드론, 갑작스러운 충돌 회피, 고속 물체 추적

---

## 6. (보충) 함께 쓰는 비(非)카메라 인식 센서

| 센서 | 측정 | 왜 같이 쓰나 |
|---|---|---|
| **레이더 (Radar, 4D Imaging Radar)** | 전파로 거리·**속도**·각도 | 비·눈·안개에 가장 강하고 상대 속도를 직접 잰다. 자율주행의 필수 보조 센서 |
| **초음파 (Ultrasonic)** | 수 m 이내 거리 | 저렴. 주차·근접 충돌 방지 |
| **IMU** | 가속도·각속도 | 카메라·LiDAR 데이터의 흔들림 보정, 센서 퓨전의 기준 → [[IMU]] |
| **촉각 (Tactile)** | 접촉 힘·미끄러짐 | 로봇 손이 물체를 잡을 때 카메라가 못 보는 부분을 보완 → [[Tactile-Sensing]] |

---

## 주요 비전 시스템 비교

| 구분 | 핵심 측정 정보 | 주요 장점 | 취약점 | 주 사용처 |
|---|---|---|---|---|
| **RGB (단안)** | 색상, 질감, 2D 형태 | 저렴. 사물 종류·표지판 식별에 탁월. AI 생태계가 가장 큼 | 야간·역광·악천후, 거리 모름 | 자율주행차, 서비스 로봇, 휴머노이드 |
| **스테레오** | 색 + 시차 기반 거리 | 수동 방식이라 햇빛 아래에서도 동작 | 질감 없는 면, 먼 거리 오차 | 실외 로봇, 드론 |
| **깊이 (ToF/구조광/액티브 스테레오)** | 근거리 3D 깊이 | 소형·저전력, 실시간 3D | 수 m 이내, 직사광선, 유리·검은 물체 | 물류 AMR, 로봇 팔 피킹 |
| **LiDAR** | 정밀 3D 거리·형상(+반사강도) | 야간 동작, 장거리 정밀 | 고가, 비·눈·안개 산란, 색 모름, 가려진 곳 | 로보택시, 실외 배송·보행 로봇, SLAM |
| **열화상 (LWIR)** | 표면 온도 | 완전한 어둠·연기 속 보행자 탐지 최강 | 저해상도, 유리 투과 불가, 글자·색 모름 | 야간 ADAS, 순찰·재난 로봇 |
| **이벤트** | 픽셀 밝기 변화 | 초고속, 잔상 없음, 저전력, HDR | 둘 다 정지하면 무반응, 전용 알고리즘 필요 | 고속 드론, 충돌 회피 |
| *(보충) 레이더* | 거리·속도·각도 | 악천후에 가장 강함, 속도 직접 측정 | 해상도 낮음, 형태 파악 어려움 | 자율주행 ACC·AEB |

---

## 센서 퓨전 (Sensor Fusion)

실제 로봇과 자율주행차는 한 센서만 쓰지 않는다. **각 센서의 약점을 서로 메우도록** 데이터를 합친다.
> 예: RGB 카메라로 **"사람"**이라는 것을 알아내고, LiDAR로 **정확한 거리**를 재고, 레이더로 **다가오는 속도**를 잰다.

| 방식 | 설명 |
|---|---|
| **Early Fusion** | 원본 데이터 단계에서 합침 (예: LiDAR 점을 카메라 영상에 투영해 RGB-D처럼 사용) |
| **Late Fusion** | 센서별로 따로 검출한 결과(박스)를 마지막에 합침 |
| **BEV Fusion** | 카메라와 LiDAR 특징을 위에서 본 공통 좌표(BEV)로 옮겨서 합침. 최근 자율주행의 주류 |

퓨전의 전제 조건:
- **캘리브레이션**: 센서 간 위치·자세(Extrinsics)와 카메라 내부 파라미터(Intrinsics) → [[Camera-Model]], [[Coordinate-Frame]]
- **시간 동기화**: 센서마다 측정 시각이 다르면 움직이는 물체가 어긋난다.

### 분야별 흔한 조합 (일반적인 경향)
| 대상 | 흔한 조합 |
|---|---|
| 로보택시 | 카메라 여러 대 + LiDAR + 레이더 (카메라만 쓰는 접근도 있음) |
| 실내 물류 AMR | 2D LiDAR (SLAM·안전) + RGB-D (장애물·선반 인식) |
| 로봇 팔 피킹 | 손목·머리의 RGB-D + 6D 포즈 추정 |
| 휴머노이드·사족보행 | 머리의 스테레오/RGB-D + 3D LiDAR + IMU |
| 드론 | 스테레오·단안 + IMU (VIO), 고속 회피용 이벤트 카메라 |

---

## 7. 시뮬레이터에서는 어떻게 보이나 (Isaac Sim/Lab)

Isaac Sim/Lab은 위 센서들을 시뮬레이션하고, AI 학습용 **정답 데이터(Ground Truth)**를 함께 출력한다. 실제 센서로는 얻기 어려운 픽셀 단위 라벨을 공짜로 얻을 수 있다는 점이 **합성 데이터(Synthetic Data)**의 핵심 장점이다 → [[Synthetic-Data]]

| 깊이 (Depth) | 시맨틱 분할 (같은 클래스 = 같은 색) |
|---|---|
| ![Isaac depth](images/isaac/camera-renderer-isaac-rtx-depth.png) | ![Isaac semantic](images/isaac/camera-renderer-isaac-rtx-semantic-segmentation.png) |

| 인스턴스 분할 (개체마다 다른 색) | RayCaster (LiDAR처럼 광선을 쏴서 지형 측정) |
|---|---|
| ![Isaac instance](images/isaac/camera-renderer-isaac-rtx-instance-segmentation.png) | ![Isaac raycaster](images/isaac/raycaster_visualizer.png) |

*출처: Isaac Lab 문서 Sensors 페이지 이미지 (Isaac Lab, BSD-3-Clause)*

- 시맨틱 분할에서는 공들이 모두 **같은 색**(같은 클래스)이고, 인스턴스 분할에서는 공마다 **다른 색**(서로 다른 개체)이다. 이 차이를 보면 두 분할 방식의 차이를 바로 이해할 수 있다.
- Isaac Sim 센서: RTX Camera(RGB, depth, segmentation, bbox, normals, motion vectors), **RTX LiDAR**, RTX Radar, IMU, Contact
- Isaac Lab 센서: `Camera`, `TiledCamera`(수천 개 환경을 한 번에 렌더링), `RayCaster`(보행 로봇의 지형 높이 측정), `ContactSensor`, `Imu`
- 실제 로봇에서는 **Isaac ROS**가 RealSense, ZED, LiDAR 등의 데이터를 GPU로 처리하는 패키지를 제공한다 → [[Isaac-ROS]]

---

## 참고 메모에서 보완·정정한 점
- **깊이 카메라 방식은 2가지가 아니라 3가지다.** ToF, 구조광에 더해 **액티브 스테레오**가 있고, RealSense D400 계열이 이 방식이다.
- **LiDAR의 "색상 미인식"**은 맞다. 다만 **반사 강도(intensity)**는 측정하므로 차선이나 반사 표지판은 어느 정도 구분한다.
- **이벤트 카메라의 "정지 물체 인식 불가"**는 **카메라도 정지했을 때**만 해당한다. 로봇이 움직이면 정지한 물체의 경계도 이벤트로 잡힌다.
- **깊이 맵 색상 규칙**(가까우면 빨강, 멀면 파랑)은 관례일 뿐이다. 도구마다 다르니 컬러바를 확인한다.
- 자율주행에서 빠질 수 없는 **레이더**를 보충 센서로 추가했다.

## 더 공부할 것 (꼬리 물기)
- 실제로 분할 모델 돌리기 (Isaac ROS + PeopleSemSegNet): [Isaac-ROS-Segmentation](../../05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/README.md)
- [[Humanoid-Sensors]]: 휴머노이드의 센서 구성 → [[Isaac-Sensor-Setup]]: Isaac Sim/Lab 센서 설정
- [[Camera-Model]]: 핀홀 모델, Intrinsics/Extrinsics, 왜곡 보정
- [[Point-Cloud]]: 포인트 클라우드 처리(다운샘플링, 지면 제거, 클러스터링)
- [[6D-Pose-Estimation]]: 로봇 팔 파지용
- [[SLAM]]: LiDAR SLAM, Visual SLAM(VIO)
- [[Segmentation]]: 시맨틱 vs 인스턴스 vs 파놉틱
- [[Sensor-Fusion]]: 칼만 필터, BEV Fusion → [[Kalman-Filter]]
- [[Synthetic-Data]]: Isaac Sim Replicator로 라벨 데이터 만들기

## 참고 자료
- RealSense 분사·D555: [Intel Capital 보도자료](https://www.intelcapital.com/realsense-completes-spin-out-from-intel-raises-50-million-to-accelerate-ai-powered-vision-for-robotics-and-biometrics/), [The Robot Report](https://www.therobotreport.com/realsense-deepens-nvidia-ties-with-new-d555-depth-camera/), [Vision Systems Design](https://vision-systems.com/embedded/article/55303384/intel-completes-realsense-spinoff)
- Isaac Lab 문서 (Sensors 항목): https://isaac-sim.github.io/IsaacLab/
- 이벤트 카메라 개관: Gallego et al., "Event-based Vision: A Survey", IEEE TPAMI 2020
