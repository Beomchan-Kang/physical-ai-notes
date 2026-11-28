---
title: GitHub의 오픈소스 로봇 저장소 활용하기 (URDF/MJCF/USD → Isaac Sim/Lab)
aliases: [로봇 모델 가져오기, Robot asset import]
category: 05_Tools-and-Platforms
level: 입문~중급
status: growing
source:
  - Isaac Lab Docs "Importing a New Asset"
  - Isaac Sim Docs "URDF Importer Extension"
  - pollen-robotics/microduck_rl README
  - Isaac Lab Docs "Training MicroDuck"
updated: 2026-11-28
---

# GitHub의 오픈소스 로봇 저장소 활용하기

## 한 줄 요약
**clone → 저장소 구조 파악 → 로봇 모델 형식 확인(URDF/MJCF/USD) → Isaac Sim/Lab용 USD로 변환 → 설정(Config)에 연결 → 실행.**

---

## 1단계: 로봇 모델 파일 형식부터 구분하기

| 형식 | 확장자 | 주로 쓰는 곳 | Isaac에서 |
|---|---|---|---|
| **URDF** | `.urdf` | ROS, 대부분의 로봇 회사 공개 모델 | URDF Importer로 USD 변환 |
| **xacro** | `.urdf.xacro`, `.xacro` | ROS (URDF를 만드는 매크로) | 먼저 URDF로 풀어야 함 ↓ |
| **MJCF** | `.xml` | MuJoCo, mjlab, MuJoCo Playground | MJCF Importer로 USD 변환 |
| **USD** | `.usd`, `.usda`, `.usdc` | Omniverse, Isaac Sim/Lab 기본 | 바로 사용 |
| 메시 | `.stl`, `.obj`, `.dae` | 위 파일들이 참조하는 3D 형상 | 모델 파일과 함께 있어야 함 |

> xacro → URDF 변환 (ROS 2 환경):
> ```bash
> ros2 run xacro xacro robot.urdf.xacro -o robot.urdf
> ```

## 2단계: 저장소에서 모델 파일 찾기

clone 후 보통 이런 폴더에 있다:
```
<repo>/
├── urdf/  또는 description/  또는 robots/  또는 assets/
│   ├── robot.urdf
│   └── meshes/          ← STL/OBJ/DAE
├── mjcf/ 또는 xml/      ← MuJoCo 모델
└── usd/                 ← 이미 변환된 USD가 있으면 그대로 쓰기
```
찾기 팁: GitHub 웹에서 `t` 키 → 파일 검색에 `.urdf` / `.xml` / `.usd` 입력.

**체크리스트**
- [ ] 메시 파일이 진짜 있나? (몇 줄짜리 텍스트면 → `git lfs pull`, [[02_GitHub-Basics]] 참고)
- [ ] URDF 안의 메시 경로가 `package://패키지명/...` 형식인가? → ROS 패키지 경로라 Isaac이 못 찾을 수 있음. 상대 경로로 바꾸거나 importer 설정에서 경로 지정.
- [ ] LICENSE 확인 (교육·책에 쓸 경우 필수).

## 3단계-A: Isaac Sim GUI로 가져오기 (눈으로 확인할 때)
1. Isaac Sim 실행 → **File → Import** → `.urdf`(또는 `.xml`) 선택
   - 구버전 메뉴: Isaac Utils → Workflows → URDF Importer
2. 주요 옵션 (버전에 따라 이름이 다를 수 있음):
   - **Fix Base Link**: 로봇 팔처럼 바닥에 고정 → 켜기 / 보행 로봇 → 끄기
   - **Joint Drive Type / Stiffness / Damping**: 위치 제어용 PD 게인 → [[PID-Control]]
   - **Merge Fixed Joints**: 고정 조인트 링크를 합쳐 가볍게
   - **Self Collision**: 자기 충돌 검사
3. 결과를 `.usd`로 저장 → 이후 Isaac Lab에서 재사용.

## 3단계-B: Isaac Lab 변환 스크립트로 가져오기 (권장)
Isaac Lab 저장소에 `scripts/tools/convert_urdf.py`, `scripts/tools/convert_mjcf.py`가 있다.

- **Isaac Lab 3.x** (공식 문서 예시 형태):
  ```bash
  uv run --extra importers isaaclab -p scripts/tools/convert_urdf.py <input.urdf> <output_dir> --merge_joints
  ```
- **Isaac Lab 2.x**:
  ```bash
  ./isaaclab.sh -p scripts/tools/convert_urdf.py <input.urdf> <output.usd> --merge-joints --fix-base
  # Windows: isaaclab.bat -p ...
  ```
> ⚠️ 버전마다 옵션 이름이 다르다(예: `--merge_joints` vs `--merge-joints`, 3.x에서 `--make-instanceable` 삭제). **`--help`로 확인**하거나 내 버전의 "Importing a New Asset" 문서를 본다.

