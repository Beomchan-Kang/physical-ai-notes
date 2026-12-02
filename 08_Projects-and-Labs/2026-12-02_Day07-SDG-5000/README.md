---
title: 공식 과정처럼 5000장으로 팔레트잭 탐지 학습하기 (Isaac Sim 5.1 + YOLO11n)
aliases: [SDG 5000장, 공식 SDG 재현, palletjack 5000]
category: 08_Projects-and-Labs
level: 입문~중급
status: draft
source:
  - NVIDIA-AI-IOT/synthetic_data_generation_training_workflow (local/generate_data.sh, palletjack_sdg/standalone_palletjack_sdg.py)
  - 7일차 수업 7-4, 7-5, 7-6
updated: 2026-12-02
---

# 공식 과정처럼 5000장으로 팔레트잭 탐지 학습하기

> 7일차 수업에서는 600장(약 2분)으로 줄여서 했다. 이 노트는 **공식 과정의 5000장**을 Isaac Sim 5.1 + YOLO11n으로 해 보는 순서다.
> 수업 정리: [../2026-12-02_Day07-HIL-and-SDG.md](../2026-12-02_Day07-HIL-and-SDG.md) · 용어: [../2026-12-02_Day07-Terms.md](../2026-12-02_Day07-Terms.md)
>
> ⚠️ 이 노트의 스크립트(`code/sdg_palletjack_official51.py`)는 GPU가 없는 환경에서 만들었다. 파이썬 문법, 공식 원본과 목록이 같은지, 에셋 88개가 Isaac Sim 5.1 서버에 있는지는 확인했다. **실제 Isaac Sim 5.1에서는 아직 돌려 보지 않았다.** 그래서 2단계에서 **20장 시험**부터 한다.

## 0. 공식 5000장은 무엇으로 되어 있나

공식 `local/generate_data.sh`는 스크립트를 **세 번** 돌려 5000장을 만든다.

| 묶음 | 장 수 | `--distractors` | 방해물 | 왜 이렇게 나누나 |
|---|---|---|---|---|
| ① 창고 소품 | 2000 | `warehouse` | 콘, 표지판, 통, 상자, 상자 더미(RackPile) 등 62개 | 실제 창고에 있을 법한 "헷갈리는 물건" |
| ② 다른 곳 소품 | 2000 | `additional` | **병원·사무실** 소품 34개 (침대, 휠체어, 의자, 정수기…) | 창고에 **없던** 물체도 보여 줘 **내용 차이**를 줄임 |
| ③ 방해물 없음 | 1000 | `None` | 없음 | 팔레트잭만 또렷이 보이는 쉬운 장면 |

**수업(600장)과 공식(5000장)의 차이**

| | 수업 `sdg_palletjack.py` | 공식 (이 노트의 5.1 포팅) |
|---|---|---|
| 양 | 500 + 100 | 2000 + 2000 + 1000 |
| 방해물 종류 | 창고 10종 × 2 / 없음 | 창고 31종 × 2 / **병원·사무실 34종** / 없음 |
| 바닥·벽 재질 랜덤화 | 없음 | **있음** (텍스처 31종, 거칠기, 금속성, 발광) |
| 조명 | 3000~25000, 3개 중 2개 켬 | 평균 100000(편차 600000), **7개 중 1개** 켬 |
| 방해물 크기 | 그대로 | 1~1.5배 무작위 |

→ 양만 많은 게 아니라 **다양성도 훨씬 크다.** 7일차 LOCO 시험에서 랩 씌운 짐을 팔레트잭으로 잡은 오탐(내용 차이)이 줄어드는지 보는 것이 이 실습의 목표다.

## 1단계. 준비 확인

🅰️ PC A · 호스트 터미널 — 디스크 남은 공간:
```bash
df -h ~
```

🅰️ PC A · 호스트 터미널 — 수업 때 만든 600장이 차지하는 크기:
```bash
du -sh ~/nvidia_dli/work/day07/sdg/v2_warehouse
```
- **왜 보나?** KittiWriter는 그림(rgb)만이 아니라 분할 마스크와 깊이(depth)도 함께 저장해서 용량이 크다.
- **어림하기**: 500장 폴더 크기 × 10 ≈ 5000장 크기. 예를 들어 2 GB가 나오면 5000장은 약 **20 GB**다. `df`의 Avail이 이보다 넉넉한지 확인한다.

