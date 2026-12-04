---
title: Isaac Sim/Lab에서 로봇 해부하기 (적용법과 예제)
aliases: [Isaac Robot Anatomy, ArticulationCfg, 액추에이터 모델, USD 로봇 구조, ArticulationRootAPI, RigidBodyAPI]
category: 02_Robotics-Core/Robot-Anatomy
level: 입문~중급
status: growing
source: [Isaac Lab release/3.0.0 (isaaclab.assets.Articulation, isaaclab.actuators, isaaclab_assets.robots), OpenUSD UsdPhysics 스키마]
updated: 2026-12-04
---

# Isaac Sim/Lab에서 로봇 해부하기

> 기준: **Isaac Lab 3.0** (`release/3.0.0`) · Ubuntu 24.04 · 설치: [[Isaac-Sensor-Setup]] 0절
> 예제 위치: [`05_Tools-and-Platforms/NVIDIA-Stack/examples/robot_anatomy_inspect.py`](../../05_Tools-and-Platforms/NVIDIA-Stack/examples/robot_anatomy_inspect.py), [`scripts/usd_anatomy_tree.py`](scripts/usd_anatomy_tree.py)

## 1. 6개 서브시스템 ↔ Isaac 대응표

| 서브시스템 | 실제 로봇 | USD (Isaac Sim) | Isaac Lab 코드 |
|---|---|---|---|
| ① 기구: 링크 | 알루미늄 링크 | `Xform` + `PhysicsRigidBodyAPI` + `PhysicsMassAPI` + 충돌 모양 | `robot.body_names`, `robot.num_bodies`, `data.body_pose_w` |
| ① 기구: 관절 | 베어링·관절 | `PhysicsRevoluteJoint` / `PhysicsPrismaticJoint` / `PhysicsFixedJoint` (axis, lower/upperLimit) | `robot.joint_names`, `data.joint_pos_limits` |
| ① 기구: 로봇 전체 | 로봇 한 대 | 맨 위 prim의 `PhysicsArticulationRootAPI` | `ArticulationCfg`, `robot.is_fixed_base` |
| ② 구동 | 모터+감속기+드라이버 | `PhysicsDriveAPI` (stiffness, damping, maxForce) | `ArticulationCfg.actuators` (`ImplicitActuatorCfg`, `DCMotorCfg`, `ActuatorNet…`) |
| ③ 센서 | 카메라, IMU, LiDAR, F/T | `Camera` prim, 센서 확장 | `CameraCfg`, `ImuCfg`, `RayCasterCfg`, `ContactSensorCfg` |
| ④ 컴퓨팅·통신 | Jetson, ROS 2 | OmniGraph ROS 2 노드 | (Isaac Lab 밖: Isaac ROS, SIL/HIL) |
| ⑤ 전원·안전 | 배터리, E-stop | (직접 모델 없음) | 토크·속도로 전력 추정, 한계값(`effort_limit`) |
| ⑥ 소프트웨어·AI | 제어기, 정책 | — | RL 환경(`decimation`), 제어기(`DifferentialIKController`), 정책 |

> 한 문장 정리: **USD 파일 = ①기구(+②구동 기본값)**, **Isaac Lab 설정 = ②구동 모델 + ③센서 + ⑥소프트웨어 주기**.

```mermaid
flowchart LR
    URDF[URDF / MJCF<br/>로봇 회사·오픈소스] -->|URDF Importer| USD[로봇 USD<br/>링크·관절·질량·드라이브]
    USD --> CFG[ArticulationCfg<br/>spawn=USD 경로<br/>actuators=모터 모델<br/>init_state=초기 자세]
    CFG --> SCENE[InteractiveScene<br/>+ CameraCfg, ImuCfg ...]
    SCENE --> ENV[RL / 제어 코드]
```

## 2. 예제 ① GUI로 해부하기 (Isaac Sim, 코드 없음)
**어디서**: Isaac Sim GUI (호스트에서 Isaac Sim 실행)

1. Content 브라우저 → **Isaac Assets → Robots → Franka** 를 Viewport로 끌어다 놓는다. (메뉴 이름은 버전마다 조금 다르다.)
2. 오른쪽 **Stage** 창에서 로봇 prim을 펼친다:
   - `panda_link0 … panda_link7`, `panda_hand`, 손가락 → **링크**(①). 클릭하면 Property에 `Rigid Body`, `Mass` 섹션이 있다.
   - `joints` 아래 `panda_joint1 … 7` → **관절**(①). Property에서 `Revolute Joint`, `Axis`, `Lower/Upper Limit` 확인.
   - 같은 관절의 `Drive` 섹션 → **구동**(②): `Stiffness`, `Damping`, `Max Force`.
