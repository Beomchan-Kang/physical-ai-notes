---
title: Isaac Sim/Lab에서의 기구학 (적용법과 예제)
aliases: [Isaac 기구학, body_pose_w, body_link_jacobian_w, DifferentialIKController, FrameTransformer]
category: 02_Robotics-Core/Kinematics
level: 입문~중급
status: growing
source: [Isaac Lab release/3.0.0 소스 (utils/math.py, controllers/differential_ik*, tutorials/05_controllers/run_diff_ik.py, assets/franka.py)]
updated: 2026-11-29
---

# Isaac Sim/Lab에서의 기구학

> 기준: **Isaac Lab 3.0** (`release/3.0.0`) · Ubuntu 24.04 터미널 · 쿼터니언 순서 **(x, y, z, w)**
> 예제 위치: [`05_Tools-and-Platforms/NVIDIA-Stack/examples/`](../../05_Tools-and-Platforms/NVIDIA-Stack/examples/) · 설치: [[Isaac-Sensor-Setup]] 0절

## 1. 이론 ↔ Isaac Lab 대응표
| 이론 | Isaac Lab에서 | 모양(shape) |
|---|---|---|
| 링크 포즈 (FK 결과) | `robot.data.body_pose_w.torch` | (환경, 링크, 7) = 위치 3 + 쿼터니언 xyzw 4 |
| 루트(베이스) 포즈 | `robot.data.root_pose_w.torch` | (환경, 7) |
| 관절 각도·속도 | `robot.data.joint_pos.torch`, `joint_vel` | (환경, 관절) |
| 자코비안 | `robot.data.body_link_jacobian_w.torch` | (환경, 링크*, 6, 자유도) *고정 베이스는 루트 제외 → 인덱스 −1 |
| 좌표 변환 | `isaaclab.utils.math`의 `combine_frame_transforms`, `subtract_frame_transforms` | — |
| 회전 변환 | `quat_from_euler_xyz`, `euler_xyz_from_quat`, `matrix_from_quat`, `quat_apply` | — |
| 수치 IK | `DifferentialIKController` (`pinv`/`svd`/`trans`/`dls`/`adaptive_dls`) | — |
| 링크 사이 상대 포즈 센서 | `FrameTransformerCfg` | — |
| 이름 → 인덱스 | `robot.find_joints("panda_joint[1-7]")`, `robot.find_bodies("panda_hand")` | 정규식 사용 |

> ⚠️ `*_w`는 **세계 좌표**다. 로봇 베이스 기준 값이 필요하면 `subtract_frame_transforms(root_pos, root_quat, body_pos, body_quat)`로 바꾼다. 여러 환경을 복제하면 환경마다 원점이 달라서 이 변환이 특히 중요하다.

## 2. 예제 ① FK 검증 — `fk_check.py` ([[02_Forward-Kinematics]])
Franka를 무작위 자세 5개에 두고, **직접 만든 DH FK**와 **Isaac Lab이 알려 주는 `panda_hand` 포즈**를 비교한다.
```bash
cd ~/physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/examples
./run_isaaclab.sh fk_check.py --headless
./run_isaaclab.sh fk_check.py --num_samples 20 --headless
```
출력 형식:
```
--- sample 0  q = [x.xx, ...]
  sim  pos  = [...]  quat(xyzw) = [...]
  sim  euler xyz [deg] = [...]
  ours pos  = [...]
  error: position 0.0xx mm, orientation 0.0xx deg
```
- 오차가 **1 mm 미만, 0.1° 미만**이면 DH 표와 시뮬레이터 모델이 일치한다는 뜻이다.
- 코드에서 볼 부분:
  - `mdh()`: Modified DH 변환 행렬
  - `subtract_frame_transforms`: 세계 좌표 → 베이스 좌표 변환
  - `HAND_YAW = −45°`: Franka 손 좌표계는 플랜지에서 z축으로 −45° 돌아 있다
- 해 볼 것:
  1. DH 표에서 `0.0825` 하나를 `0.08`로 바꿔 보자. 오차가 몇 mm 생기나? 캘리브레이션 오차가 손끝에 어떻게 퍼지는지 체감할 수 있다.
  2. `HAND_YAW`를 0으로 바꾸면 위치 오차는 그대로인데 자세 오차만 45° 생긴다.

## 3. 예제 ② 수치 IK로 원 그리기 — `ik_circle.py` ([[03_Jacobian]], [[04_Inverse-Kinematics]])
손끝이 **아래를 본 채(쿼터니언 xyzw = (1,0,0,0))** 수평 원을 그린다.

매 스텝 하는 일:
```python
cmd = [cx + r*cos(a), cy + r*sin(a), cz, 1, 0, 0, 0]          # 1. 목표 포즈 (베이스 좌표)
ik.set_command(cmd)
jac = robot.data.body_link_jacobian_w.torch[:, ee_jac_idx, :, jac_joint_ids]       # 2. 자코비안
ee_pos_b, ee_quat_b = subtract_frame_transforms(root_pos, root_quat, ee_pos_w, ee_quat_w)  #    현재 손 포즈
q_des = ik.compute(ee_pos_b, ee_quat_b, jac, q)                 # 3. Δq = J⁺·e (한 스텝)
robot.set_joint_position_target_index(target=q_des, joint_ids=arm_ids)   # 4. 관절 PD가 따라감
```
→ **IK(기구학)가 관절 목표를 만들고, PD(제어)가 그 목표를 따라간다.** [[90_Isaac-Control]]의 구조와 같다.