🅰️ PC A · 호스트 터미널 — 공식 저장소가 있는지 (수업 때 받은 곳):
```bash
ls ~/nvidia_dli/day07/sdg_workflow
```
- `README.md  cloud  images  local  palletjack_sdg`가 보이면 된다.
- 없으면 받는다:
```bash
git clone https://github.com/NVIDIA-AI-IOT/synthetic_data_generation_training_workflow.git ~/nvidia_dli/day07/sdg_workflow
```

## 2단계. 왜 공식 스크립트를 그대로 못 돌리나 (확인만)

🅰️ PC A · 호스트 터미널:
```bash
~/nvidia_dli/isaacsim/python.sh ~/nvidia_dli/day07/sdg_workflow/palletjack_sdg/standalone_palletjack_sdg.py --num_frames 5
```
- 예상: `ModuleNotFoundError: No module named 'omni.isaac.kit'` 같은 에러로 멈춘다.
- **왜?** 원본은 Isaac Sim 4.x 이름(`omni.isaac.kit`, `omni.isaac.core.utils.*`)을 쓴다. Isaac Sim 5.x에서는 이 이름들이 `isaacsim`, `isaacsim.core.utils.*`로 바뀌었다.
- 그래서 원본을 **5.1 이름으로 옮긴** `sdg_palletjack_official51.py`를 쓴다. 원본에서 바꾼 것은 파일 맨 위 설명에 적어 두었다.
  - import 이름을 5.1용으로 바꿈
  - `--headless` 버그를 고침
  - `--seed` 옵션을 추가함
  - `--lights` 옵션을 추가함
  - 창고 자체 레이블을 지우는 함수를 뺌 (변환 단계에서 어차피 `palletjack`만 남기므로)
- 장면, 방해물 목록, 랜덤화 값은 원본과 **같다** (목록이 같은지 코드로 대조해 봄).

## 3단계. 5.1용 스크립트 가져오기

🅰️ PC A · 호스트 터미널 — 이 노트 저장소 최신 받기:
```bash
cd ~/physical-ai-notes
```
```bash
git pull
```

🅰️ PC A · 호스트 터미널 — 수업 실습 폴더로 복사:
```bash
cp ~/physical-ai-notes/08_Projects-and-Labs/2026-12-02_Day07-SDG-5000/code/sdg_palletjack_official51.py ~/nvidia_dli/day07/labs/
```
- **왜 복사?** 수업 스크립트(`sdg_palletjack.py`, `kitti_to_yolo.py`)와 같은 폴더에 두면 명령이 수업 때와 같은 모양이 된다.

## 4단계. 20장 시험 생성 (꼭 먼저!)

🅰️ PC A · 호스트 터미널:
```bash
cd ~/nvidia_dli/day07/labs
```
```bash
~/nvidia_dli/isaacsim/python.sh sdg_palletjack_official51.py --num_frames 20 --distractors additional --data_dir ~/nvidia_dli/work/day07/sdg/test20
```
- **왜 20장부터?** 5000장은 수십 분 걸린다. 스크립트가 5.1에서 잘 도는지, 그림이 괜찮은지 **1~2분 안에** 먼저 확인한다.
- **왜 `additional`로 시험?** 수업에서 안 써 본 병원·사무실 에셋이 잘 불러와지는지 확인하려고.
- 처음에는 에셋(텍스처 31장, 소품 수십 개)을 내려받느라 오래 걸린다. "**Force Quit / Wait**" 창이 뜨면 **Wait**.
- `--headless`를 주지 않았으므로 창이 뜬다. 바닥·벽 무늬가 매 프레임 바뀌는 것을 볼 수 있다.

🅰️ PC A · 호스트 터미널 — 결과 개수 확인 (20이 나와야 함):
```bash
ls ~/nvidia_dli/work/day07/sdg/test20/Camera/rgb | wc -l
```

