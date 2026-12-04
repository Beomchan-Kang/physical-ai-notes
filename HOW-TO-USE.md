# 이 저장소 사용법 (HOW-TO-USE)

## 1. 기본 원칙 4가지
1. **한 노트 = 한 개념.** `PD-control.md`, `Domain-Randomization.md`처럼 작게 쪼갠다.
2. **처음 보는 용어는 일단 `[[링크]]`부터.** 아직 없는 노트로 가는 링크 = 다음 공부 목록. (꼬리 물기)
3. **Glossary에는 한 문장 정의만.** 자세한 설명은 개념 노트로.
4. **급하면 Inbox에 던지고, 주 1회 정리.**

## 2. 새 키워드가 생겼을 때 (가장 자주 하는 일)

```
공부 중 모르는 단어 발견
   │
   ▼
① 00_Inbox/Keyword-Backlog.md 에 한 줄 추가   ← 날짜 | 키워드 | 출처 | 메모
   │      (정의 몰라도 OK, 흐름 끊지 않기)
   ▼  (주 1회)
② 99_Meta/Glossary.md 해당 카테고리에 한 줄 정의 추가 (상태 🌱)
   │
   ▼  (중요하면)
③ 99_Meta/Templates/Concept-Note.md 를 복사해서 알맞은 폴더에 개념 노트 생성 (상태 🌿)
   │
   ▼
④ Backlog에서 해당 줄 삭제 → commit & push
```

### Glossary 한 줄 형식
```markdown
| English Term (약어) | 한글 | 한 문장 정의. | [[Note-Name]] | 🌱 |
```
- 상태: 🌱 정의만 · 🌿 노트 작성 중 · 🌳 노트 완성
- 카테고리 안에서는 영문 알파벳 순

## 3. 노트 종류별 위치

| 이런 내용이면 | 여기에 |
|---|---|
| 이론·개념 | `01`~`04` 해당 폴더 |
| 툴 사용법 (버전 따라 바뀌는 것) | `05_Tools-and-Platforms/` |
| 응용 분야 사례 | `06_Applications/` |
| 논문 요약 | `07_Trends-and-Industry/Paper-Log/YYYY-MM_제목.md` |
| 뉴스·기업 동향 | `07_Trends-and-Industry/` |
| 내가 해 본 실습 | `08_Projects-and-Labs/YYYY-MM-DD_제목.md` |
| 아직 모르겠음 | `00_Inbox/` |

## 4. 파일 이름 규칙
- 영어, 단어 사이 하이픈: `Inverse-Kinematics.md`
- 순서가 중요한 시리즈는 번호: `01_Git-Basics.md`
- 날짜가 중요한 노트는 앞에 날짜: `2026-11_GR00T-N2.md`

## 5. 매일 / 매주 Git 작업
```bash
git pull                              # 시작 전: 최신 받기
# ... 노트 작성 ...
git add .
git commit -m "Add: Domain-Randomization 노트"
git push                              # 끝나고: 올리기
```
commit 메시지 머리말 예: `Add:` 새 노트 · `Update:` 내용 보강 · `Fix:` 오류 수정 · `Move:` 위치 변경
→ 자세한 내용: [05_Tools-and-Platforms/Git-GitHub/01_Git-Basics.md](05_Tools-and-Platforms/Git-GitHub/01_Git-Basics.md)

## 5-1. 리눅스(Ubuntu 24.04) 터미널에서 쓰기 ⭐ 기본 작업 환경

### 처음 한 번
```bash
sudo apt update && sudo apt install -y git python3-venv
cd ~
git clone https://github.com/Beomchan-Kang/physical-ai-notes.git
cd physical-ai-notes
./tools/setup_linux.sh          # .venv 가상환경 생성 + requirements.txt 설치
```
> Ubuntu 24.04에서는 시스템 Python에 `pip install`을 하면 `externally-managed-environment` 에러가 난다(PEP 668). 그래서 이 저장소는 항상 `.venv` 가상환경을 쓴다.

### 매일
```bash
cd ~/physical-ai-notes
git pull                                   # 최신 받기
source .venv/bin/activate                  # 가상환경 켜기 (프롬프트 앞에 (.venv) 표시)
python 02_Robotics-Core/Perception/scripts/render_vision_sensors.py   # 예: 센서 예시 이미지 다시 그리기
deactivate                                 # 가상환경 끄기
```
- 가상환경을 켜지 않고 바로 실행: `.venv/bin/python <스크립트>`
- `.sh` 파일이 실행되지 않으면 실행 권한을 준다: `chmod +x <파일>.sh`

