---
title: NVIDIA Cosmos 모델 한눈에 보기
aliases: [NVIDIA-Cosmos, Cosmos, 월드 파운데이션 모델, WFM, Cosmos Predict, Cosmos Transfer, Cosmos Reason, Cosmos Curator]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Cosmos-Cookbook
level: 입문
status: growing
source:
  - nvidia-cosmos/cosmos-cookbook (README, docs/core_concepts, docs/recipes) — 2026-12-01 기준
updated: 2026-12-01
---

# NVIDIA Cosmos 모델 한눈에 보기

## 한 줄 정의
**Cosmos**는 물리 세계 영상을 대규모로 학습한 NVIDIA의 **월드 파운데이션 모델(WFM, World Foundation Model)** 묶음이다.
"세상이 어떻게 보이고 움직이는지"를 이미 배운 모델이라서, 로봇·자율주행 데이터를 **만들고(생성)·바꾸고(변환)·판정(이해)**하는 데 쓴다.

![model map](images/cosmos_01_model_map.png)

## 왜 필요한가?
로봇 AI를 학습시키려면 **많고, 다양하고, 진짜 같은** 데이터가 필요하다. 그런데

| 문제 | 예 | Cosmos가 돕는 방법 |
|---|---|---|
| 실제 데이터는 비싸다 | 공장 사고 장면, 눈 오는 밤 도로를 일부러 찍을 수 없다 | **Predict**로 새 장면 생성, **Transfer**로 날씨·조명 바꾸기 |
| 시뮬레이션은 가짜 티가 난다 (Sim2Real gap) | Isaac Sim 렌더링으로 학습한 검출기가 실제 카메라에서 성능이 떨어진다 | **Transfer**가 시뮬 영상을 실사처럼 바꾼다. 위치·모양은 그대로라 **정답 라벨도 그대로** 쓴다 |
| 생성한 데이터가 맞는지 모른다 | 생성 영상에서 물체가 공중에 떠 있거나 손이 물체를 통과 | **Reason**이 "물리적으로 말이 되나?"를 판정해 걸러낸다 |
| 데이터가 너무 많아 고르기 어렵다 | 수천 시간 주행 영상 중 쓸 만한 장면만 | **Curator**가 자르고·거르고·캡션을 단다 |

## 핵심 내용: 모델 4종

### 1) Cosmos Predict (2 / 2.5) — "다음에 무슨 일이 일어날까?"
- **입력**: 텍스트, 이미지, 짧은 영상 (+ 로봇 행동 action)
- **출력**: 앞으로 이어질 **미래 영상**
- 모드 이름: Text2World, Image2World, **Video2World** (영상 일부를 주고 이어서 생성)
- 쓰임: 합성 데이터 생성, **월드 시뮬레이터**(행동을 넣으면 결과 영상을 보여줌), **정책(policy)** 자체로 사용
- 예시
  - "로봇 팔이 빨간 컵을 집어 상자에 넣는다" + 첫 프레임 → 5초짜리 동작 영상 (GR00T-Dreams)
  - 수술 로봇의 관절 명령 시퀀스 → 그 명령대로 움직인 내시경 영상 (Cosmos-H-Surgical-Simulator)
  - **Cosmos Policy**: Predict 2.5를 파인튜닝해 행동을 바로 출력 → LIBERO 98.3%, RoboCasa 71.1%

### 2) Cosmos Transfer (1 / 2.5) — "구조는 그대로, 겉모습만 바꾸기"
- **입력**: 원본 영상 + **제어 영상(control)** + 텍스트 프롬프트
- **출력**: 움직임·배치는 같고 **겉모습(날씨, 조명, 질감, 실사 여부)이 바뀐** 영상
- 제어 종류(control modality): **edge**(윤곽), **depth**(거리), **seg**(분할), **vis**(흐릿한 원본 = 조명 느낌) → 자세한 것은 [03_Transfer-Control-Modalities.md](03_Transfer-Control-Modalities.md)
- 예시
  - 맑은 낮 교차로 영상 → "비 오는 밤" 영상 (ITS 날씨 증강)
  - Isaac Sim 창고 영상 → 실제 CCTV 같은 영상. 시뮬 영상만 쓸 때 검출 mAP50 0.627 → 시뮬 + Transfer 영상을 함께 쓰면 0.742 (Cookbook 창고 멀티뷰 레시피)
  - CARLA 시뮬레이터의 역주행 장면 → 실사 영상, **역주행 행동은 그대로 유지**