🅰️ PC A · 호스트 터미널 — 레이블 한 파일 보기:
```bash
cat ~/nvidia_dli/work/day07/sdg/test20/Camera/object_detection/0.txt
```
- `palletjack 0.00 0 0.00 ...` 줄이 있으면 정답 자동 생성이 되는 것이다. (그 그림에 팔레트잭이 안 찍혔으면 없을 수도 있다 → 다른 번호 파일도 본다.)

🅰️ PC A · 호스트 터미널 — 그림 폴더 열어 눈으로 보기:
```bash
xdg-open ~/nvidia_dli/work/day07/sdg/test20/Camera/rgb
```
- **확인할 것**: 너무 까만 그림, 너무 하얀 그림이 대부분이면 조명 값이 이 PC에 안 맞는 것이다.
  - 공식 조명은 7개 중 1개만 켜고 세기 편차가 매우 커서 **어두운 그림이 꽤 많다.** 공식 값이니 일부러 그대로 두었다.
  - 대부분 못 쓸 정도라면 `--lights course`를 붙여 수업 조명 값으로 바꾼다 (7-4에서 하얗게 날아가던 문제를 고친 값).

## 5단계. 5000장 생성 (공식 구성 그대로, 3번 실행)

🅰️ PC A · 호스트 터미널 (한 줄씩, 하나가 끝나 창이 닫히면 다음):
```bash
~/nvidia_dli/isaacsim/python.sh sdg_palletjack_official51.py --headless --num_frames 2000 --distractors warehouse --seed 11 --data_dir ~/nvidia_dli/work/day07/sdg/official_warehouse
```
```bash
~/nvidia_dli/isaacsim/python.sh sdg_palletjack_official51.py --headless --num_frames 2000 --distractors additional --seed 22 --data_dir ~/nvidia_dli/work/day07/sdg/official_additional
```
```bash
~/nvidia_dli/isaacsim/python.sh sdg_palletjack_official51.py --headless --num_frames 1000 --distractors None --seed 33 --data_dir ~/nvidia_dli/work/day07/sdg/official_none
```
| 조각 | 왜 |
|---|---|
| `--headless` | 창을 그리지 않아 조금 빠르다. 4단계에서 눈으로 확인했으니 이제 생략 |
| `--seed 11 / 22 / 33` | 묶음마다 **다른 장면**이 나오게. 같은 seed를 다시 쓰면 같은 데이터가 다시 나온다 (재현 가능) |
| `--distractors None` | 대문자 N. 공식 스크립트의 표기 그대로 |
- **걸리는 시간**: 수업 PC에서 500장이 71초였지만, 공식 버전은 재질 랜덤화가 더해져 더 느리다. 4단계의 20장 시간으로 어림한다 (예: 20장에 1분이면, 앱 시작 시간을 빼고 2000장은 수십 분).
- 중간에 멈추면 그 묶음만 다시 돌리면 된다 (같은 `--data_dir`이면 덮어씀).

🅰️ PC A · 호스트 터미널 — 개수 확인 (2000, 2000, 1000):
```bash
ls ~/nvidia_dli/work/day07/sdg/official_warehouse/Camera/rgb | wc -l
```
```bash
ls ~/nvidia_dli/work/day07/sdg/official_additional/Camera/rgb | wc -l
```
```bash
ls ~/nvidia_dli/work/day07/sdg/official_none/Camera/rgb | wc -l
```

## 6단계. KITTI → YOLO 변환 (수업 스크립트 그대로)

🅰️ PC A · 호스트 터미널:
```bash
source ~/nvidia_dli/venv_yolo/bin/activate
```
```bash
cd ~/nvidia_dli/work/day07
```
```bash
python ~/nvidia_dli/day07/labs/kitti_to_yolo.py sdg/official_warehouse sdg/official_additional sdg/official_none --out yolo_5000
```
- 7-5와 같다: `palletjack`만 남기고, 10%를 검증용으로 떼고, 그림은 링크로 만든다.
- 끝에 나오는 **상자 수, 팔레트잭 없는 그림 수**를 적어 둔다 (수업 600장: 상자 1774개, 없는 그림 38장).

## 7단계. 학습