## 4단계: Isaac Lab에서 로봇 설정(Config) 연결
변환한 USD를 `ArticulationCfg`로 등록하는 것이 일반적인 패턴이다:
```python
import isaaclab.sim as sim_utils
from isaaclab.assets import ArticulationCfg
from isaaclab.actuators import ImplicitActuatorCfg

MY_ROBOT_CFG = ArticulationCfg(
    spawn=sim_utils.UsdFileCfg(usd_path="/path/to/my_robot.usd"),
    init_state=ArticulationCfg.InitialStateCfg(pos=(0.0, 0.0, 0.3)),
    actuators={
        "legs": ImplicitActuatorCfg(
            joint_names_expr=[".*"],   # 정규식으로 조인트 선택
            stiffness=20.0,
            damping=0.5,
        ),
    },
)
```
그 다음 이 Config를 기존 예제 환경(예: 보행 velocity task)의 robot 자리에 바꿔 끼우는 것이 가장 쉬운 시작이다.
→ 관련: [[Isaac-Lab]], [[Articulation]], [[Actuator]]

## 자주 나는 문제

| 증상 | 원인 | 해결 |
|---|---|---|
| 로봇이 안 보이거나 메시가 없음 | LFS 미다운로드, `package://` 경로 | `git lfs pull`, 경로 수정 |
| 로봇이 폭발하듯 튐 | 관성(inertia)·질량 값 이상, 충돌체 겹침 | URDF의 `<inertial>` 확인, self-collision 끄고 테스트 |
| 로봇이 엄청 크거나 작음 | 단위(mm vs m) | 메시 scale 확인 |
| 로봇이 누워 있음 | Y-up vs Z-up 좌표 차이 | import 옵션 / 초기 회전 조정 |
| 관절이 힘없이 축 늘어짐 | stiffness/damping = 0 | 액추에이터 게인 설정 |
| 바닥 밑으로 떨어짐 | 초기 높이(`pos`) 너무 낮음 | `init_state.pos`의 z 올리기 |

---

## 예제: MicroDuck (Pollen Robotics)

**MicroDuck**은 Pollen Robotics의 약 800 g, 키 약 25 cm의 오리 모양 이족보행 로봇이다. 접근 경로가 두 가지 있다.

### 경로 1: 원 저장소 `pollen-robotics/microduck_rl` (MuJoCo 계열)
- 모델 형식: **MJCF(XML)** — URDF가 아님. Onshape CAD에서 `onshape-to-robot`으로 내보냄.
- 모델 위치: `src/mjlab_microduck/robot/microduck/`
  - `robot_walk.xml` (보행 task용), `robot_allcollisions.xml`, `scene*.xml` 등
- 학습 프레임워크: **mjlab (MuJoCo Warp) + PPO**, 정책은 ONNX로 내보내 실제 로봇에 배포.
- README의 Quickstart (CUDA GPU와 `uv` 필요):
  ```bash
  git clone https://github.com/pollen-robotics/microduck_rl
  cd microduck_rl
  uv run train Mjlab-Velocity-Flat-MicroDuck --env.scene.num-envs 4096
  uv run play Mjlab-Velocity-Flat-MicroDuck --wandb-run-path <entity/project/run_id>
  uv run scripts/export.py Mjlab-Velocity-Flat-MicroDuck --wandb-run-path <...>
  ```
  - 사용 가능한 task 목록: `uv run list-envs`
- 이 MJCF를 Isaac Sim으로 보고 싶다면 → 3단계의 **MJCF Importer / `convert_mjcf.py`** 사용.

### 경로 2: Isaac Lab 공식 가이드 "Training MicroDuck"
- Isaac Lab 문서에 MicroDuck 학습 가이드가 있다 (Newton MJWarp 백엔드 사용).
- Task 이름: `IsaacContrib-Velocity-Flat-MicroDuck`, `IsaacContrib-Velocity-Rough-MicroDuck`
- 문서: https://isaac-sim.github.io/IsaacLab/main/source/how-to/train_microduck.html
- 정확한 설치·실행 명령은 위 문서를 따른다. (TODO: 실습 후 [[08_Projects-and-Labs]]에 기록하고 여기 요약 추가)

> 💡 같은 로봇이 **MuJoCo(mjlab)** 와 **Isaac Lab(Newton)** 양쪽에 있다는 것 자체가 좋은 공부 거리다 → [[Physics-Engines]] 비교, [[Sim-to-Real]]

---

## 다른 저장소에도 똑같이 적용하는 순서 (요약)
1. README · LICENSE 읽기
2. `git clone` (+ `git lfs pull`, submodule 있으면 init)
3. 모델 형식 확인: USD면 바로, URDF/xacro/MJCF면 변환
4. Isaac Sim GUI로 한 번 띄워서 모양·관절 확인
5. Isaac Lab `ArticulationCfg`로 등록 → 기존 예제 환경에 끼워 넣기
6. 결과를 [[08_Projects-and-Labs]]에 기록

## 연결된 개념
- 선수 지식: [[01_Git-Basics]], [[02_GitHub-Basics]], [[Robot-Description-Formats]], [[USD]]
- 다음에 볼 것: [[Isaac-Lab]], [[Reinforcement-Learning]], [[Domain-Randomization]]

## 참고 자료
- Isaac Lab — Importing a New Asset: https://isaac-sim.github.io/IsaacLab/main/source/how-to/import_new_asset.html
- Isaac Sim — URDF Importer: https://docs.isaacsim.omniverse.nvidia.com/
- MicroDuck RL: https://github.com/pollen-robotics/microduck_rl
- Isaac Lab — Training MicroDuck: https://isaac-sim.github.io/IsaacLab/main/source/how-to/train_microduck.html
