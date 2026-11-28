---
title: Isaac Sim/Lab에서의 제어 (적용법과 예제)
aliases: [Isaac 제어, Isaac Lab actuator, ImplicitActuator, OSC, Differential IK]
category: 01_Foundations/Control-Theory
level: 입문~중급
status: growing
source: [Isaac Lab release/3.0.0 소스 (actuators, controllers, tutorials/05_controllers, assets/cartpole, franka)]
updated: 2026-11-29
---

# Isaac Sim/Lab에서의 제어

> 기준: **Isaac Lab 3.0** (`release/3.0.0`) · 실행 환경: Ubuntu 24.04 터미널
> 예제 코드 위치: [`05_Tools-and-Platforms/NVIDIA-Stack/examples/`](../../05_Tools-and-Platforms/NVIDIA-Stack/examples/) · 설치: [[Isaac-Sensor-Setup]] 0절

## 1. 큰 그림: Isaac Lab에서 명령이 토크가 되기까지

```
 [상위 제어기]                     [Action]                [Actuator 모델]              [물리 엔진]
 RL 정책 (50 Hz)       ─┐
 Differential IK       ─┼─▶ 관절 목표 (위치/속도/토크) ─▶  PD 제어 + 토크 한계  ─▶  토크 τ  ─▶  PhysX / Newton
 OSC (작업공간 제어)    ─┤                                  (+ 지연, 모터 곡선)          (dt = 0.005 s, 200 Hz)
 LQR / MPC (직접 작성)  ─┘
```
- **decimation**: 상위 제어기가 몇 물리 스텝마다 한 번 명령을 내는지. 예: G1 보행 환경은 `sim.dt = 0.005`, `decimation = 4` → 정책 50 Hz, PD 200 Hz
- 제어 이론 노트와의 대응:
  - 액추에이터 = **[[02_PID]]**의 PD 제어기
  - dt·decimation = **[[03_Stability]]**의 제어 주기
  - 상위 제어기 = LQR·MPC·RL

## 2. 액추에이터 모델 = 관절 PD 제어기
| 클래스 | 무엇인가 | 언제 쓰나 |
|---|---|---|
| `ImplicitActuatorCfg` | PD를 **물리 엔진 안에서** 계산 (가장 안정적, 큰 게인도 OK) | 기본값. 로봇 팔, 대부분의 학습 |
| `IdealPDActuatorCfg` | PD를 **파이썬에서 명시적으로** 계산 → 토크 계산 과정이 보임, 토크 제한 적용 | 실제 모터 토크를 정확히 흉내 낼 때 |
| `DCMotorCfg` | IdealPD + **모터 토크-속도 곡선** (`saturation_effort`) | 빠르게 돌수록 토크가 줄어드는 실제 모터 |
| `DelayedPDActuatorCfg` | IdealPD + **명령 지연** (`min_delay`, `max_delay` 물리 스텝 수) | Sim-to-Real (통신 지연 랜덤화) → [[03_Stability]] 3절 |
| `RemotizedPDActuatorCfg` | 링크 기구로 구동되는 관절 (각도마다 토크 한계가 다름) | 링키지 무릎 등 |
| `ActuatorNetMLPCfg` / `ActuatorNetLSTMCfg` | 실제 모터 데이터로 **학습한 신경망** 액추에이터 | ANYmal 등 정밀 Sim-to-Real |

주요 파라미터 (Isaac Lab 3.0 이름):
```python
from isaaclab.actuators import ImplicitActuatorCfg, DelayedPDActuatorCfg

arm = ImplicitActuatorCfg(
    joint_names_expr=["panda_joint[1-7]"],          # 정규식으로 관절 선택
    stiffness=400.0,                                 # Kp [N·m/rad]
    damping=40.0,                                    # Kd [N·m·s/rad]
    joint_effort_limit={"panda_joint[1-4]": 87.0, "panda_joint[5-7]": 12.0},   # 토크 한계 [N·m]
    joint_velocity_limit=2.0,                        # 속도 한계 [rad/s]
)
legs = DelayedPDActuatorCfg(
    joint_names_expr=[".*_hip_.*", ".*_knee_.*"],
    stiffness=80.0, damping=2.0, joint_effort_limit=100.0,
    min_delay=0, max_delay=4,                        # 0~4 물리 스텝(0~20 ms) 무작위 지연
)
```
> ⚠️ `stiffness=None`이면 USD 파일에 저장된 값을 쓴다 (예: `FRANKA_PANDA_CFG`).

