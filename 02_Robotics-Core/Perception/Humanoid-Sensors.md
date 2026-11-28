---
title: 휴머노이드 로봇의 센서 구성
aliases: [Humanoid Sensor Suite, 휴머노이드 센서]
category: 02_Robotics-Core/Perception
level: 입문~중급
status: growing
source:
  - 공개 제품 자료·보도 (본문 하단 참고 자료)
  - Isaac Lab release/3.0.0 소스 (G1 설정, 센서 클래스)
updated: 2026-11-29
---

# 휴머노이드 로봇의 센서 구성

## 한 줄 요약
휴머노이드는 **① 바깥을 보는 센서(외부 인지)**, **② 자기 몸 상태를 아는 센서(고유 감각)**, **③ 닿는 것을 느끼는 센서(접촉·힘)**를 몸 곳곳에 나눠 달고, 이 데이터를 합쳐서 **걷고(Locomotion), 잡고(Manipulation), 길을 찾는다(Navigation).**
→ 센서 각각의 원리와 출력 이미지는 [[Vision-Sensors]] 참고

## 1. 몸의 어디에 무엇이 달리나

```
                 ┌──────────┐
                 │  HEAD    │  스테레오/RGB-D 카메라, (3D LiDAR), 마이크 어레이
                 └────┬─────┘
       ┌──────────────┼──────────────┐
  ┌────┴───┐     ┌────┴────┐     ┌───┴────┐
  │ WRIST  │     │  TORSO  │     │ WRIST  │  손목: 6축 힘/토크(F/T) 센서
  │ + HAND │     │ IMU     │     │ + HAND │  손: 촉각(손끝·손바닥), 손바닥 카메라
  └────────┘     │ 컴퓨터   │     └────────┘
                 │ 배터리   │
                 └────┬────┘
              ┌───────┴───────┐       모든 관절: 엔코더(각도·속도), 모터 전류(→토크 추정)
          ┌───┴──┐        ┌───┴──┐    (일부: 관절 토크 센서)
          │ LEG  │        │ LEG  │
          └───┬──┘        └───┬──┘
          ┌───┴──┐        ┌───┴──┐
          │ FOOT │        │ FOOT │    발: 접촉/압력 센서 또는 F/T 센서
          └──────┘        └──────┘
```

| 위치 | 센서 | 무엇을 아나 | 주로 쓰는 곳 | 측정 주기(대략) |
|---|---|---|---|---|
| 머리 | **스테레오 / RGB-D 카메라** | 색, 물체 종류, 근거리 3D | 물체 인식, 파지 대상 찾기, VLA 입력 | 30~90 Hz |
| 머리 | **3D LiDAR** | 주변 360° 3D 구조 | SLAM·내비게이션, 지형 높이 맵 | 10~20 Hz |
| 머리 | 마이크 어레이 | 음성, 소리 방향 | 사람과의 대화(HRI) | — |
| 몸통·골반 | **IMU** | 기울기, 각속도, 가속도 | **균형 잡기**, 상태 추정 | 200~1000 Hz |
| 모든 관절 | **엔코더** | 관절 각도·속도 | 모든 제어의 기본 입력 | ~1 kHz |
| 모든 관절 | 모터 전류 / 관절 토크 센서 | 관절에 걸리는 힘 | 부드러운 제어(임피던스), 충돌 감지 | ~1 kHz |
| 손목 | **6축 F/T 센서** | 손에 걸리는 힘·토크 | 물건 들기, 문 열기, 조립 | ~1 kHz |
| 손 | **촉각 센서** (손끝·손바닥) | 접촉 위치, 압력, 미끄러짐 | 섬세한 파지, 깨지기 쉬운 물체 | 100 Hz~ |
| 손바닥 | 손 카메라 | 손 바로 앞 근거리 영상 | 머리 카메라가 가려질 때 보완 | 30 Hz~ |
| 발 | 접촉/압력 센서, F/T | 발이 땅에 닿았는지, 무게중심 | 보행 단계 판단, 균형 | ~1 kHz |

> 💡 **고유 감각(Proprioception)** = IMU + 엔코더 + 관절 토크. 사람이 눈을 감고도 팔다리 위치를 아는 감각과 같다. → [[Proprioception]]

## 2. 기능별로 어떤 센서를 쓰나

| 기능 | 핵심 센서 | 설명 |
|---|---|---|
| **보행 (Locomotion)** | IMU + 관절 엔코더 + 발 접촉 | 강화학습 보행 정책은 이것만으로 걷는 경우가 많다. 이런 정책을 **"Blind" 정책**이라 부른다. |
| **지형을 보며 걷기 (Perceptive Locomotion)** | 위 + **높이 맵**(LiDAR/깊이 카메라 → 발밑 지형 높이) | 계단, 장애물. Isaac Lab의 `height_scanner`가 이것을 흉내 낸다. |
| **조작 (Manipulation)** | 머리 RGB-D + 손 카메라 + 손목 F/T + 촉각 | 물체를 찾아(비전) → 접근 → 잡는 힘 조절(F/T·촉각) |
| **이동·길찾기 (Navigation)** | 3D LiDAR / 스테레오 + IMU | SLAM으로 지도와 내 위치 추정 → [[SLAM]] |
| **사람과 상호작용 (HRI)** | 카메라(얼굴·제스처) + 마이크 | 음성 명령 → LLM/VLA로 작업 계획 → [[LLM-for-Robotics]] |