3. 맨 위 로봇 prim을 클릭 → `Articulation Root` 가 있으면 "이 아래가 한 대의 로봇"이라는 뜻.
4. 해 볼 것:
   - `panda_joint4`의 Upper Limit를 바꾸고 Play → 팔을 끌어(Shift + 드래그) 한계가 바뀐 것을 확인.
   - `panda_hand` 질량을 3 kg 늘리고 Play → 팔이 처지는지, Drive Max Force가 충분한지 본다 (= [[03_Actuation]] 4절 토크 계산을 눈으로 확인).
   - 같은 방법으로 **Isaac Assets → Robots → Unitree → G1**, **ANYbotics → ANYmal** 을 열고 관절 수를 세어 [[01_Robot-Types]] 표와 비교.

## 3. 예제 ② 3종 로봇을 한 번에 해부하기 — `robot_anatomy_inspect.py`
**어디서**: 호스트 터미널 `leo@LEO-PC:~$` (Isaac Lab 3.0 설치되어 있어야 함)

예제 폴더로 이동:
```bash
cd ~/physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/examples
```
GUI 없이 실행 (가장 빠름):
```bash
./run_isaaclab.sh robot_anatomy_inspect.py --headless
```
GUI로 보면서, 끝나도 창 유지 (Ctrl+C로 종료):
```bash
./run_isaaclab.sh robot_anatomy_inspect.py --keep_open
```
사족보행을 Go2로 바꾸고, Franka 손에 3 kg 짐을 단 것처럼:
```bash
./run_isaaclab.sh robot_anatomy_inspect.py --headless --quadruped go2 --hand_mass_kg 3.0
```

### 스크립트가 하는 일
```
1) Franka(고정 베이스 팔), ANYmal-D 또는 Go2(사족보행), G1(휴머노이드)을 나란히 생성
2) [1] MECHANISM  : 고정/떠 있는 베이스, 링크 수, 관절 수, 관절 한계(도), 총 질량
3) [2] ACTUATION  : 액추에이터 그룹별 모델 이름(ImplicitActuator, DCMotor, ActuatorNetLSTM...), Kp, Kd, 토크·속도 한계
4) Franka 팔을 앞으로 뻗은 자세(어깨 최악 조건)로, 나머지는 기본 서 있는 자세로 --hold_time 초 동안 중력 하에 유지
5) [3] LOAD TEST  : |관절 토크| / 토크 한계 = 사용률(%) 상위 6개 관절, 기계 파워 Σ|τ·q̇| [W]
6) outputs/robot_anatomy_<로봇>.csv 저장
```

### 출력 읽는 법 (형식)
```
==================== Franka ====================
[1] MECHANISM
  base        : FIXED (bolted to the world)
  bodies/links: ...   joints (actuated DoF): 9
  total mass  : ... kg
  joint                         lower[deg]  upper[deg]
  panda_joint1                     ...         ...
[2] ACTUATION  (Isaac Lab actuator model per joint group)
  group            model                    #joints   Kp[Nm/rad]  Kd[Nm s/rad]  effort[Nm]  vel[rad/s]
  panda_shoulder   ImplicitActuator              4        ...
  ...
[3] LOAD TEST after 1.0 s under gravity   base height = ... m
  hardest-working joints      |tau|[Nm]  limit[Nm]  usage
  panda_joint2                   ...        ...      ..% ########
```
> 숫자는 Isaac Lab 버전·에셋 버전에 따라 달라지므로 **직접 실행해서 채워 보자.** 아래 "예상해 보기"를 먼저 적고 결과와 비교하면 훨씬 잘 남는다.

