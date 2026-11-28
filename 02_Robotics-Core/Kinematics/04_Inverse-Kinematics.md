---
title: 역기구학 (Inverse Kinematics, IK)
aliases: [IK, 역기구학, Differential IK, DLS, Pseudo-inverse, Redundancy]
category: 02_Robotics-Core/Kinematics
level: 중급
status: growing
updated: 2026-11-29
---

# 역기구학 (Inverse Kinematics)

## 한 줄 정의
**원하는 손끝 위치·자세를 만들려면 관절 각도를 얼마로 해야 하는지** 구하는 것이다. FK의 반대 방향이다.
$$q = FK^{-1}(x_{target})$$

| | FK | IK |
|---|---|---|
| 방향 | q → x | x → q |
| 답의 개수 | 항상 1개 | **0개, 1개, 여러 개, 무한 개** |
| 계산 | 행렬 곱 | 방정식 풀이 또는 반복 최적화 |

## 1. 해석적 IK (Analytic): 2링크 팔
코사인 법칙으로 θ2부터 구한다.
$$\cos\theta_2 = \frac{x^2 + y^2 - L_1^2 - L_2^2}{2L_1L_2}, \qquad \theta_2 = \pm\arccos(\cdot)$$
$$\theta_1 = \operatorname{atan2}(y, x) - \operatorname{atan2}(L_2\sin\theta_2,\ L_1 + L_2\cos\theta_2)$$

![IK two solutions](images/kin_03_ik_two_solutions.png)

**손으로 계산**: 목표 (0.6, 0.3), L1 = 0.5, L2 = 0.4
- cos θ2 = (0.36 + 0.09 − 0.25 − 0.16) / (2·0.5·0.4) = 0.04 / 0.4 = **0.1** → θ2 = **±84.3°**
- θ2 = −84.3°(elbow-up): θ1 = atan2(0.3, 0.6) − atan2(0.4·sin(−84.3°), 0.5 + 0.4·0.1) = 26.6° − (−36.4°) = **63.0°**
- θ2 = +84.3°(elbow-down): θ1 = 26.6° − 36.4° = **−9.8°**
- 같은 목표에 **답이 2개**(elbow-up / elbow-down)다.
- **|cos θ2| > 1이면 답이 없다** = 손이 닿지 않는 목표다 (오른쪽 그림: 거리 1.08 m > 0.9 m).

> 산업용 6축 팔은 손목 3축이 한 점에서 만나도록(구형 손목) 설계해서 해석해를 구할 수 있게 한다. 이 경우 답이 **최대 8개**(어깨 앞/뒤 × 팔꿈치 위/아래 × 손목 뒤집기)다. 도구: IKFast

## 2. 수치적 IK (Numerical): 자코비안으로 조금씩 다가가기
해석해가 없는 로봇(7축 Franka, 휴머노이드)은 반복해서 푼다.
```
반복:  e = x_target − FK(q)          # 오차
       Δq = J⁺ e                       # 자코비안으로 관절 변화량 계산
       q ← q + α Δq                    # 조금 이동
       |e|가 충분히 작으면 종료
```
| 방법 | Δq 계산 | 특징 |
|---|---|---|
| 의사역행렬 (pinv) | $J^{+}e = J^T(JJ^T)^{-1}e$ | 빠르게 수렴. **특이점 근처에서 폭주** |
| **감쇠 최소제곱 (DLS)** | $J^T(JJ^T + \lambda^2 I)^{-1}e$ | λ가 큰 움직임을 억제 → 특이점 근처에서도 안정. **실무 기본값** |
| 전치 (Jacobian transpose) | $\alpha J^Te$ | 역행렬 계산이 없어 단순하지만 느림 |
| 최적화 기반 | $\min \|e\|^2 + $ 관절 한계·충돌 제약 | 제약 처리 (TRAC-IK, Pink 등) |

![numeric IK](images/kin_05_numeric_ik.png)

- 닿을 수 있는 목표(실선): 둘 다 10번 안에 수렴한다.
- 살짝 닿지 않는 목표(점선): **pinv는 계속 출렁인다**(빨강). **DLS는 가장 가까운 점에서 조용히 멈춘다**(파랑).

