---
title: Cosmos Cookbook 구조와 레시피 지도
aliases: [Cosmos Cookbook, 코스모스 쿡북, cosmos-cookbook]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Cosmos-Cookbook
level: 입문
status: growing
source:
  - nvidia-cosmos/cosmos-cookbook main 브랜치 (README, mkdocs.yml, justfile, docs/, scripts/) — 2026-12-01 clone
updated: 2026-12-01
---

# Cosmos Cookbook 구조와 레시피 지도

## 한 줄 정의
**Cosmos Cookbook**은 Cosmos 모델로 실제 문제(로봇, 자율주행, 비전 AI)를 푸는 **레시피(단계별 실습 문서) 모음**이다.
모델 코드 자체는 각 모델 저장소(cosmos-transfer2.5 등)에 있고, Cookbook은 "**어떻게 쓰는지**"를 모은 곳이다.

> ⚠️ **상태 (2026-12)**: README 맨 위에 "더 이상 활발히 개발하지 않음, 제한적 유지보수만" 공지가 있다. 새 모델·문서는 **Cosmos 3** (https://github.com/nvidia/cosmos) 로 옮겨 갔다.
> 그래도 레시피는 "WFM으로 Sim2Real·합성 데이터·평가를 어떻게 하나"를 배우기에 가장 정리가 잘 된 자료다.

## 1. 저장소 최상위 구조

```
cosmos-cookbook/
├── docs/                 # ★ 본문 (Markdown) → mkdocs-material 로 웹사이트 빌드
├── scripts/              # ★ 레시피에서 실행하는 실제 코드
│   ├── examples/         #   predict2.5, reason1, reason2, transfer1 레시피용 스크립트
│   ├── evaluation/       #   cosmos-reason1-reward-7b (Reason을 보상 모델로)
│   └── metrics/          #   geometrical_consistency (기하 일관성), qualitative (정성 평가)
├── bin/                  # 저장소 관리 스크립트 (uv lock, jupytext)
├── assets/               # README 그림
├── mkdocs.yml            # 외부(공개) 사이트 설정   ┐ 같은 docs/ 로 두 사이트를 만든다
├── mkdocs-internal.yml   # 내부 사이트 설정        ┘ (external.yaml / internal.yaml 변수로 Jinja 템플릿 처리)
├── justfile              # just install / serve-external / lint / test
├── pyproject.toml, uv.lock   # Python 의존성 (uv)
└── README.md, CONTRIBUTING.md, ATTRIBUTIONS.md, LICENSE
```

- **docs = 읽는 것, scripts = 돌리는 것.** 레시피 문서 안의 `uv run scripts/examples/...` 명령이 scripts/ 를 가리킨다.
- 동영상·이미지가 많아 **Git LFS가 필수**다 (안 깔면 mp4가 작은 포인터 텍스트 파일로 받아진다).

## 2. 문서 사이트 메뉴 (docs/)

| 메뉴 | 폴더 | 내용 |
|---|---|---|
| Getting Started | `getting_started/` | 설치(`setup.md`), 클라우드 실행(Brev, Nebius), **Prompt Guide**(Reason 2 프롬프트 작성법) |
| Gallery | `gallery/` | 분야별 결과 예시: AV · Robotics · Vision AI |
| **Recipes** | `recipes/` | ★ 핵심. 아래 3절 |
| Core Concepts | `core_concepts/` | Control Modalities · Data Curation · Post-Training · **Evaluation**(Predict/Transfer/Reason 평가, *Reason as Reward*) · Distillation(Predict 2.5, Transfer 1 증류) |
| Glossary / FAQ | `glossary.md`, `faq.md` | 용어, 자주 묻는 질문 |

## 3. 레시피 구조

### 3-1) 폴더: **작업 종류 → 모델 → 레시피**
```
docs/recipes/
├── inference/          # 학습 없이 공개 모델 그대로 (프롬프트·설정만)
│   ├── predict2/       #   inference-its (교통 이미지 Text2Image)
│   ├── transfer1/      #   gr00t-mimic, inference-x-mobility, inference-warehouse-mv, its-weather-augmentation
│   ├── transfer2_5/    #   inference-carla-sdg-augmentation, inference-real-augmentation, biotrove, image-prompt
│   └── reason2/        #   worker_safety, intbot_edge_vlm (Jetson Thor), intbot_showcase, vss
├── post_training/      # 내 데이터로 파인튜닝 (LoRA / SFT / full)
│   ├── predict2/       #   cosmos_policy, gr00t-dreams, its-accident
│   ├── predict2_5/     #   surgical_robotics, sports(LoRA)
│   ├── transfer2_5/    #   agtec_scenarios_single_view (농업, depth), av_world_scenario_maps (멀티뷰)
│   ├── reason1/        #   temporal_localization, spatial-ai-warehouse, wafermap, physical-plausibility, ...
│   └── reason2/        #   av_3d_grounding, video_caption_vqa, intelligent-transportation, physical-plausibility
├── data_curation/      # predict2_data, embedding_analysis, outlier_detection, cosmos_cabr (영상 압축)
└── end2end/            # 여러 모델을 잇는 전체 파이프라인: gr00t-dreams, smart_city_sdg
```

### 3-2) 분야별 보기 (사이트의 "All recipes", 총 36개)

| 분야 | 개수 | 대표 레시피 (모델) |
|---|---|---|
| 🤖 **Robotics** | 12 | 농업 로봇 인식 이미지 (Transfer 2.5) · Jetson Thor 엣지 VLM (Reason 2) · **GR00T-Dreams** (Predict 2.5 + Reason 2) · **Cosmos Policy** (Predict 2.5) · 수술 로봇 시뮬레이터 (Predict 2.5) · 창고 멀티뷰 Sim2Real, **GR00T-Mimic**, **X-Mobility 내비게이션 Sim2Real** (Transfer 1) · 창고 Spatial AI, MimicGen 시간 구간 찾기 (Reason 1) |
| 🚗 **Autonomous Vehicles** | 12 | 3D 차량 grounding, AV 캡션·VQA (Reason 1/2) · World Scenario Map 멀티뷰 (Transfer 2.5) · **CARLA Sim2Real** (Transfer 2.5) · 교통 사고 생성 (Predict 2) · 날씨 증강 (Transfer 1) · Smart City SDG (end2end) |
| 👁️ **Vision AI** | 12 | 작업자 안전, 영상 검색·요약 VSS (Reason 2) · 물리적 타당성 판정 (Reason 1/2) · 웨이퍼맵 불량 분류 (Reason 1) · 멀티컨트롤·스타일 가이드 (Transfer 2.5) · 스포츠 LoRA (Predict 2.5) · 임베딩 클러스터링·이상치 (Curator) |

### 3-3) 레시피 한 편은 이렇게 생겼다
대부분 같은 순서라서, 하나를 읽으면 나머지도 빨리 읽힌다.

1. 맨 위 표: **Model | Workload(Inference/Post-training) | Use Case**
2. `setup.md` 링크: 대부분 "해당 모델 저장소의 setup 문서를 따르라"
3. **왜 필요한가** (도메인 문제)
4. 데이터 준비 → 설정(JSON/프롬프트) → 실행 명령
5. 결과 영상·표 → (post-training이면) 평가 지표

예: Transfer 2.5 Sim2Real 레시피의 설정 JSON
```json
{
  "prompt_path": "assets/car_example/car_prompt.json",
  "output_dir": "outputs/car_edge",
  "video_path": "assets/car_example/car_input.mp4",
  "control_weight": 1.0,
  "edge": { "control_path": "assets/car_example/edge/car_edge.mp4" }
}
```
→ `"edge"` 자리를 `"seg"`, `"depth"`로 바꾸면 다른 제어를 쓴다.

예: post-training 후 추론 (농업 레시피)
```bash
python examples/inference.py \
  --params_file agriculture_spec.json \
  --checkpoint_path ${CKPT_DIR}/checkpoint_ema_bfloat16.pt \
  -o outputs/validation/
```
예: post-training 실행은 거의 항상 `torchrun --nproc_per_node=8 ... -m scripts.train --config=... -- experiment=...` 꼴 (GPU 8장 기준).

## 4. 요구 사항 (Getting Started 기준)

| 항목 | 내용 |
|---|---|
| GPU | 추론 **1장 이상**, 학습 **4장 이상(8장 권장)**, Ampere 이상 (A100, H100) |
| OS | **Ubuntu 24.04** / 22.04 / 20.04 (레시피 실행은 Linux만) |
| SW | Python 3.10+, CUDA 12.4+, Docker, NVIDIA Container Toolkit 1.16.2+ |
| 계정 | Hugging Face 계정·토큰 (모델 체크포인트 다운로드) |

> 💡 집 PC의 RTX 한 장으로는 Reason 2-2B 추론, Transfer/Predict 소규모 추론 정도가 현실적이다. 학습 레시피는 클라우드(Brev, Nebius) 가이드를 본다.

## 5. Ubuntu 24.04에서 문서 사이트 띄워 보기 (GPU 불필요)
```bash
sudo apt update && sudo apt install -y git-lfs
git lfs install
```
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
uv tool install -U rust-just
```
```bash
git clone https://github.com/nvidia-cosmos/cosmos-cookbook.git ~/cosmos-cookbook
cd ~/cosmos-cookbook
just install
just serve-external
```
→ 브라우저에서 http://localhost:8000

레시피 목록을 터미널에서 빠르게 훑기:
```bash
cd ~/cosmos-cookbook/docs/recipes && find . -name '*.md' ! -name SUMMARY.md | sort
```
특정 키워드(예: Isaac)가 나오는 레시피 찾기:
```bash
grep -rl -i 'isaac' ~/cosmos-cookbook/docs/recipes --include=*.md
```

## 6. 추천 읽는 순서 (Isaac Sim/Lab 사용자 기준)

| # | 읽을 것 | 왜 |
|---|---|---|
| 1 | `core_concepts/control_modalities/overview.md` | Isaac에서 뽑는 depth·seg가 Transfer 입력으로 어떻게 쓰이는지 → [03 노트](03_Transfer-Control-Modalities.md) |
| 2 | `recipes/inference/transfer2_5/inference-carla-sdg-augmentation/` | 시뮬레이터 영상 → 실사, **행동(라벨) 보존** 확인 |
| 3 | `recipes/inference/transfer1/inference-warehouse-mv/` | **Isaac Sim Replicator** 창고 데이터 증강, 검출 성능 표 |
| 4 | `recipes/inference/transfer1/inference-x-mobility/` | **Isaac Sim MobilityGen** 내비게이션 데이터 |
| 5 | `recipes/inference/transfer1/gr00t-mimic/` → `end2end/gr00t-dreams/` | 조작 데모 → 합성 궤적 |
| 6 | `recipes/post_training/reason1/temporal_localization/` | **Isaac Lab** cube stacking·nut pouring 영상의 이벤트 시간 찾기 |
| 7 | `core_concepts/evaluation/reason_as_reward.md` | 생성 데이터 자동 판정 |
| 8 | `recipes/post_training/predict2/cosmos_policy/` | 월드 모델을 그대로 정책으로 |

## 헷갈리기 쉬운 점
- **Cookbook을 clone해도 모델은 안 받아진다.** 모델·추론 코드는 `cosmos-transfer2.5` 같은 모델 저장소를 따로 설치하고, 체크포인트는 Hugging Face에서 받는다.
- **폴더 이름의 버전**: `post_training/predict2/cosmos_policy`는 폴더는 predict2지만 레시피는 **Predict 2.5로 업그레이드**됐다. 폴더명보다 레시피 맨 위 표의 Model 칸을 믿는다.
- **internal vs external**: `just serve-internal`은 NVIDIA 내부용 설정이다. 우리는 `serve-external`.

## 연결된 노트
- 이전: [01_Cosmos-Models.md](01_Cosmos-Models.md) · 다음: [03_Transfer-Control-Modalities.md](03_Transfer-Control-Modalities.md)
- Git LFS·clone: [../../Git-GitHub/02_GitHub-Basics.md](../../Git-GitHub/02_GitHub-Basics.md) · Docker: [../../Docker/](../../Docker/)