### 실행 전에 예상해 보기 (이론으로 맞히기)
| 질문 | 예상 | 근거 |
|---|---|---|
| Franka 관절 수 | 9 (팔 7 + 손가락 2) | [[02_Mechanism]] 2절 |
| 사족보행 관절 수 | 12 | 다리 4 × 3 |
| 어느 로봇이 FLOATING? | 사족보행, 휴머노이드 | 떠 있는 베이스 |
| Franka에서 가장 힘든 관절 | `panda_joint2` 또는 `panda_joint4` (어깨·팔꿈치) | 팔을 뻗으면 중력 모멘트 팔이 가장 긴 관절 ([[03_Actuation]] 4절) |
| `--hand_mass_kg 3.0` 하면 | 어깨 토크 사용률 증가 | 3 kg × 9.81 × (어깨~손 수평 거리) 만큼 토크 증가 |
| 사족보행에서 가장 힘든 관절 | 무릎(KFE) | 서 있을 때 몸무게를 무릎이 가장 많이 받친다 |
| 휴머노이드 `base height` | 시간이 길면 넘어질 수 있음 | 단순 PD로는 균형 제어가 없다 → 보행 정책(RL)이 필요한 이유 ([[06_Software-AI-Stack]]) |
| ANYmal 액추에이터 모델 이름 | `ActuatorNetLSTM` | 실제 액추에이터 데이터를 학습한 모델 ([[03_Actuation]] Isaac 절) |

### 코드에서 볼 부분
| 코드 | 의미 |
|---|---|
| `robot.is_fixed_base` | 고정 베이스(팔) vs 떠 있는 베이스(다리 로봇) |
| `robot.num_bodies`, `robot.num_joints`, `robot.joint_names` | 기구 트리 크기 = 링크·관절 수 |
| `robot.data.joint_pos_limits` | 관절 한계 (rad) |
| `robot.actuators` | `{그룹 이름: 액추에이터 객체}`. 객체의 클래스 이름 = 모터 모델 종류 |
| `act.stiffness`, `act.damping`, `act.effort_limit`, `act.velocity_limit` | 관절 PD 게인과 모터 한계 (= 사양서 숫자) |
| `robot.data.applied_torque` | 액추에이터 모델이 실제로 낸 토크 (한계로 잘린 값) |
| `tau * joint_vel` | 기계 파워 [W] → 배터리 계산의 출발점 ([[05_Compute-Power-Comms]] 4절) |
| `root_physx_view.set_masses` | 링크 질량 바꾸기 (짐 흉내, PhysX 백엔드) |

### 더 해 보기
1. **사용률 100%를 넘기기**: `--hand_mass_kg 10` → 어깨 사용률이 100% 근처에서 잘리고 팔이 처지는지 본다. 실제라면 "모터 사양 부족" 판정이다.
2. **액추에이터 바꿔 보기**: `main()` 안의 `scene_cfg = AnatomySceneCfg(...)` 바로 다음 줄에 아래를 넣어 Franka 어깨(관절 1~4)를 [[03_Actuation]]에서 고른 DC 모터 모델로 바꾸고, LOAD TEST 결과를 비교한다.
   ```python
   from isaaclab.actuators import DCMotorCfg
   scene_cfg.franka.actuators["panda_shoulder"] = DCMotorCfg(
       joint_names_expr=["panda_joint[1-4]"], saturation_effort=128.0, effort_limit=44.0,
       velocity_limit=4.2, stiffness=400.0, damping=20.0)
   ```
3. **휴머노이드 관절 그룹 보기**: G1 출력의 액추에이터 그룹(다리·발·팔 등)별 `effort[Nm]`을 비교 → 어디에 큰 모터가 들어가는지 = 원가가 어디에 드는지 ([[07_Design-Walkthrough-and-Business]] 3절).

## 4. 예제 ③ USD 파일만으로 해부하기 — `usd_anatomy_tree.py` (GPU 없이)
**어디서**: 호스트 터미널 `leo@LEO-PC:~$` · Isaac Sim 없이도 됨 (OpenUSD 파이썬 패키지만 필요)

