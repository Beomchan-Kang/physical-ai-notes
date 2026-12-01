---
title: Cosmos Transfer 2.5 제어 입력 (Control Modalities)
aliases: [Control Modalities, 제어 모달리티, control weight, guidance, edge control, depth control, seg control, vis control]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Cosmos-Cookbook
level: 중급
status: growing
source:
  - cosmos-cookbook docs/core_concepts/control_modalities/overview.md
  - cosmos-cookbook recipes/inference/transfer2_5/inference-carla-sdg-augmentation, post_training/transfer2_5/agtec_scenarios_single_view
updated: 2026-12-01
---

# Cosmos Transfer 2.5 제어 입력 (Control Modalities)

## 한 줄 정의
**제어 입력(control)**은 Transfer가 영상을 새로 그릴 때 "**이것만은 지켜라**"라고 알려주는 보조 영상이다.
윤곽(edge), 거리(depth), 물체 구역(seg), 흐린 원본(vis) 네 가지가 있고, **가중치(weight)**로 얼마나 강하게 지킬지 정한다.

![controls](images/cosmos_02_controls_preview.png)
*(control_tools.py demo가 만든 합성 장면: 원본 RGB → edge · depth · seg)*

## 왜 필요한가?
텍스트만 주면("비 오는 창고") 모델은 **아무 창고나** 그린다. 우리가 원하는 건 "**내 시뮬 영상의 선반 위치·로봇 경로는 그대로, 겉모습만** 비 오는 실제 창고"다.
→ 원본에서 구조 정보를 뽑아 함께 넣으면, 모델은 그 구조를 따르면서 나머지(질감·조명·날씨)만 프롬프트대로 채운다.

## 핵심 내용

### 1) 네 가지 제어

| 제어 | 무엇을 지키나 | 잘 맞는 일 | 주의 | Isaac에서 얻는 법 |
|---|---|---|---|---|
| **edge** (윤곽) | 물체의 **모양·배치** | 질감·옷·조명 바꾸기 | 모양을 크게 바꾸는 건 못 한다 (셔츠 → 바나나 ✗) | RGB에 Canny (또는 그대로 계산) |
| **seg** (분할) | 물체 **구역** (무엇이 어디) | 물체·배경을 **통째로 교체** | 가중치가 높으면 환각(hallucination). 항상 **마스크**와 함께, 항상 **다른 제어와 섞어서** | `semantic_segmentation` (클래스 태그) |
| **vis** (흐린 원본) | 원래 **조명·배경 느낌** | 다른 제어의 **보조**, 낮은 가중치로 | 너무 높으면 원본이 그대로 나온다. **마스크 쓰지 말 것** | 따로 만들 필요 없음 (모델이 원본에서 생성) |
| **depth** (거리) | **3D 원근·공간 일관성** | 새 물체 배치, 카메라 이동 유지 | 학습·추론의 depth **정규화 방식이 같아야** 한다 | `distance_to_image_plane` |

### 2) 두 가지 "세기" 손잡이
- **Guidance** (프롬프트 세기): 시작값 **3**. 프롬프트 내용(예: "빨간 셔츠")이 반영 안 되면 **5 이상**으로.
- **Control weight** (제어 세기): 제어마다 따로 준다. 아래 정규화 규칙이 중요하다.

### 3) 가중치 정규화 규칙 (★ 자주 틀림)
- 가중치 **합 ≤ 1.0** → **그대로** 쓴다.
- 가중치 **합 > 1.0** → 합이 1이 되도록 **비율대로 줄인다**.

| 입력 | 합 | 실제 적용 | 해석 |
|---|---|---|---|
| `{seg: 0.2, edge: 0.2}` | 0.4 | `{seg: 0.2, edge: 0.2}` | 그대로. 전체적으로 **약한** 제어 → 모델이 자유롭게 그림 |
| `{seg: 4.0, edge: 1.0}` | 5.0 | `{seg: 0.8, edge: 0.2}` | 4:1 **비율**만 남는다 (Cookbook 문서 예) |
| `{edge: 0.6, depth: 0.4, seg: 0.4, vis: 0.2}` | 1.6 | `{edge: 0.375, depth: 0.25, seg: 0.25, vis: 0.125}` | 각각 ÷1.6. edge를 0.6으로 줬지만 실제론 0.375! |
| `{edge: 1.0}` | 1.0 | `{edge: 1.0}` | 정규화 안 됨. 제어 하나만 쓸 땐 가중치 = 실제 세기 |

👉 계산 연습: `{edge: 2, vis: 1, depth: 1}` → 합 4 → `{edge: 0.5, vis: 0.25, depth: 0.25}`.
💡 함정: 합이 1을 넘으면 **모든 값을 2배로 올려도 결과가 같다**. 전체 세기를 키우고 싶으면 합이 1 이하인 범위에서 조절한다.