```bash
./run_isaaclab.sh ik_circle.py                                   # DLS, 반지름 0.15 m
./run_isaaclab.sh ik_circle.py --radius 0.45                     # 작업 공간 끝까지
./run_isaaclab.sh ik_circle.py --ik_method pinv --radius 0.45    # pinv 비교
./run_isaaclab.sh ik_circle.py --center 0.3 0.0 0.2 --radius 0.1 # 몸 가까이 낮게
# 결과: outputs/ik_circle_<method>_r<radius>.png (경로, 추적 오차, 조작성 지수)
```
예상 결과 (이론으로 미리 맞혀 보기):
| 설정 | 예상 | 근거 |
|---|---|---|
| r = 0.15, DLS | 오차 수 mm 이하, 조작성 일정 | 작업 공간 한가운데 |
| r = 0.45, DLS | 원의 먼 쪽에서 오차 증가, 조작성 감소 | 팔이 거의 펴짐 = 특이점 근처 ([[03_Jacobian]] 3절) |
| r = 0.45, pinv | 먼 쪽에서 관절이 급하게 움직이거나 떨림 | pinv는 특이점 근처에서 Δq가 커짐 ([[04_Inverse-Kinematics]] 2절) |

## 4. 예제 ③ 공식 튜토리얼
```bash
cd ~/IsaacLab
uv run python scripts/tutorials/05_controllers/run_diff_ik.py --viz kit                 # Franka, 128개 환경
uv run python scripts/tutorials/05_controllers/run_diff_ik.py --robot ur10 --viz kit    # UR10
uv run python scripts/tutorials/05_controllers/run_osc.py --viz kit                     # 작업공간 제어 (J^T F)
```
- `run_diff_ik.py`의 목표 쿼터니언 `[0.5, 0, 0.5, 1.0, 0.0, 0.0, 0.0]`은 **(x, y, z, qx, qy, qz, qw)** 순서다. 마지막 네 개는 x축 180° 회전이다.

## 5. FrameTransformer: 링크 사이 상대 포즈를 센서처럼 받기
"손끝에서 본 물체 위치", "골반에서 본 발 위치"처럼 자주 쓰는 상대 포즈는 센서로 등록해 두면 편하다. 강화학습 관측값을 만들 때 많이 쓴다.
```python
from isaaclab.sensors import FrameTransformerCfg, OffsetCfg

ee_frame = FrameTransformerCfg(
    prim_path="{ENV_REGEX_NS}/Robot/panda_link0",               # 기준 좌표계 (베이스)
    target_frames=[
        FrameTransformerCfg.FrameCfg(
            prim_path="{ENV_REGEX_NS}/Robot/panda_hand",
            name="end_effector",
            offset=OffsetCfg(pos=(0.0, 0.0, 0.1034)),           # 손 → 손가락 끝 중심(TCP)
        ),
    ],
    debug_vis=True,
)
# 사용: scene["ee_frame"].data.target_pos_source.torch  → 베이스 기준 TCP 위치 (환경, 프레임, 3)
```
- 공식 튜토리얼: `uv run python scripts/tutorials/04_sensors/run_frame_transformer.py --viz kit`
- ⚠️ 필드 이름(`target_pos_source` 등)은 버전마다 바뀔 수 있다. `print(scene["ee_frame"])`로 확인한다.

## 6. 이동 로봇 기구학은? ([[05_Mobile-Robot-Kinematics]])
- `amr_sensors.py`(물류 AMR 예제)에서 몸체 속도를 직접 주는 부분을 **차동 구동 식**(바퀴 속도 → v, ω)으로 바꾸는 코드 조각을 [[05_Mobile-Robot-Kinematics]] 6절에 적어 두었다.
- 바퀴가 실제로 달린 로봇(Nova Carter)은 Isaac Sim + ROS 2 `cmd_vel`로 움직인다 → [[AMR-Sensors]] 8절

## 7. 자주 만나는 문제
| 증상 | 원인 → 해결 |
|---|---|
| IK가 엉뚱한 방향으로 간다 | 목표가 세계 좌표인데 베이스 좌표로 줬거나 반대 → `subtract_frame_transforms` 확인 |
| 손이 뒤집혀 있다 | 쿼터니언 순서(xyzw vs wxyz) 혼동 → 항등 회전이 `(0,0,0,1)`인지 확인 |
| 자코비안 크기가 안 맞는다 | 고정 베이스는 링크 인덱스 −1, 부유 베이스는 앞에 6열 추가(`num_base_dofs`) |
| 관절이 한계에 붙어 멈춘다 | IK가 한계를 모름 → `joint_limit_avoidance_gain` 설정, 목표를 작업 공간 안으로 |
| 원이 찌그러진다 | IK는 한 스텝씩 따라가므로 지연이 생긴다 → 원을 천천히(`--period` 늘리기), PD 게인 확인 |

## 연결된 개념
- [[01_Frames-and-Rotations]] · [[02_Forward-Kinematics]] · [[03_Jacobian]] · [[04_Inverse-Kinematics]] · [[05_Mobile-Robot-Kinematics]]
- [[90_Isaac-Control]] (IK 다음 단계: PD·OSC) · [[Isaac-Sensor-Setup]]
