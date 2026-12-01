---
title: Isaac Sim / Isaac Lab에서 Cosmos 쓰기
aliases: [Isaac x Cosmos, Isaac Cosmos 연계, Sim2Real 증강, 합성 데이터 루프]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Cosmos-Cookbook
level: 중급
status: growing
source:
  - cosmos-cookbook recipes (inference-warehouse-mv, inference-x-mobility, gr00t-mimic, gr00t-dreams, temporal_localization, carla-sdg)
  - cosmos-cookbook docs/getting_started/prompt_guide/reason_guide.md, core_concepts/evaluation/reason_as_reward.md
  - Isaac Lab release/3.0.0 API (이 저장소의 examples/ 스타일)
updated: 2026-12-01
---

# Isaac Sim / Isaac Lab에서 Cosmos 쓰기

> **한 줄 요약**: Isaac은 **정답(라벨)이 공짜인 데이터**를 만들고, Cosmos는 그 데이터를 **진짜처럼·다양하게** 만들고 **걸러낸다**.

![pipeline](images/cosmos_03_isaac_pipeline.png)

## 1. 어떤 Isaac 기능이 어떤 Cosmos 레시피와 이어지나

| Isaac 쪽 (만드는 것) | Cosmos 쪽 (하는 일) | Cookbook 레시피 | 결과 |
|---|---|---|---|
| **Isaac Sim Replicator (Agent)**: 창고 멀티카메라 RGB + depth + seg | Transfer 1로 조명·질감·노이즈 변형 (모든 카메라에 같은 프롬프트) | `inference/transfer1/inference-warehouse-mv` | 사람·Nova Carter 검출 mAP50 0.627 → 0.742 |
| **Isaac Sim MobilityGen**: 이동 로봇 주행 데이터 (Nav2 teacher, 랜덤 행동) | Transfer 1로 실사화 → X-Mobility 학습 | `inference/transfer1/inference-x-mobility` | 내비게이션 정책 Sim2Real |
| **Isaac Lab Mimic / GR00T-Mimic**: 소수 사람 데모 → 많은 조작 데모 | Transfer로 데모 영상의 겉모습 다양화 | `inference/transfer1/gr00t-mimic` | 조작 정책용 데이터 |
| GR1 휴머노이드 실제/시뮬 데이터 | **Predict 2.5** post-train → 새 궤적 영상, **Reason 2**가 판정 | `end2end/gr00t-dreams` | 새 환경·새 동작 궤적 |
| **Isaac Lab** cube stacking, humanoid nut pouring 영상 | **Reason 1** SFT로 "몇 초에 잡았나" 찾기 | `post_training/reason1/temporal_localization` | 데모 자동 구간 나누기 |
| 아무 시뮬 영상 + depth/seg | **Transfer 2.5** Sim2Real (구조 보존) | `inference/transfer2_5/inference-carla-sdg-augmentation` | 이상 상황(역주행 등) 실사 데이터 |

> 💡 공통 패턴: **(1) Isaac에서 RGB + 정답 채널 녹화 → (2) 제어 영상으로 변환 → (3) Transfer로 N배 증강 → (4) Reason으로 판정 → (5) 학습 후 다시 Isaac에서 평가.**

## 2. 실습 A — GPU 없이 파이프라인 손에 익히기 (5분)
Isaac·Cosmos 없이, "시뮬레이터 같은" 합성 영상으로 (2)단계를 끝까지 돌려 본다.
```bash
cd ~/physical-ai-notes
./tools/setup_linux.sh
```
```bash
.venv/bin/python 05_Tools-and-Platforms/NVIDIA-Stack/Cosmos-Cookbook/code/control_tools.py demo --out ~/cosmos_demo
```
```bash
ls ~/cosmos_demo
xdg-open ~/cosmos_demo/controls_preview.png
```
결과 (이 노트 작성 때 실제로 실행한 출력):
```
[OK] .../rgb.mp4  (60 frames, 320x180, 15 fps)
[OK] .../edge.mp4 ... depth.mp4 ... seg.mp4 ... mask_robot.mp4
[가중치] 입력: {'edge': 0.6, 'depth': 0.4, 'seg': 0.4, 'vis': 0.2} (합 1.60)
[가중치] 실제 적용: {'edge': 0.375, 'depth': 0.25, 'seg': 0.25, 'vis': 0.125} ← 정규화됨
[OK] .../spec.json
```
- `mask_robot.mp4`: 로봇(seg id 2)만 흰색 → "로봇만 바꾸기"용 마스크
- `spec.json`: Transfer 2.5에 넘길 설정 (프롬프트 + 제어 경로 + 가중치)