### 예제 A: PD 게인 비교 — `pd_gain_sweep.py` ([[02_PID]], [[03_Stability]])
Franka 팔 3대(Kp/Kd = 50/5, 400/40, 1500/10)에 같은 0.5 rad 계단 명령을 준다.
```bash
cd ~/physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/examples
./run_isaaclab.sh pd_gain_sweep.py                    # GUI
./run_isaaclab.sh pd_gain_sweep.py --headless         # 창 없이
# 결과: outputs/pd_gain_sweep.csv, outputs/pd_gain_sweep.png
```
예상 결과 (이론으로 미리 맞혀 보기):
| 로봇 | 예상 | 근거 |
|---|---|---|
| low (50/5) | 느리게 도달 | ω_n 작음 |
| medium (400/40) | 빠르고 깔끔 | 감쇠비가 적당함 |
| high_underdamped (1500/10) | 빠르지만 **출렁임** | Kp에 비해 Kd가 작아 ζ ≪ 1 |

해 볼 것:
1. `GAINS`의 Kd를 바꿔 출렁임을 없애 보기. 임계 감쇠 공식 $K_d = 2\sqrt{K_p J}$에서 J는 관절에 걸리는 등가 관성이다.
2. `disable_gravity = True`를 `False`로 바꾸면 low 게인 로봇이 **처지는 것**(정상상태 오차)을 볼 수 있다 → [[02_PID]] 2절

## 3. 상위 제어기 ① Differential IK (역기구학 기반)
손끝(엔드 이펙터) 목표 자세를 주면, 자코비안으로 관절 목표를 계산해 PD로 보낸다.
$$\Delta q = J^{\dagger}(x)\,\Delta x \quad(\text{의사역행렬 / 감쇠 최소제곱})$$
```bash
cd ~/IsaacLab
uv run python scripts/tutorials/05_controllers/run_diff_ik.py --viz kit     # 공식 튜토리얼
```
```python
from isaaclab.controllers import DifferentialIKController, DifferentialIKControllerCfg
ik_cfg = DifferentialIKControllerCfg(command_type="pose", use_relative_mode=False, ik_method="dls")
```
→ [[Inverse-Kinematics]], [[Jacobian]]

## 4. 상위 제어기 ② Operational Space Control (OSC, 작업공간 제어)
손끝에 **가상의 스프링-댐퍼(PD)**를 달아 토크를 직접 계산한다. 접촉이 많은 작업(문 열기, 닦기)에서 힘 조절이 쉽다.
$$\tau = J^T \Lambda \left(K_p (x_{des} - x) - K_d \dot{x}\right) + \text{(중력·코리올리 보상)}$$
```bash
cd ~/IsaacLab
uv run python scripts/tutorials/05_controllers/run_osc.py --viz kit
```
→ [[Operational-Space-Control]], [[Impedance-Admittance-Control]]
> PD를 **관절 공간**에서 하느냐(2절), **작업 공간**에서 하느냐(4절)의 차이다.

## 5. 상위 제어기 ③ LQR — `cartpole_lqr.py` ([[04_LQR]])
Isaac Lab의 카트-폴을 **학습 없이** LQR로 세운다.
```bash
./run_isaaclab.sh cartpole_lqr.py                         # LQR로 균형
./run_isaaclab.sh cartpole_lqr.py --controller none       # 제어 없음 → 쓰러짐
./run_isaaclab.sh cartpole_lqr.py --q_theta 100 --r 0.1   # 공격적인 게인
# 결과: outputs/cartpole_lqr.png (막대 각도, 카트 위치, 힘)
```
스크립트 안에 고전 제어의 전 과정이 들어 있다.
1. 시뮬레이터에서 질량 읽기 (모델 파라미터)
2. 카트를 살짝 밀어서 각도 부호 확인 (작은 시스템 식별)
3. 선형화 + 리카티 방정식 → K
4. `u = -K x`를 매 스텝 적용