### 3) Cosmos Reason (1 / 2) — "영상을 보고 물리적으로 생각하기"
- **입력**: 영상/이미지 + 질문 (텍스트)
- **출력**: 텍스트 답 (원하면 `<think> ... </think>` 안에 생각 과정 + 최종 답)
- 정체: 물리·시간·공간 상식을 강화한 **VLM**(Vision-Language Model). Reason 2는 **2B·8B** 두 크기가 있고, 샘플링 설정은 Qwen3-VL 권장값을 따른다
- 쓰임: 영상 캡션, VQA, **시간 구간 찾기**(몇 초에 잡았나), **물리적 타당성 판정**, 생성 영상 **비평가(critic)·보상(reward) 모델**, 로봇의 다음 행동 예측
- 예시 질문
  - "이 영상에서 로봇이 컵을 잡는 순간은 몇 초인가?" → `"grasp": 3.2s ~ 4.0s`
  - "이 생성 영상은 물리 법칙을 어기나?" → "상자가 바닥을 뚫고 들어간다 → No"
  - 창고 CCTV: "안전모를 안 쓴 작업자가 있나?" (Worker Safety 레시피, 학습 없이 프롬프트만)

### 4) Cosmos Curator — "학습용 영상 데이터 공장"
- 긴 원본 영상 → **장면 단위로 자르기 → 품질 낮은 것 거르기 → 캡션 달기 → 임베딩 계산 → 중복 제거**
- 쓰임: Predict/Transfer **post-training 데이터 준비**, 임베딩 클러스터링으로 데이터 분포 보기, 이상치(outlier) 찾기

## 수치로 보는 예: 데이터를 몇 배로 늘릴 수 있나
Isaac Sim에서 창고 영상 **10개**(각 5초)를 만들었다고 하자.

| 단계 | 계산 | 결과 |
|---|---|---|
| Transfer 프롬프트 6개 (맑음·흐림·밤·먼지·조명 고장·실사) | 10 × 6 | 60개 |
| 제어 가중치 2세트 (구조 강조 / 질감 자유) | 60 × 2 | 120개 |
| Reason으로 판정해 70%만 통과 | 120 × 0.7 | **84개** |

→ 원본 10개가 **8.4배**가 되고, 바운딩 박스·분할 정답은 Isaac에서 뽑은 것을 **그대로** 재사용한다 (Transfer가 물체 위치를 바꾸지 않기 때문).
단, Transfer 2.5는 영상 하나에 GPU 몇 분이 걸리므로, 먼저 1~2개로 프롬프트·가중치를 맞춘 뒤 늘린다.

## 헷갈리기 쉬운 점
- **Predict vs Transfer**: Predict는 **새 움직임**을 만든다(미래를 상상). Transfer는 **움직임은 원본 그대로** 두고 겉모습만 바꾼다. 라벨을 재사용하고 싶으면 Transfer.
- **Transfer 1 vs 2.5**: 2.5가 최신이며 Cookbook의 새 레시피는 대부분 2.5다. 1의 레시피(창고 멀티뷰, X-Mobility, GR00T-Mimic)는 개념 학습용으로 여전히 좋다.
- **Reason = 생성 모델이 아니다**: 영상을 만들지 않는다. 보고 **판단·설명**만 한다.
- **WFM vs VLA**: GR00T, π0 같은 VLA는 로봇 **행동**을 직접 낸다. Cosmos WFM은 주로 **영상/세상**을 다룬다. (Cosmos Policy처럼 경계를 넘는 예외도 있다)
- **Cosmos 3**: Cookbook은 2026년 현재 유지보수만 한다. Cosmos 3는 Predict·Transfer·Reason·Policy를 **한 모델**로 합친 후속작이다 (https://github.com/nvidia/cosmos). 이 노트는 Cookbook 세대(1·2·2.5) 기준이다.

## 연결된 개념
- 선수 지식: [[World-Models]], [[Sim-to-Real]], [[Synthetic-Data]], [[Vision-Sensors]] (depth·seg 영상이 무엇인지)
- 다음에 볼 것: [02_Cookbook-Map.md](02_Cookbook-Map.md) → [03_Transfer-Control-Modalities.md](03_Transfer-Control-Modalities.md) → [90_Isaac-Cosmos.md](90_Isaac-Cosmos.md)

## 참고 자료
- Cosmos Cookbook 문서: https://nvidia-cosmos.github.io/cosmos-cookbook/
- Cosmos Cookbook 저장소: https://github.com/nvidia-cosmos/cosmos-cookbook
- 모델 저장소: [cosmos-predict2.5](https://github.com/nvidia-cosmos/cosmos-predict2.5) · [cosmos-transfer2.5](https://github.com/nvidia-cosmos/cosmos-transfer2.5) · [cosmos-reason2](https://github.com/nvidia-cosmos/cosmos-reason2)
- 하드웨어 요구 사항: https://docs.nvidia.com/cosmos/latest/prerequisites.html