✏️ 해 보기
1. `run_demo()`의 `weights`를 `{"edge": 0.5, "depth": 0.3, "vis": 0.2}`로 바꾸면? → 합 1.0, **정규화 없음**.
2. `make_edge(rgb, bright=0)`으로 바꿔 edge.mp4를 비교 → 어두운 로봇 윤곽이 어떻게 달라지나?

## 3. 실습 B — Isaac Lab 3.0에서 제어 영상 녹화하기 (GPU 필요)

📄 [code/isaaclab_record_controls.py](code/isaaclab_record_controls.py)

장면: 선반 2개 + 팔레트가 있는 창고 통로, 상자 모양 로봇이 1.2 m/s로 직진. 입구의 고정 카메라(1280×720, 30 fps)가 **rgb / distance_to_image_plane / semantic_segmentation**을 매 프레임 저장한다.

핵심 코드 ① — **의미 태그**를 붙여야 seg 영상에 클래스가 나온다:
```python
spawn=sim_utils.CuboidCfg(..., semantic_tags=[("class", "shelf")])
```
핵심 코드 ② — 카메라 한 대로 세 채널을 동시에:
```python
cam = CameraCfg(
    prim_path="/World/Cam", height=720, width=1280,
    data_types=["rgb", "distance_to_image_plane", "semantic_segmentation"],
    colorize_semantic_segmentation=False,   # 색 대신 정수 id → 마스크 만들기 쉽다
    spawn=sim_utils.PinholeCameraCfg(focal_length=18.0, clipping_range=(0.1, 30.0)),
    offset=CameraCfg.OffsetCfg(pos=(-2.0, 0.0, 2.0), rot=(0.9763, 0.0, 0.2164, 0.0), convention="world"),
)
```
- `rot=(0.9763, 0, 0.2164, 0)` = y축으로 25° 회전 = **25° 아래를 내려다봄** (cos 12.5°, sin 12.5°; 쿼터니언은 반각). → [[01_Frames-and-Rotations]]
- 처음 10프레임은 버린다 (렌더러가 안정될 때까지).
- 기록 길이 기본 121프레임 (30 fps에서 약 4초). Transfer 2.5가 한 번에 처리하는 길이에 맞춘 값이다.

실행:
```bash
cd ~/physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/examples
./run_isaaclab.sh ../Cosmos-Cookbook/code/isaaclab_record_controls.py --headless
```
→ `examples/outputs/cosmos_controls.npz` (rgb, depth, seg, fps, 클래스 id 표)

변환 (노트 저장소 venv, GPU 불필요):
```bash
cd ~/physical-ai-notes
.venv/bin/python 05_Tools-and-Platforms/NVIDIA-Stack/Cosmos-Cookbook/code/control_tools.py from-npz \
  --npz 05_Tools-and-Platforms/NVIDIA-Stack/examples/outputs/cosmos_controls.npz \
  --out ~/cosmos_inputs/warehouse --edge_from seg --mask_label 3
```
- `--edge_from seg`: Canny 대신 **분할 경계**로 엣지를 만든다. 시뮬레이터만 가능한 방법이라 색이 비슷한 물체도 윤곽이 깨끗하다. (Canny와 둘 다 만들어 비교해 볼 것)
- `--mask_label 3`: 출력에 찍힌 `[INFO] semantic ids:` 표를 보고 로봇 id를 넣는다 (id 번호는 실행마다 다를 수 있다).

