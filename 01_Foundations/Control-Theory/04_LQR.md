---
title: LQR (Linear Quadratic Regulator)
aliases: [LQR, 선형 2차 레귤레이터, 최적 제어, Riccati]
category: 01_Foundations/Control-Theory
level: 중급
status: growing
updated: 2026-11-29
---

# LQR (Linear Quadratic Regulator)

## 한 줄 정의
선형 시스템 $\dot{x} = Ax + Bu$에서 **"상태 오차를 얼마나 싫어하는지(Q)"**와 **"입력을 얼마나 아끼고 싶은지(R)"**를 정해 주면, 둘을 가장 잘 절충하는 피드백 게인 K를 **자동으로 계산**해 주는 최적 제어기다.

$$u = -Kx, \qquad J = \int_0^\infty \left(x^T Q x + u^T R u\right) dt \ \text{를 최소화}$$

## 1. 왜 PID가 아니라 LQR?
- PID는 **오차 하나**를 본다. 카트-폴은 "막대 각도"와 "카트 위치"를 **동시에** 맞춰야 하고, 둘은 서로 얽혀 있다.
- 막대를 세우려면 카트를 막대가 기운 쪽으로 움직여야 하는데, 그러면 카트 위치 오차가 커진다.
- LQR은 상태 4개를 모두 보고 **게인 4개를 한 번에** 정한다.

## 2. Q와 R 정하는 법 (가장 중요한 부분)
| 행렬 | 의미 | 크게 하면 |
|---|---|---|
| Q (상태 가중치) | 각 상태 오차의 "벌점" | 그 상태를 **빨리, 꽉** 맞춘다 |
| R (입력 가중치) | 입력 크기의 "벌점" | 입력을 아낀다 (부드럽고 느린 제어) |

**출발점 공식 (Bryson's rule)**: $Q_{ii} = 1/(\text{허용 오차}_i)^2$, $R = 1/(\text{허용 최대 입력})^2$
- 예: 막대 각도는 0.05 rad까지 허용 → $Q_{\theta} = 400$, 카트 위치는 0.5 m 허용 → $Q_x = 4$

## 3. 계산 방법
1. 시스템을 평형점 근처에서 선형화한다 → A, B
2. **대수 리카티 방정식(ARE)**을 푼다: $A^TP + PA - PBR^{-1}B^TP + Q = 0$
3. 게인: $K = R^{-1}B^TP$

파이썬 (scipy):
```python
import numpy as np
from scipy.linalg import solve_continuous_are

M, m, l, g = 1.0, 0.2, 0.5, 9.81        # 카트 질량, 막대 질량, 막대 길이(무게중심), 중력
A = np.array([[0, 1, 0, 0],
              [0, 0, -m*g/M, 0],
              [0, 0, 0, 1],
              [0, 0, (M+m)*g/(M*l), 0]])
B = np.array([[0], [1/M], [0], [-1/(M*l)]])
Q = np.diag([1, 1, 10, 1])              # [x, x_dot, theta, theta_dot]
R = np.array([[1.0]])

P = solve_continuous_are(A, B, Q, R)
K = np.linalg.solve(R, B.T @ P)
print(K)            # [[ -1.   -2.28 -32.45  -6.9 ]]
# 제어: u = -K @ x
```
- 결과 게인을 보면 **막대 각도 게인(-32.45)**이 가장 크다. 막대를 세우는 것이 가장 급하다는 뜻이다.
- 디지털 제어(이산 시간)는 `solve_discrete_are`를 쓴다 → [[05_MPC]]의 예제 코드

## 4. 예제: 카트-폴 세우기 (14° 기운 상태에서 시작)

![LQR cart-pole](images/07_lqr_cartpole.png)

| 설정 | 막대 각도 | 카트 위치 | 힘 |
|---|---|---|---|
| Q=diag(1,1,10,1), R=1 (파랑) | 부드럽게 세움 | 0.6 m까지 밀려났다 천천히 복귀 | 최대 약 8 N |
| Q=diag(100,1,100,1), R=0.1 (주황) | 더 빨리 세움 | 0.25 m만 밀리고 빨리 복귀 | 최대 약 27 N (**입력을 많이 씀**) |

→ **Q↑ 또는 R↓ = 빠르고 정확하지만 힘을 많이 쓴다.** 실제 모터의 토크 한계 안에 들어가는지 확인해야 한다.
→ 시뮬레이션은 선형화 모델이 아니라 **비선형 모델**로 돌렸다. 평형점 근처에서는 LQR이 잘 동작한다는 것을 보여 준다.

## 5. 한계와 확장
| 한계 | 해결 방향 |
|---|---|
| 선형 모델이 필요하다 (평형점에서 멀어지면 성능 저하) | 여러 점에서 선형화(Gain scheduling), **iLQR**(비선형 궤적 최적화) |
| 토크·속도 **제약**을 직접 못 넣는다 | **MPC** → [[05_MPC]] |
| 모든 상태를 측정해야 한다 | 칼만 필터로 추정 + LQR = **LQG** → [[Kalman-Filter]] |

## 6. 로봇에서 쓰이는 곳
- **이족 보행의 균형**: 무게중심을 역진자(LIPM)로 근사하고 LQR/MPC로 발 위치·ZMP 제어 → [[Legged-Locomotion]]
- **휠-레그, 밸런싱 로봇**(세그웨이형)
- **궤적 추종**: 기준 궤적 주변 오차를 LQR로 보정 (TVLQR)
- 드론 호버링

## 7. Isaac Sim/Lab에서 해 보기
- Isaac Lab에 **`Isaac-Cartpole`** 환경이 있다. 보통은 RL로 학습하지만, 같은 환경에서 LQR과 비교해 보면 "모델 기반 제어 vs 학습"의 차이를 체감할 수 있다.
  ```bash
  cd ~/IsaacLab
  uv run isaaclab train --task Isaac-Cartpole --num_envs 64 --viz newton_gl physics=newton_mjwarp   # RL로 학습
  uv run isaaclab play  --task Isaac-Cartpole --checkpoint latest --viz newton_gl                    # 결과 보기
  ```
- LQR을 Isaac Lab에서 돌리는 방법(관측 → `u = -Kx` → 카트 힘)과 RL 정책과의 비교: **[[90_Isaac-Control]]**

## 연결된 개념
- 이전: [[03_Stability]] · 다음: [[05_MPC]]
- [[Whole-Body-Control]], [[Trajectory-Optimization]]
