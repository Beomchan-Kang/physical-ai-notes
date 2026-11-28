# Kinematics — 기구학

**힘은 생각하지 않고, 움직임의 "기하학"만** 다룬다. 관절 각도와 손끝·발·바퀴의 위치·속도 사이의 관계다.
제어([../../01_Foundations/Control-Theory](../../01_Foundations/Control-Theory/))가 "어떻게 따라가나"라면, 기구학은 **"어디로 가야 하나"**를 계산한다.

## 읽는 순서
| # | 노트 | 핵심 질문 | 대표 그림 / 예제 |
|---|---|---|---|
| 1 | [01_Frames-and-Rotations.md](01_Frames-and-Rotations.md) | 위치·자세를 어떻게 표현하고 좌표계를 어떻게 바꾸나? 쿼터니언 xyzw vs wxyz | 좌표계 이어 붙이기 |
| 2 | [02_Forward-Kinematics.md](02_Forward-Kinematics.md) | 관절 각도 → 손끝 위치 (DH, URDF) | 2링크 FK·작업 공간, Franka DH 표 |
| 3 | [03_Jacobian.md](03_Jacobian.md) | 관절 속도 ↔ 손끝 속도, 힘 ↔ 토크, 특이점 | 조작성 타원 |
| 4 | [04_Inverse-Kinematics.md](04_Inverse-Kinematics.md) | 손끝 목표 → 관절 각도 (해석적·수치적, DLS, 여유 자유도) | 해 2개, pinv vs DLS |
| 5 | [05_Mobile-Robot-Kinematics.md](05_Mobile-Robot-Kinematics.md) | 바퀴 속도 ↔ 로봇 이동 (차동 구동, 오도메트리) | 차동 구동 궤적 |
| ⭐ | [90_Isaac-Kinematics.md](90_Isaac-Kinematics.md) | **Isaac Lab에서 FK·자코비안·IK를 어떻게 쓰나** | `fk_check.py`, `ik_circle.py` |

## 한 장 요약
```
 관절 q ──FK──▶ 손끝 포즈 x            (항상 답 1개)
 관절 q ◀──IK── 손끝 포즈 x            (답 0개 / 여러 개 / 무한 개)
 관절 속도 q̇ ──J──▶ 손끝 속도 ẋ        J = ∂x/∂q, det(J)=0 이면 특이점
 관절 토크 τ ◀──Jᵀ── 손끝 힘 F
 바퀴 (ωL, ωR) ──▶ (v, ω) ──적분──▶ 오도메트리 (x, y, θ)
```

## 그림 다시 그리기 (Ubuntu)
```bash
cd ~/physical-ai-notes
.venv/bin/python 02_Robotics-Core/Kinematics/scripts/kinematics_demos.py
```
링크 길이(`L1, L2`), 목표 위치, 바퀴 속도를 바꿔 가며 실행해 본다.

## Isaac 예제 실행
```bash
cd ~/physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/examples
./run_isaaclab.sh fk_check.py --headless       # 직접 만든 FK vs 시뮬레이터
./run_isaaclab.sh ik_circle.py                 # 수치 IK로 원 그리기
```