🅰️ PC A · 호스트 터미널 (`(venv_yolo)` 켠 상태):
```bash
~/nvidia_dli/venv_yolo/bin/yolo detect train model=yolo11n.pt data=yolo_5000/data.yaml epochs=40 imgsz=640 batch=16 project=$PWD/runs name=official5000
```
- 7-5와 **같은 설정**(모델, epoch, 크기, batch)으로 한다. **데이터만 바꿔야** 600장 결과와 비교할 수 있다.
- 시간 어림: 600장이 86초였으니 약 8배 → **10~15분** 정도.
- GPU 메모리가 모자라다는 에러(`CUDA out of memory`)가 나면 `batch=8`로 줄인다.
- 결과: `runs/official5000/weights/best.pt`

## 8단계. 공정하게 비교하기 (같은 시험지 두 장)

모델 두 개(600장 `all`, 5000장 `official5000`)를 **두 검증셋 모두**로 시험한다.
- **왜 두 개?** 자기 데이터의 검증셋에서만 재면, "시험지가 쉬워서 점수가 높은 것"일 수 있다. 서로 상대의 검증셋으로도 재 봐야 공정하다.

🅰️ PC A · 호스트 터미널 (한 줄씩):
```bash
~/nvidia_dli/venv_yolo/bin/yolo detect val model=runs/all/weights/best.pt data=yolo_all/data.yaml
```
```bash
~/nvidia_dli/venv_yolo/bin/yolo detect val model=runs/official5000/weights/best.pt data=yolo_all/data.yaml
```
```bash
~/nvidia_dli/venv_yolo/bin/yolo detect val model=runs/all/weights/best.pt data=yolo_5000/data.yaml
```
```bash
~/nvidia_dli/venv_yolo/bin/yolo detect val model=runs/official5000/weights/best.pt data=yolo_5000/data.yaml
```

기록표 (빈칸을 채운다):
| 모델 \ 시험지 | 600장 검증셋 mAP50 | 600장 검증셋 mAP50-95 | 5000장 검증셋 mAP50 | 5000장 검증셋 mAP50-95 |
|---|---|---|---|---|
| 600장 (`all`) | 0.93 (수업) | 0.83 (수업) | | |
| 5000장 (`official5000`) | | | | |

**예상과 해석 포인트**
- 5000장 검증셋은 재질·조명·방해물이 훨씬 다양해서 **더 어려운 시험지**다. 600장 모델은 여기서 점수가 많이 떨어질 가능성이 높다 → "본 적 없는 다양성"에 약하다는 뜻.
- 600장 검증셋에서 5000장 모델이 비슷하거나 더 높다면 → 더 넓게 배우고도 쉬운 문제를 잃지 않았다는 뜻.
- 공식 과정의 예시 mAP 78%는 **다른 모델(DetectNet_v2)과 다른 검증셋**의 숫자라서 직접 비교하지 않는다.

## 9단계. 실제 사진(LOCO)으로 시험 — 오탐이 줄었나?

🅰️ PC A · 호스트 터미널:
```bash
~/nvidia_dli/venv_yolo/bin/yolo detect predict model=runs/official5000/weights/best.pt source=~/nvidia_dli/day07/sdg_workflow/images/loco_palletjacks conf=0.4 save_txt=True save_conf=True project=$PWD/runs name=loco_5000
```
- `save_txt=True`: 찾은 상자를 그림마다 txt로도 저장 → **숫자로 셀 수 있다.**
- `save_conf=True`: 각 상자의 확신도도 함께 저장

🅰️ PC A · 호스트 터미널 — 무언가를 찾은 사진 수 (수업 600장 모델: 42장):
```bash
ls runs/loco_5000/labels | wc -l
```

🅰️ PC A · 호스트 터미널 — 찾은 상자 수 (수업 600장 모델: 111개):
```bash
cat runs/loco_5000/labels/*.txt | wc -l
```

🅰️ PC A · 호스트 터미널 — 결과 그림 보기:
```bash
xdg-open runs/loco_5000
```
- **눈으로 볼 것** (가장 중요):
  1. 7일차에 오탐이 났던 **랩 씌운 짐 더미·선반**을 이번에도 팔레트잭으로 잡았나?
  2. 진짜 팔레트잭의 **확신도**가 올라갔나 (예: 0.60 → 0.8 이상)?
  3. 상자 위치가 팔레트잭에 더 딱 맞나?