## 3. 여유 자유도 (Redundancy)와 영공간 (Null space)
- 7축 팔(Franka)은 손끝 자세(6자유도)보다 관절이 1개 많다 → 같은 손끝 자세에 **무한히 많은 관절 해**가 있다. 팔꿈치를 돌릴 수 있다.
- 이 여유를 다른 목표에 쓴다.
$$\Delta q = J^{+}e + (I - J^{+}J)\,\Delta q_{0}$$
  - $(I - J^{+}J)$: **영공간 투영**. 손끝을 움직이지 않는 관절 움직임만 남긴다.
  - $\Delta q_0$: 관절 한계에서 멀어지기, 장애물 피하기, 편한 자세 유지 등
- 휴머노이드(30+ 자유도)는 손·발·시선 등 여러 목표를 우선순위로 쌓는 **계층적 IK / 전신 제어**를 쓴다 → [[Whole-Body-Control]]

## 4. 코드 예제 (DLS IK, 파이썬)
```python
import numpy as np
L1, L2 = 0.5, 0.4
def fk(q): return np.array([L1*np.cos(q[0]) + L2*np.cos(q[0]+q[1]), L1*np.sin(q[0]) + L2*np.sin(q[0]+q[1])])
def jac(q):
    s1, c1, s12, c12 = np.sin(q[0]), np.cos(q[0]), np.sin(q[0]+q[1]), np.cos(q[0]+q[1])
    return np.array([[-L1*s1 - L2*s12, -L2*s12], [L1*c1 + L2*c12, L2*c12]])

def ik_dls(target, q, lam=0.05, iters=100, tol=1e-6):
    for i in range(iters):
        e = target - fk(q)
        if np.linalg.norm(e) < tol:
            break
        J = jac(q)
        q = q + J.T @ np.linalg.solve(J @ J.T + lam**2 * np.eye(2), e)
    return q, i, np.linalg.norm(e)

q, n, err = ik_dls(np.array([0.6, 0.3]), np.radians([10, 30]))
print(np.degrees(q).round(1), n, err)      # [-9.8 84.3] 5  7.7e-07
```
→ 시작 자세가 [10°, 30°](팔꿈치가 아래로 굽은 쪽)라서 **elbow-down 해**로 5번 만에 수렴했다. 시작 자세를 [90°, −60°]로 바꾸면 elbow-up 해 [63.0, −84.3]으로 간다. **시작 자세에 따라 다른 해로 간다.**

## 5. IK에서 자주 생기는 문제
| 문제 | 해결 |
|---|---|
| 해가 갑자기 다른 쪽(elbow-up ↔ down)으로 튄다 | 이전 자세에서 출발(warm start), 연속성 유지 |
| 관절 한계를 넘는 해 | 클리핑, 최적화 기반 IK에 제약 추가, 영공간으로 한계 회피 |
| 목표에 닿지 않음 | DLS로 가장 가까운 점까지만 → 작업 공간 확인 |
| 자세(회전) 오차 단위가 위치와 다름 | 위치[m]와 회전[rad]의 가중치 조절 |

## 6. Isaac Sim/Lab에서 해 보기
- Isaac Lab의 **`DifferentialIKController`**가 2절의 수치 IK(한 스텝 버전)다. `ik_method`로 `"pinv"`, `"svd"`, `"trans"`, `"dls"`, `"adaptive_dls"`를 고른다.
- 공식 튜토리얼(목표 자세 3개를 번갈아 추종):
  ```bash
  cd ~/IsaacLab && uv run python scripts/tutorials/05_controllers/run_diff_ik.py --viz kit
  ```
- 예제 **`ik_circle.py`**: 손끝이 아래를 본 채 원을 그린다. pinv와 DLS를 비교하거나 작업 공간 끝까지 밀어 본다.
  ```bash
  cd ~/physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/examples
  ./run_isaaclab.sh ik_circle.py                                  # DLS, 반지름 0.15 m
  ./run_isaaclab.sh ik_circle.py --ik_method pinv --radius 0.45   # 작업 공간 끝: pinv의 약점
  ```
- 자세한 설명: **[[90_Isaac-Kinematics]]**

## 연결된 개념
- 이전: [[03_Jacobian]] · 다음: [[05_Mobile-Robot-Kinematics]]
- [[Motion-Planning]], [[Whole-Body-Control]], [[90_Isaac-Control]] (IK → PD로 이어지는 흐름)