**RL과 비교해 보기** (같은 카트-폴):
```bash
cd ~/IsaacLab
uv run isaaclab train --task Isaac-Cartpole --num_envs 64 --viz newton_gl physics=newton_mjwarp
uv run isaaclab play  --task Isaac-Cartpole --checkpoint latest --viz newton_gl
```
| | LQR | RL (Isaac-Cartpole) |
|---|---|---|
| 준비 | 모델과 수식 | 보상 함수와 학습 시간(수 분) |
| 결과 | 즉시 동작, 게인 의미가 명확 | 학습 후 동작, 해석은 어려움 |
| 큰 각도에서 시작 | 선형화 범위를 벗어나면 실패 가능 | 학습 범위 안이면 처리 가능 |

## 6. 상위 제어기 ④ RL 정책 = "PD 목표값을 내는 제어기"
보행 RL 환경의 행동(Action)은 대부분 **관절 위치 목표**다.
```python
# Isaac Lab velocity(보행) 환경의 action 설정 (release/3.0.0)
joint_pos = mdp.JointPositionActionCfg(asset_name="robot", joint_names=[".*"], scale=0.5, use_default_offset=True)
# → q_target = q_default + 0.5 * policy_output  →  ImplicitActuator(PD)가 토크로 변환
```
- 그래서 **RL 정책의 성능은 PD 게인에 크게 좌우된다.** 게인이 너무 높으면 딱딱하고 떨리고, 너무 낮으면 흐느적거린다.
- 실제 로봇에 옮길 때도 **같은 Kp/Kd**를 모터 드라이버에 넣어야 한다 → [[Sim-to-Real]]
- 보행 학습 예:
  ```bash
  cd ~/IsaacLab
  uv run isaaclab list_envs                                  # 환경 목록 (G1/H1 보행 등)
  uv run isaaclab train --task <목록의 G1 보행 task 이름> --num_envs 1024
  ```

## 7. MPC는? ([[05_MPC]])
Isaac Lab 3.0에는 MPC 전용 예제가 없다. 대신 이렇게 연결한다.
1. 시뮬레이터에서 상태 읽기 → 2. 노트의 MPC 함수(scipy 또는 OSQP/acados)로 첫 입력 계산 → 3. `set_joint_effort_target` 또는 속도 명령으로 적용
- 예: `amr_sensors.py`(AMR이 통로를 주행)의 속도 명령 부분을 [[05_MPC]]의 `mpc()` 함수로 바꾸면, LiDAR 안전 필드에 따라 **속도 제약이 바뀌는 MPC**가 된다.

## 8. 자주 만나는 문제
| 증상 | 원인 → 해결 |
|---|---|
| 관절이 목표를 못 따라가고 처짐 | 중력 + 낮은 Kp → Kp 올리기, 중력 보상, `disable_gravity` (테스트용) |
| 시뮬레이션이 폭발하거나 떨림 | Kp·Kd 너무 큼 + `IdealPD` + 큰 dt → `ImplicitActuator`로 바꾸거나 dt 줄이기 |
| sim에선 되는데 실제 로봇은 떨림 | 지연·모터 한계 미반영 → `DelayedPDActuatorCfg`, `DCMotorCfg`, 도메인 랜덤화 |
| `stiffness=None`인데 게인이 뭔지 모르겠다 | USD에 저장된 값 사용 중 → 명시적으로 숫자를 넣기 |

## 연결된 개념
- [[01_Control-Basics]] · [[02_PID]] · [[03_Stability]] · [[04_LQR]] · [[05_MPC]]
- [[Isaac-Sensor-Setup]] (설치, 실행 스크립트) · [[Isaac-Lab]]