### 저장소 안의 실행 파일 정리
| 파일 | 하는 일 | 실행 |
|---|---|---|
| `tools/setup_linux.sh` | 파이썬 가상환경 준비 | `./tools/setup_linux.sh` |
| `02_Robotics-Core/Perception/scripts/render_vision_sensors.py` | 센서별 예시 이미지 생성 | `.venv/bin/python <경로>` |
| `02_Robotics-Core/Perception/scripts/render_amr_sensors.py` | AMR 센서·안전 필드·지도 그림 생성 | `.venv/bin/python <경로>` |
| `01_Foundations/Control-Theory/scripts/control_demos.py` | PID·안정성·LQR·MPC 그림 생성 | `.venv/bin/python <경로>` |
| `05_Tools-and-Platforms/NVIDIA-Stack/examples/run_isaaclab.sh` | Isaac Lab 3.0 예제 실행기 (아래 7개) | `./run_isaaclab.sh <예제>.py [--headless]` |
| ↳ `humanoid_sensors.py` · `amr_sensors.py` · `pd_gain_sweep.py` · `cartpole_lqr.py` · `fk_check.py` · `ik_circle.py` · `robot_anatomy_inspect.py` | G1 센서 · AMR 센서+안전 필드 · PD 게인 비교 · 카트-폴 LQR · FK 검증 · IK 원 그리기 · 로봇 3종 해부(관절·액추에이터·부하) | 결과는 `examples/outputs/` |
| `04_Simulation-and-Data/SIL-HIL/code/sil_offline_demo.py` | SIL 체험(ROS 없이) + 그림 | `.venv/bin/python <경로>` |
| `04_Simulation-and-Data/SIL-HIL/code/*.py` (ROS 2 노드) | 가짜 로봇·정사각형 주행·지연 측정 | `source /opt/ros/jazzy/setup.bash` 후 `python3 <파일>` |
| `05_Tools-and-Platforms/Docker/examples/ros-sil/compose.yaml` | SIL 노드 2개를 Docker 컨테이너로 | `docker compose up --abort-on-container-exit` |
| `05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/code/*.py` | 분할 마스크 세기(SLOW/GO), GPU 없이 연습용 가짜 마스크 | `python3 <파일>` (ROS 2 Jazzy / Isaac ROS 컨테이너) |
| `08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/code/*.py` | 사람 비율 → GO/SLOW/STOP → `/cmd_vel` 자동 감속·정지, GPU 없이 연습용 가짜 세계 | `python3 <파일>` (Isaac ROS 컨테이너 / ROS 2 Jazzy). 그림: `.venv/bin/python .../make_figures.py` |
| `02_Robotics-Core/Kinematics/scripts/kinematics_demos.py` | 좌표계·FK·IK·자코비안·차동 구동 그림 생성 | `.venv/bin/python <경로>` |
| `02_Robotics-Core/Robot-Anatomy/scripts/robot_anatomy_figures.py` | 로봇 구성 그림 12장 (트리, 모터·감속기, 관절 토크, 전력 예산, BOM) | `.venv/bin/python <경로>` |
| `02_Robotics-Core/Robot-Anatomy/scripts/usd_anatomy_tree.py` | 로봇 USD의 링크·관절·질량·드라이브 출력 (GPU 불필요) | `.venv/bin/python <경로> --demo` 또는 `<robot.usd>` |

> 앞으로 추가하는 코드에는 **Ubuntu 24.04 터미널 실행 방법을 기본으로** 같이 적는다. Windows 방법은 필요할 때만 보충한다.

## 5-2. 노트 작성 원칙: 이론 + Isaac 적용 + 예제
- 이론 노트마다 맨 아래에 **"Isaac Sim/Lab에서 해 보기"** 절을 둔다. 내용이 길면 `90_Isaac-*.md` 별도 페이지로 뺀다 (예: [Control-Theory/90_Isaac-Control.md](01_Foundations/Control-Theory/90_Isaac-Control.md)).
- 본문에도 **손으로 계산하는 숫자 예제, 코드 예제, 시뮬레이션 그림**을 넣는다.
- 실행 코드는 `05_Tools-and-Platforms/NVIDIA-Stack/examples/`에 두고 `run_isaaclab.sh`로 실행한다.

## 6. Claude에게 맡기기
새 세션에서 이 저장소를 열고 이렇게 요청하면 된다:
- "Backlog 정리해줘" → 정의 작성, Glossary 반영, Backlog 정리, commit
- "Glossary에 `Residual RL`, `Contact-rich manipulation` 추가해줘"
- "`Domain-Randomization` 개념 노트 템플릿대로 써줘"
- "이 논문 요약해서 Paper-Log에 넣어줘: <링크>"
- "Book-Outline 초안 만들어줘 (입문 강의 8주 분량)"

## 7. 나중에 교육·책으로 엮을 때
- `99_Meta/Book-Outline.md`에 **노트 링크로 목차만** 만든다 (노트는 옮기지 않음).
- 같은 노트로 "입문 강의용", "책용" 목차를 따로 만들 수 있다.
- 노트 frontmatter의 `level`(입문/중급/고급)로 난이도별 선별.
- MkDocs나 Quarto로 웹사이트·PDF 생성.