- ⚠️ 상자 수가 **줄어드는 것이 오히려 좋은 신호**일 수 있다. 오탐이 빠졌기 때문일 수 있으니, 숫자만 보지 말고 그림을 같이 본다 (7일차 교훈: "많이 찾음 ≠ 좋음").

## 10단계. 한 가지씩 바꿔 보기 (원인 찾기, 선택)
5000장 모델이 좋아졌다면 **무엇 덕분인지** 나눠 본다. 한 번에 한 가지만 바꾼다.

| 실험 | 만드는 데이터 | 알 수 있는 것 |
|---|---|---|
| A. 양만 늘리기 | 수업 스크립트로 `warehouse` 5000장 | 양의 효과 |
| B. 재질 랜덤화만 추가 | 공식 포팅 `warehouse` 600장 | 바닥·벽 재질 랜덤화의 효과 |
| C. 다른 곳 방해물 빼기 | 공식 포팅으로 `warehouse` 2000장 + `None` 1000장 | 병원·사무실 소품(`additional`)의 효과 |

## 자주 만나는 문제
| 증상 | 원인 → 해결 |
|---|---|
| `ModuleNotFoundError: omni.isaac.kit` | 원본 스크립트를 돌렸음 → `sdg_palletjack_official51.py`로 |
| `ModuleNotFoundError: omni.replicator` 또는 `isaacsim` | 일반 `python3`로 실행함 → `~/nvidia_dli/isaacsim/python.sh`로 |
| `ModuleNotFoundError: ultralytics` | `venv_yolo`를 안 켬 → `source ~/nvidia_dli/venv_yolo/bin/activate` |
| 첫 실행이 아주 오래 걸림, "Force Quit / Wait" | 에셋을 받는 중 → **Wait**. 두 번째부터는 캐시로 빨라짐 |
| `에셋 서버를 찾지 못했습니다` | 인터넷 연결 확인 (에셋을 온라인에서 받음) |
| 어떤 에셋만 안 보이고 경고(`Could not open asset`) | 그 소품만 빠지고 나머지는 생성됨. 너무 많으면 인터넷·방화벽 확인 |
| 그림이 대부분 새까맣거나 새하얌 | `--lights course`로 다시 생성 |
| `No space left on device` | 1단계 용량 확인. `sdg/test20`처럼 안 쓰는 폴더 지우기: `rm -r ~/nvidia_dli/work/day07/sdg/test20` |
| `CUDA out of memory` (학습) | `batch=8` |
| 결과가 `runs/detect/runs/...`에 생김 | `project=`에 `$PWD/runs`처럼 절대 경로를 줌 |

## (참고) 공식처럼 TAO DetectNet_v2로 학습하려면
공식 `local/local_train.ipynb`는 NVIDIA **TAO Toolkit** 컨테이너에서 다음 순서로 학습한다.
1. KITTI를 **TFRecords**로 변환한다.
2. `resnet18_distractors.txt` 설정으로 DetectNet_v2를 학습한다.
   - 이 설정은 세 묶음(warehouse, additional, no_distractors)을 모두 쓴다.
   - 960 × 544, 좌우 뒤집기와 색 증강을 한다.
3. 평가하고, LOCO 사진으로 추론한다.

이 수업이 TAO를 쓰지 않은 이유(7-5)는 두 가지다.
- 컨테이너가 매우 크다.
- **RTX 50 시리즈 지원이 확인되지 않았다.** DetectNet_v2는 TensorFlow 1 기반이다.

해 보려면 NGC 계정·API 키, TAO 런처 설치, 그 GPU를 지원하는 TAO 버전 확인이 필요하다. 먼저 이 노트의 YOLO 방법으로 5000장 효과를 확인하는 것을 권한다.

## 참고 자료
- 공식 저장소: https://github.com/NVIDIA-AI-IOT/synthetic_data_generation_training_workflow
- NVIDIA DLI — Synthetic Data Generation for Perception Model Training in Isaac Sim: https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-sim/latest/synthetic-data-generation-for-perception-model-training-in-isaac-sim/index.html