## 3. 실제 휴머노이드 예 (공개 자료 기준)

> ⚠️ 제조사는 세부 사양을 모두 공개하지 않고, 모델과 연도마다 구성이 바뀐다. 아래는 **공개 자료·보도 기준의 경향**이며, 실제 작업 전에는 해당 모델의 공식 문서를 확인한다.

| 로봇 | 공개된 인지 센서 구성 | 특징 |
|---|---|---|
| **Unitree G1 / H1** | 머리에 **3D LiDAR(Livox MID-360 계열) + 깊이 카메라(RealSense 계열)**, IMU, 관절 엔코더 | 연구·교육용으로 많이 쓰고 **Isaac Lab에 기본 모델(G1, H1)이 들어 있다** |
| **Tesla Optimus** | **카메라만 사용(Vision-only)**, LiDAR 없음 | 자율주행차(FSD)와 같은 카메라 + 신경망 접근 |
| **Figure 03** | 머리의 다중 카메라 + **손바닥 카메라 + 손끝 촉각 센서** | 손 쪽 센싱을 강화한 사례 (카메라 개수는 보도마다 다름) |
| **Agility Digit** | LiDAR + 깊이 카메라 | 물류 현장용, 안전과 내비게이션 중시 |
| **Boston Dynamics Atlas (전기식)** | 머리의 카메라 기반 인지 (세부 미공개) | — |

### 트렌드
- **비전 중심 + 학습 기반**: 카메라 영상을 바로 VLA 모델(GR00T, π0 등)에 넣어 행동을 출력하는 방향 → [[VLA]]
- **손의 센싱 강화**: 손바닥 카메라와 촉각 센서가 늘고 있다. 섬세한 조작(Dexterous Manipulation)이 다음 과제다. → [[Dexterous-Manipulation]]
- **LiDAR 사용은 갈린다**: 내비게이션과 안전에는 여전히 유용하지만, 카메라만으로 가려는 회사도 있다.
- **시뮬레이션에서 먼저 학습**: 보행은 고유 감각만으로 시뮬레이션에서 학습한 뒤 Sim-to-Real로 옮기는 방식이 표준이 되었다. → [[Sim-to-Real]]

## 4. 시뮬레이션에서는 어떻게 흉내 내나 (Isaac Lab 3.0)

| 실제 센서 | Isaac Lab 센서 클래스 | 비고 |
|---|---|---|
| RGB / RGB-D 카메라 | `CameraCfg`, `TiledCameraCfg` | `data_types=["rgb", "distance_to_image_plane", "semantic_segmentation", ...]` |
| 3D LiDAR | `RayCasterCfg` + `patterns.LidarPatternCfg` | 빠른 광선 투사 방식. `mesh_prim_paths`에 지정한 메시만 맞는다 |
| 지형 높이 맵 | `RayCasterCfg` + `patterns.GridPatternCfg` | 보행 정책의 지형 입력 (`height_scanner`) |
| 깊이 카메라 (빠른 버전) | `RayCasterCameraCfg` | 렌더링 없이 광선으로 깊이만 계산 |
| IMU | `ImuCfg` | `ang_vel_b`(각속도), `lin_acc_b`(가속도) |
| 발 접촉 | `ContactSensorCfg` | 접촉력, 공중에 떠 있던 시간(`track_air_time`) |
| 관절 엔코더 | (센서 불필요) `robot.data.joint_pos`, `joint_vel` | 관절 상태를 바로 읽는다 |
| 관절·손목 힘 | `JointWrenchSensorCfg` | 관절에 걸리는 힘·토크 |
| 링크 위치 추적 | `FrameTransformerCfg` | 예: 손끝 위치 |

👉 G1 휴머노이드에 위 센서를 실제로 달고 실행하는 코드와 Isaac Sim 설정 방법은 **[[Isaac-Sensor-Setup]]**에 정리했다.

## 연결된 개념
- [[Vision-Sensors]]: 센서별 원리와 출력 이미지
- [[Proprioception]], [[IMU]], [[Tactile-Sensing]]
- [[Legged-Locomotion]], [[Whole-Body-Control]]
- [[Isaac-Sensor-Setup]]: 시뮬레이션 센서 설정 코드

## 참고 자료
- 휴머노이드 사양 비교 (2026): [Humanoid Robots 2026 cheatsheet](https://cheatsheets.davidveksler.com/humanoid-robots.html), [2026 Humanoid Robot Benchmark](https://iotdigitaltwinplm.com/humanoid-robot-benchmark-figure-optimus-unitree-digit-2026/), [How Do Humanoid Robots Work?](https://theresarobotforthat.com/blog/how-humanoid-robots-work/)
- Isaac Lab G1 설정: `source/isaaclab_assets/isaaclab_assets/robots/unitree.py` (release/3.0.0)