직접 확인:
```bash
.venv/bin/python 05_Tools-and-Platforms/NVIDIA-Stack/Cosmos-Cookbook/code/control_tools.py spec \
  --video rgb.mp4 --prompt "test" --edge edge.mp4:4 --seg seg.mp4:1 --out /tmp/spec.json
# [가중치] 실제 적용: {'edge': 0.8, 'seg': 0.2} (정규화됨)
```

### 4) 이진 마스크 (Binary mask)로 "여기만 바꿔"
- 흑백 영상. **흰색(255) = 제어를 적용할(바꿀) 곳**, 검은색(0) = 그대로 둘 곳.
- **seg + 마스크**가 표준 사용법이다. 예: 로봇 클래스만 흰색 → "로봇만 실제 AMR 모양으로".
- **vis에 마스크는 금지** (환각이 생긴다). vis는 전체에 낮은 가중치로.

### 5) 목표별 조절표 (Cookbook "Building Intuition")

| 원하는 것 | 올릴 것 | 내릴 것 |
|---|---|---|
| 이상한 물체(환각) 줄이기 | | seg 가중치 또는 guidance |
| 원래 배경·조명 유지 | vis | |
| 원래 구조 유지 | edge | |
| 큰 변화를 실감 나게 | seg | vis |
| 물체 경계 일관성 | edge | vis |

## 예시 · 레시피에서 본 것

**예 1. 시뮬 → 실사 (구조 보존 최우선)**: CARLA 역주행 장면. 차량 궤적이 바뀌면 "역주행" 라벨이 틀어지므로 edge 위주.
```json
{"video_path": "car_input.mp4", "prompt_path": "car_prompt.json", "output_dir": "outputs/car_edge",
 "control_weight": 1.0, "edge": {"control_path": "car_edge.mp4"}}
```

**예 2. 배경 교체 (창고 → 야외 하역장)**: 바닥·벽만 마스크로 잡아 seg로 바꾸고, 로봇·선반 모양은 edge로 고정.
`{edge: 0.5, seg: 0.4 (+배경 마스크), vis: 0.1}` → 합 1.0, 정규화 없음.

**예 3. 농업 로봇 (depth만, post-trained)**: 실제 농장 depth로 Transfer를 파인튜닝 → 추론 시 depth guidance **0.8**. 학습 때와 **같은 depth 정규화**를 쓰지 않으면 품질이 떨어진다.

**예 4. 날씨 6종 증강**: 같은 제어 영상·가중치에 프롬프트만 바꿔 6번 실행 ("heavy rain at night", "foggy morning", ...). 라벨은 한 번만 만들면 된다.

**예 5. Canny가 윤곽을 못 잡을 때**: 물체와 배경 색이 비슷하면(회색 로봇 + 회색 바닥) 엣지가 끊긴다. Cookbook 팁처럼 밝기·대비를 먼저 조정한다.
```bash
.venv/bin/python .../code/control_tools.py edge --rgb rgb.mp4 --out edge.mp4 --bright 50 --contrast 1.3
```
Isaac에서는 더 좋은 방법이 있다: 시뮬레이터는 정답을 알기 때문에 **seg 경계에서 엣지를 계산**하면 색과 상관없이 깨끗하다 → [90_Isaac-Cosmos.md](90_Isaac-Cosmos.md) 3절.

## 헷갈리기 쉬운 점
- **guidance vs control weight**: guidance는 **텍스트**를 얼마나 따를지, control weight는 **제어 영상**을 얼마나 따를지.
- **seg 영상 vs 마스크**: seg 영상은 "구역마다 다른 색", 마스크는 "바꿀 곳만 흰색". seg 제어에 마스크를 **추가로** 준다.
- **vis 경로**: vis는 `control_path`가 없어도 된다 (원본에서 자동 생성).
- **depth 방향**: "가까울수록 밝게"인지 "멀수록 밝게"인지, near/far 범위가 학습 데이터와 같아야 한다. 이 노트의 `depth_to_gray()`는 가까울수록 밝게(near 0.3 m, far 10 m 기본).
- **필드 이름은 버전마다 다를 수 있다**: 위 JSON은 Cookbook 레시피 모양이다. 실제 실행 전에 설치한 cosmos-transfer2.5의 `docs/inference.md` 예제 JSON과 비교한다.

## 연결된 개념
- 선수 지식: [[Vision-Sensors]] (depth·분할 영상), [01_Segmentation-Basics](../Isaac-ROS-Segmentation/01_Segmentation-Basics.md) (의미 분할·마스크)
- 다음에 볼 것: [90_Isaac-Cosmos.md](90_Isaac-Cosmos.md)

## 참고 자료
- Cookbook Control Modalities: https://nvidia-cosmos.github.io/cosmos-cookbook/core_concepts/control_modalities/overview.html
- cosmos-transfer2.5 setup·inference 문서: https://github.com/nvidia-cosmos/cosmos-transfer2.5
