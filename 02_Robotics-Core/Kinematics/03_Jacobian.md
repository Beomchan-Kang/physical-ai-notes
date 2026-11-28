---
title: 자코비안과 특이점 (Jacobian & Singularity)
aliases: [Jacobian, 자코비안, 속도 기구학, Singularity, 특이점, Manipulability]
category: 02_Robotics-Core/Kinematics
level: 중급
status: growing
updated: 2026-11-29
---

# 자코비안과 특이점

## 한 줄 정의
**자코비안 J(q)**는 관절 속도를 손끝 속도로 바꿔 주는 행렬이다. "관절을 조금 움직이면 손끝이 어느 방향으로 얼마나 움직이나"를 알려 준다.
$$\dot{x} = J(q)\,\dot{q}, \qquad J = \frac{\partial x}{\partial q}$$
- 6축 이상의 팔: J는 6×n (위 3행 = 선속도, 아래 3행 = 각속도)

## 1. 2링크 팔의 자코비안 (손으로 미분)
FK $x = L_1c_1 + L_2c_{12},\ y = L_1s_1 + L_2s_{12}$를 θ로 편미분한다.
$$J = \begin{bmatrix} -L_1 s_1 - L_2 s_{12} & -L_2 s_{12} \\ L_1 c_1 + L_2 c_{12} & L_2 c_{12} \end{bmatrix}$$
**숫자 예** (θ1 = 30°, θ2 = 45°): $J = \begin{bmatrix} -0.636 & -0.386 \\ 0.537 & 0.104 \end{bmatrix}$
- 관절 1만 1 rad/s로 돌리면 손끝 속도 = 첫 번째 열 = (−0.636, 0.537) m/s
- **det(J) = L1·L2·sin θ2** = 0.5 × 0.4 × sin45° = **0.141**

## 2. 자코비안이 쓰이는 곳 3가지
| 용도 | 식 | 예 |
|---|---|---|
| 속도 변환 | $\dot{x} = J\dot{q}$ | 손끝을 직선으로 움직이려면 관절 속도를 얼마로? |
| **힘 변환** | $\tau = J^T F$ | 손끝으로 10 N을 누르려면 관절 토크가 얼마? (OSC, 임피던스 제어) |
| 수치 IK | $\Delta q = J^{-1}\Delta x$ | → [[04_Inverse-Kinematics]] |

**힘 변환 예**: 위 자세에서 손끝으로 아래쪽(−y) 10 N을 누르려면?
$$\tau = J^T\begin{bmatrix}0\\-10\end{bmatrix} = \begin{bmatrix}-0.636 & 0.537\\ -0.386 & 0.104\end{bmatrix}\begin{bmatrix}0\\-10\end{bmatrix} = \begin{bmatrix}-5.37\\-1.04\end{bmatrix}\ \text{N·m}$$

## 3. 특이점 (Singularity)
**det(J) = 0**이 되는 자세다. 자코비안의 역행렬이 없어 **특정 방향으로 손끝을 움직일 수 없다.**

![manipulability](images/kin_04_jacobian_ellipses.png)

- 타원 = 관절 속도를 단위 크기로 줬을 때 손끝이 낼 수 있는 속도의 모양(**조작성 타원**)
- θ2 = 90°: 둥근 타원. 모든 방향으로 잘 움직인다.
- θ2 → 0° (팔을 쭉 폄): 타원이 **선으로 납작해진다.** 팔 방향(바깥쪽)으로는 더 나갈 수 없다 = 특이점
- **조작성 지수** $w = \sqrt{\det(JJ^T)}$: 0이면 특이점. 그림의 w 값이 0.200 → 0.141 → 0.052 → 0.007로 떨어진다.

### 특이점 근처에서 생기는 문제
- 작은 손끝 이동에도 $\dot{q} = J^{-1}\dot{x}$가 **엄청 커진다** → 관절이 갑자기 빨리 돈다 (위험)
- 대처: DLS(감쇠 최소제곱) IK, 특이점을 피하는 경로 계획, 조작성 지수가 작으면 속도를 줄인다

### 3D 로봇 팔의 대표 특이점 (6축 팔 기준)
| 종류 | 자세 | 증상 |
|---|---|---|
| 손목 특이점 | 4축과 6축이 일직선 | 4·6축이 반대로 크게 돌기만 함 |
| 팔꿈치 특이점 | 팔을 완전히 펴거나 접음 | 작업 공간 경계에서 발생 |
| 어깨 특이점 | 손목 중심이 1축 위 | 1축이 갑자기 180° 돌아야 함 |

## 4. 코드 예제 (수치 미분으로 자코비안 확인)
```python
import numpy as np
L1, L2 = 0.5, 0.4
def fk(q): return np.array([L1*np.cos(q[0]) + L2*np.cos(q[0]+q[1]),
                            L1*np.sin(q[0]) + L2*np.sin(q[0]+q[1])])
def jac_numeric(q, eps=1e-6):
    return np.column_stack([(fk(q + eps*e) - fk(q - eps*e)) / (2*eps) for e in np.eye(len(q))])
q = np.radians([30, 45])
J = jac_numeric(q)
print(J.round(3))                         # [[-0.636 -0.386] [ 0.537  0.104]]
print(np.sqrt(np.linalg.det(J @ J.T)))    # 0.141  (조작성)
print(J.T @ np.array([0, -10]))           # [-5.37 -1.04]  (힘 → 토크)
```
> 손으로 미분한 J와 수치 미분 J가 같은지 비교하는 것은 **FK·자코비안 코드를 검증하는 좋은 습관**이다.

## 5. Isaac Sim/Lab에서 해 보기
- 자코비안은 시뮬레이터가 계산해 준다: `robot.data.body_link_jacobian_w` (모양: 환경 × 링크 × 6 × 자유도)
  - 고정 베이스 로봇은 루트 링크가 빠지므로 **링크 인덱스 − 1**을 쓴다 (공식 튜토리얼과 같은 처리)
- 예제 **`ik_circle.py`**: 손끝이 원을 그리는 동안 조작성 지수 $\sqrt{\det(J_pJ_p^T)}$를 기록한다. `--radius 0.45`로 원을 키워 작업 공간 끝에 닿게 하면 조작성이 떨어지고 오차가 커지는 것을 볼 수 있다.
  ```bash
  ./run_isaaclab.sh ik_circle.py --radius 0.15
  ./run_isaaclab.sh ik_circle.py --radius 0.45
  ```
- 자세한 설명: **[[90_Isaac-Kinematics]]**

## 연결된 개념
- 이전: [[02_Forward-Kinematics]] · 다음: [[04_Inverse-Kinematics]]
- [[Operational-Space-Control]] ($\tau = J^TF$ 활용), [[90_Isaac-Control]]