저장소 폴더로 이동:
```bash
cd ~/physical-ai-notes
```
OpenUSD 설치 (처음 한 번, `./tools/setup_linux.sh`를 다시 실행해도 된다):
```bash
.venv/bin/pip install usd-core
```
내장 데모(2링크 팔)로 실행:
```bash
.venv/bin/python 02_Robotics-Core/Robot-Anatomy/scripts/usd_anatomy_tree.py --demo
```
실제 출력:
```
ROBOT: /World/arm   [ArticulationRoot]
LINKS (rigid bodies): 4
  base                     mass   3.00 kg
  link1                    mass   2.00 kg
  link2                    mass   2.00 kg
  camera_mount             mass   0.10 kg
JOINTS: 4
  world_to_base            Fixed               WORLD -> base
  shoulder                 Revolute             base -> link1          axis Z  limit [-150.0, 150.0] deg  drive Kp=400.0, Kd=40.0, maxForce=60.0
  elbow                    Revolute            link1 -> link2          axis Z  limit [-135.0, 135.0] deg  drive Kp=400.0, Kd=40.0, maxForce=60.0
  camera_fixed             Fixed               link2 -> camera_mount
SENSORS (cameras): 1
  /World/arm/camera_mount/wrist_cam
SUMMARY:
  actuated DoF = 2 (2 revolute + 0 prismatic), fixed joints = 2
  base = FIXED to the world
  total mass (links with MassAPI) = 7.10 kg
```
읽는 법:
- `world_to_base`(Fixed, WORLD → base) 가 있으므로 **고정 베이스**. 이게 없으면 떠 있는 베이스다.
- `camera_fixed`는 관절이지만 **모터가 없는 고정 연결** → 자유도에 안 들어간다.
- `drive ... maxForce=60.0` = 이 관절 모터의 토크 한계 60 Nm. [[03_Actuation]] 4절에서 계산한 39 Nm(정지 유지)보다 크다 → OK, 하지만 피크 59 Nm에는 여유가 거의 없다.

내 로봇 USD로 실행 (Isaac Sim에서 `File → Save As`로 저장한 파일, 또는 URDF Importer로 변환한 파일):
```bash
.venv/bin/python 02_Robotics-Core/Robot-Anatomy/scripts/usd_anatomy_tree.py ~/my_robot.usd
```
Isaac 에셋 서버를 참조하는 USD는 Isaac Sim 파이썬으로 연다:
```bash
~/nvidia_dli/isaacsim/python.sh ~/physical-ai-notes/02_Robotics-Core/Robot-Anatomy/scripts/usd_anatomy_tree.py ~/my_robot.usd
```

## 5. 예제 ④ URDF → USD로 "새 로봇" 넣기 (사업 아이디어 시제품)
1. 로봇의 URDF를 만든다 (CAD → URDF 내보내기, 또는 오픈소스 저장소에서 받기 → [[90_Using-Robot-Repos]]).
2. Isaac Sim `File → Import` 에서 URDF 선택 → 고정 베이스 여부, 드라이브 종류(위치/속도), 게인 설정 → USD 저장.
3. `usd_anatomy_tree.py`로 관절·질량이 의도대로 들어갔는지 확인 (**가장 흔한 실수: 질량·관성 누락, 관절 축 방향 반대, 한계 단위(도/라디안) 착오**).
4. Isaac Lab `ArticulationCfg(spawn=sim_utils.UsdFileCfg(usd_path=...), actuators={...})`로 불러와 `robot_anatomy_inspect.py`처럼 부하 시험 → 모터 사양이 충분한지 판단.
5. 실제 사례: MicroDuck 보행 로봇을 URDF → Isaac Lab으로 가져와 학습한 기록 → [[90_Using-Robot-Repos]]

## 6. 자주 하는 실수
| 증상 | 원인 | 해결 |
|---|---|---|
| 로봇이 바닥으로 녹아내림 | 드라이브 stiffness 0 또는 effort limit 너무 작음 | 액추에이터 설정 확인 (`effort_limit_sim`) |
| 팔이 폭발하듯 튐 | 질량·관성 너무 작은 링크, 과도한 게인 | 질량 확인(`usd_anatomy_tree.py`), Kd 늘리기 |
| 고정이어야 할 팔이 넘어짐 | 고정 관절(world → base) 없음 | URDF 임포트 시 Fix Base 체크, 또는 `fix_root_link=True` |
| 관절이 반대로 돎 | URDF axis 부호 | axis 확인 |
| 시뮬레이션은 되는데 실물이 못 듦 | 시뮬레이터 토크 한계가 실제 모터보다 큼 | `effort_limit`을 **실제 연속 토크**로, `DCMotorCfg`로 토크-속도 곡선 반영 |

## 연결된 개념
- [[00_Top-Down-Map]], [[03_Actuation]], [[07_Design-Walkthrough-and-Business]]
- Isaac 실습 모음: [[90_Isaac-Control]], [[90_Isaac-Kinematics]], [[Isaac-Sensor-Setup]]