> ⚠️ 이 스크립트는 Isaac Lab release/3.0.0 API(`launch_simulation`, `.torch`)로 썼고, 노트 작성 환경에 GPU가 없어 **Isaac에서 직접 실행해 보지는 못했다**. 오류가 나면 `semantic_tags`, `colorize_semantic_segmentation`, `cam.data.info` 이름을 설치한 Isaac Lab 문서와 비교한다. `control_tools.py`(변환)와 `reason_critic.py`(판정)는 가짜 데이터·가짜 서버로 실행해 확인했다.

## 4. 실습 C — Cosmos Transfer 2.5로 실사화 (GPU: A100/H100급 권장)
1. cosmos-transfer2.5 저장소를 설치한다 (https://github.com/nvidia-cosmos/cosmos-transfer2.5 의 `docs/setup.md`, Docker 권장, Hugging Face 토큰 필요).
2. 실습 B의 `~/cosmos_inputs/warehouse/` 를 그 저장소에서 보이는 곳에 둔다.
3. 설치한 버전의 `docs/inference.md` 예제 JSON과 `spec.json`의 필드 이름을 맞춘 뒤 실행:
```bash
python examples/inference.py --params_file ~/cosmos_inputs/warehouse/spec.json -o outputs/warehouse_real/
```
4. 프롬프트만 바꿔 여러 번 → 날씨·조명 변형. 한 번에 여러 개를 돌릴 때는 spec 파일을 여러 개 만든다:
```bash
cd ~/cosmos_inputs/warehouse
for p in "bright daylight from skylights" "dim night shift lighting" "dusty air with sun beams"; do
  name=$(echo "$p" | tr ' ' '_')
  jq --arg p "A real warehouse aisle with metal shelves, a black mobile robot, $p, realistic CCTV footage." \
     '.prompt = $p | .output_dir = "outputs/'"$name"'"' spec.json > "spec_$name.json"
done
ls spec_*.json
```
(`jq`가 없으면 `sudo apt install -y jq`)

✅ 확인할 것
- 생성 영상의 로봇 위치를 원본 seg 마스크와 겹쳐 본다 → 어긋나면 edge 가중치를 올리거나 seg 가중치를 내린다.
- 선반에 원본에 없던 물체가 생기면(환각) → seg·guidance를 낮춘다 ([03](03_Transfer-Control-Modalities.md) 5절 표).

## 5. 실습 D — Cosmos Reason 2로 데모·생성 영상 걸러내기

📄 [code/reason_critic.py](code/reason_critic.py) — 표준 라이브러리만 쓴다.

Cookbook Prompt Guide의 규칙을 그대로 코드로 옮겼다:
| 규칙 | 코드 |
|---|---|
| system 프롬프트는 짧게 `You are a helpful assistant.` | `build_messages()` |
| **영상이 텍스트보다 먼저** | `content=[video_url, text]` |
| 추론을 켜려면 질문 뒤에 `<think>` 형식 안내문 | `THINK_SUFFIX` |
| 추론 켬: temperature 0.6, top_p 0.95, top_k 20, presence_penalty 0 | `sampling(True)` |

판정 규칙: **물리 위반 "No" + 과제 성공 "Yes" → keep**, 아니면 reject.

```bash
cd ~/physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/Cosmos-Cookbook/code
python3 reason_critic.py --dry-run --task "stack the red cube on the blue cube" ~/demos/*.mp4
```
```bash
python3 reason_critic.py --server http://localhost:8000 --model nvidia/Cosmos-Reason2-2B \
  --task "stack the red cube on the blue cube" ~/demos/*.mp4
```
출력 예 (가짜 서버로 확인한 형식):
```
--- demo_003.mp4 [physics]
  think: looks fine
  answer: No, nothing violates physics.
--- demo_003.mp4 [task]
  think: box moved
  answer: Yes, the box was pushed.
==> KEEP
[OK] results.csv: keep 2 / 2 (100%)
```
Isaac Lab 데모 영상 만들기: Isaac Lab 학습·재생 스크립트의 영상 녹화 옵션(2.x는 `--video`, 3.0은 `--help`로 이름 확인)이나 실습 B의 rgb.mp4를 쓴다. 서버는 cosmos-reason2 저장소 README의 vLLM 안내를 따른다 (RTX 한 장이면 2B 모델부터).

✏️ 해 보기
1. `QUESTIONS`에 "Did the gripper drop the cube at any time?" 같은 **과제 맞춤 질문**을 추가하고 `decide()` 규칙을 바꿔 본다.
2. 일부러 실패한 데모(큐브를 놓친 것)를 섞고 reject되는지 본다 → Reason이 **놓친 비율**(false keep)을 세어 본다.
3. 같은 영상을 `--no-reasoning`으로 다시 → 속도와 답이 어떻게 달라지나?

## 6. 아이디어 모음 — 내 프로젝트에 붙이기

| 내가 하는 것 (이 저장소의 노트) | Cosmos를 붙이는 법 |
|---|---|
| AMR 센서·안전 필드 ([[AMR-Sensors]], `examples/amr_sensors.py`) | 같은 통로 시나리오를 Transfer로 "어두운 창고", "바닥 반사가 심한 창고"로 → 카메라 기반 장애물 검출기의 강건성 시험 |
| Isaac ROS 사람 분할 ([Isaac-ROS-Segmentation](../Isaac-ROS-Segmentation/)) | Isaac Sim 작업자 영상 + seg를 Transfer로 실사화 → PeopleSemSegNet 재학습·평가 데이터, **라벨은 Isaac seg 그대로** |
| 휴머노이드 센서 (`examples/humanoid_sensors.py`) | 머리 카메라 영상을 Reason 2에 "다음 행동은?" 질문 → 행동 예측 데모 |
| Isaac Lab RL 정책 평가 | 정책 롤아웃 영상을 Reason 2로 "성공/실패 + 이유" 자동 기록 → 실패 유형 통계 |
| Nova Carter OmniGraph 주행 ([08_Projects](../../../08_Projects-and-Labs/2026-11-30_Nova-Carter-OmniGraph-ROS2.md)) | 주행 녹화를 Predict 2.5 Video2World에 넣어 "다음 2초" 예측 → 실제 시뮬 결과와 비교 (월드 모델 정확도 체감) |

## 7. 자주 막히는 곳

| 증상 | 원인 | 해결 |
|---|---|---|
| seg 영상이 전부 0 | 물체에 `semantic_tags`가 없음 | spawn cfg마다 `semantic_tags=[("class", "...")]` |
| depth 영상이 하얗게/까맣게 날아감 | near/far 범위가 장면과 안 맞음 | `--near/--far`를 장면 거리(예: 0.3~30 m)에 맞춤, 학습·추론 동일하게 |
| Transfer 결과에서 로봇이 사라지거나 모양이 바뀜 | seg·guidance가 높고 edge가 약함 | edge ↑, seg ↓, 로봇 마스크로 seg 적용 범위 제한 |
| 가중치를 키웠는데 변화 없음 | 합 > 1이라 정규화됨 | 합 ≤ 1 범위에서 조절 |
| Reason 답이 Yes/No로 시작 안 함 | 형식 지시가 약함 | 질문에 "Reply with 'Yes' or 'No' first" 유지, 추론 끄고 비교 |
| Cookbook 명령 그대로인데 안 됨 | 모델 저장소 버전이 바뀜 (Cookbook은 유지보수 모드) | 모델 저장소의 최신 `docs/inference.md` 우선, Cosmos 3 문서 확인 |

## 연결된 노트
- 이전: [03_Transfer-Control-Modalities.md](03_Transfer-Control-Modalities.md)
- Isaac Lab 3.0 설치·카메라 설정: [../Isaac-Sensor-Setup.md](../Isaac-Sensor-Setup.md) · 범용 실행기: [../examples/run_isaaclab.sh](../examples/run_isaaclab.sh)
- 개념: [[Sim-to-Real]], [[Synthetic-Data]], [[Domain-Randomization]], [[World-Models]]
