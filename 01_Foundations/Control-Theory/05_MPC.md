---
title: MPC (Model Predictive Control)
aliases: [MPC, 모델 예측 제어, Receding Horizon]
category: 01_Foundations/Control-Theory
level: 중급
status: growing
updated: 2026-11-29
---

# MPC (Model Predictive Control, 모델 예측 제어)

## 한 줄 정의
매 순간 **모델로 미래 N 스텝을 예측**하고, **제약(속도·토크·충돌)을 지키면서** 비용이 가장 작은 입력 순서를 최적화한다. 그중 **첫 번째 입력만 실행**하고 다음 순간에 다시 계산한다(Receding horizon).

```
 지금 k ──┬── 예측 k+1 ── k+2 ── ... ── k+N    ← 최적화로 u_k ... u_{k+N-1} 계산
          └─ u_k만 실행 → 다음 스텝에서 처음부터 다시 (창이 한 칸씩 밀려감)
```
> 비유: 운전할 때 **앞 몇십 m를 보며** 핸들과 속도를 계획하지만, 실제로는 지금 핸들만 돌리고 0.1초 뒤 다시 본다.

## 1. 수식
$$\min_{u_0,\dots,u_{N-1}} \sum_{k=0}^{N-1}\left(x_k^T Q x_k + u_k^T R u_k\right) + x_N^T P x_N$$
$$\text{s.t.}\quad x_{k+1} = A x_k + B u_k,\quad u_{min} \le u_k \le u_{max},\quad x_{min} \le x_k \le x_{max}$$
- 목적함수는 LQR과 같은 꼴이다. 차이는 **유한한 미래(N)**와 **제약 조건**이다.
- 선형 모델 + 2차 비용 + 선형 제약 → **QP(2차 계획법)** 문제로, 빠르게 풀린다 (OSQP, qpOASES 등).

## 2. 예제: AMR이 2 m 이동 (가속도 ±1 m/s², 속도 0.6 m/s 제한)
통로에서 AMR의 속도 제한은 안전 규칙이다 (사람 근처 감속 구역 등). 모델: 이중 적분기, Δt = 0.1 s, 예측 N = 20 스텝(2초).

![MPC vs LQR](images/08_mpc_vs_lqr.png)

| | LQR + 출력 자르기(clip) | MPC |
|---|---|---|
| 속도 | **1.5 m/s까지 올라감 (제한 위반)** | 0.6 m/s에서 정확히 멈춤 |
| 위치 | 2.3 m까지 **지나쳤다** 돌아옴 | 오버슈트 없이 2 m 도착 |
| 이유 | 제약을 모르고 계산한 뒤 나중에 잘랐다 | 제약을 **최적화 안에서** 고려 |

→ **"제약이 중요하면 MPC"**가 핵심 메시지다.

### 코드 (scipy로 간단히 구현)
```python
import numpy as np
from scipy.optimize import minimize

dt, N = 0.1, 20
A = np.array([[1, dt], [0, 1]]); B = np.array([0.5*dt*dt, dt])
Q = np.diag([10.0, 1.0]); R = 0.1
TARGET, U_MAX, V_MAX = 2.0, 1.0, 0.6

def mpc(x0, u_warm):
    def cost(u):
        x, c = x0.copy(), 0.0
        for k in range(N):
            x = A @ x + B * u[k]
            e = x - [TARGET, 0]
            c += e @ Q @ e + R * u[k]**2
            c += 1e3 * max(0, abs(x[1]) - V_MAX)**2      # 속도 제한 (soft constraint)
        return c
    res = minimize(cost, u_warm, method="L-BFGS-B", bounds=[(-U_MAX, U_MAX)] * N)  # 입력 제한 (hard)
    return res.x

x, u_warm = np.array([0.0, 0.0]), np.zeros(N)
for step in range(80):
    u_seq = mpc(x, u_warm)
    x = A @ x + B * u_seq[0]                          # 첫 입력만 실행
    u_warm = np.r_[u_seq[1:], u_seq[-1]]              # 다음 계산의 초기값 (warm start)
```
> 실제 로봇에서는 이렇게 범용 최적화 함수를 쓰면 느리다. **OSQP, acados, CasADi** 같은 전용 솔버를 쓴다.

## 3. MPC 설계 시 정할 것
| 항목 | 고려 사항 |
|---|---|
| 예측 구간 N·Δt | 길수록 멀리 보지만 계산량↑. 보행: 0.5~1 s, 자율주행: 2~5 s |
| 모델 | 단순할수록 빠름 (보행 MPC는 몸 전체 대신 **단일 강체 모델**을 많이 씀) |
| 제약 | 토크·속도 한계, 마찰 원뿔(발이 미끄러지지 않게), 장애물 거리 |
| 계산 시간 | 제어 주기 안에 풀려야 함 (보행 MPC: 수 ms) |
| Hard vs Soft 제약 | 반드시 지킬 것(토크)은 hard, 약간 넘어도 되는 것(편안함)은 soft |

## 4. 로봇에서 쓰이는 곳
| 분야 | 예 |
|---|---|
| **사족·이족 보행** | MIT Cheetah의 Convex MPC: 단일 강체 모델로 발 접촉력 최적화. 휴머노이드의 무게중심·ZMP 계획 |
| **자율주행·AMR** | 경로 추종(Nav2의 **MPPI 컨트롤러**: 샘플링 기반 MPC), 차선 유지 |
| **로봇 팔** | 충돌 회피하며 궤적 추종 |
| **드론** | 공격적인 비행 궤적 |

### MPC vs 강화학습(RL): 요즘 트렌드
| | MPC | RL |
|---|---|---|
| 필요 | 정확한 모델 + 실시간 최적화 | 시뮬레이터 + 대량 학습 |
| 강점 | 제약 보장, 해석 가능, 새 목표에 바로 적용 | 모델링 어려운 접촉·지형에 강함, 실행이 빠름(신경망 한 번) |
| 요즘 | 보행에서 RL이 주류가 됨. 하지만 MPC로 시연 데이터를 만들거나, **RL + MPC 혼합**, 안전 필터로 MPC를 씀 | Isaac Lab으로 대규모 병렬 학습 |

## 5. Isaac Sim/Lab에서 해 보기
- Isaac Lab 3.0 저장소에는 MPC 전용 예제가 없다. 대신 **같은 문제를 RL로 푸는 환경**이 많다. 아래 두 가지를 해 볼 수 있다.
  1. 시뮬레이터를 "실제 로봇"처럼 쓰고, 이 노트의 MPC 코드를 매 스텝 호출해 명령을 보낸다.
  2. 같은 과제를 RL 정책과 비교한다.
- AMR 예제 `amr_sensors.py`는 LiDAR로 안전 필드를 만들고 속도를 제한한다. 여기에 위 MPC 코드를 붙이면 "사람이 보이면 속도 제약이 바뀌는 MPC"를 실험할 수 있다.
- 자세한 연결 방법: **[[90_Isaac-Control]]**

## 연결된 개념
- 이전: [[04_LQR]]
- [[Trajectory-Optimization]], [[Legged-Locomotion]], [[Reinforcement-Learning]]
- [[AMR-Sensors]]: AMR 속도 제한과 안전 필드
