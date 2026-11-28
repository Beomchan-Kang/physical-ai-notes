---
title: 이동 로봇 기구학 (Mobile Robot Kinematics)
aliases: [Differential Drive, 차동 구동, Unicycle, Mecanum, Ackermann, 오도메트리]
category: 02_Robotics-Core/Kinematics
level: 입문
status: growing
updated: 2026-11-29
---

# 이동 로봇 기구학

## 한 줄 정의
바퀴 회전 속도와 로봇 몸체의 이동 속도(전진 v, 회전 ω) 사이의 관계다. **AMR 제어와 오도메트리의 기본**이다. → [[AMR-Sensors]]

## 1. 구동 방식 비교
| 방식 | 구조 | 움직임 | 예 |
|---|---|---|---|
| **차동 구동 (Differential drive)** | 좌우 바퀴 2개 독립 구동 + 보조 캐스터 | 전진 + 제자리 회전. **옆으로는 못 감** | 대부분의 물류 AMR, 로봇 청소기, Nova Carter |
| 메카넘 / 옴니휠 | 롤러 달린 바퀴 4개 | **전방향(옆으로도) 이동** | 공장 이송, 모바일 매니퓰레이터 (Ridgeback) |
| 애커먼 (Ackermann) | 자동차형 앞바퀴 조향 | 제자리 회전 불가, 최소 회전 반경 존재 | 자율주행차, 실외 배송 |
| 스윙암·트랙 등 | — | 험지 | 순찰 로봇 |

## 2. 차동 구동 기구학
바퀴 반지름 r, 좌우 바퀴 간격(트랙) b, 바퀴 각속도 ω_L, ω_R:
$$v = \frac{r(\omega_R + \omega_L)}{2}, \qquad \omega = \frac{r(\omega_R - \omega_L)}{b}, \qquad R = \frac{v}{\omega}\ (\text{회전 반경})$$
역으로 (속도 명령 → 바퀴):
$$\omega_R = \frac{v + \omega b/2}{r}, \qquad \omega_L = \frac{v - \omega b/2}{r}$$

![diff drive](images/kin_06_diff_drive.png)

**손으로 계산** (r = 0.1 m, b = 0.5 m):
| ω_L, ω_R [rad/s] | v [m/s] | ω [rad/s] | 움직임 |
|---|---|---|---|
| 5, 5 | 0.1·10/2 = **0.50** | 0 | 직진 |
| 4, 6 | **0.50** | 0.1·2/0.5 = **0.40** | 반경 1.25 m로 좌회전 |
| 2, 6 | **0.40** | **0.80** | 반경 0.5 m로 급좌회전 |
| −3, 3 | **0** | **1.20** | **제자리 회전** |

**역계산 예**: AMR에 v = 1.0 m/s, ω = 0.5 rad/s 명령 (ROS `cmd_vel`)
- ω_R = (1.0 + 0.5·0.25) / 0.1 = **11.25 rad/s**, ω_L = (1.0 − 0.125) / 0.1 = **8.75 rad/s**

## 3. 오도메트리 (위치 적분)
매 주기 Δt마다 다음을 계산한다.
$$x \leftarrow x + v\cos\theta\,\Delta t,\quad y \leftarrow y + v\sin\theta\,\Delta t,\quad \theta \leftarrow \theta + \omega\,\Delta t$$
- 바퀴 미끄러짐, 바퀴 반지름 오차(타이어 마모, 짐 무게로 눌림) 때문에 **오차가 계속 쌓인다**.
  - 예: 반지름이 1% 틀리면 100 m 주행에 1 m 오차
  - 트랙 b가 1% 틀리면 회전할 때마다 각도 오차가 쌓여 더 크게 틀어진다
- 그래서 IMU(회전 보정)와 LiDAR(절대 위치 보정)를 합친다 → [[AMR-Sensors]] 4절 그림

### 코드 예제
```python
import numpy as np
r, b, dt = 0.1, 0.5, 0.02
def wheels_from_cmd(v, w):              # cmd_vel -> 바퀴 속도
    return (v - w*b/2) / r, (v + w*b/2) / r
def odom_step(x, y, th, wl, wr):        # 바퀴 엔코더 -> 위치 적분
    v, w = r*(wr + wl)/2, r*(wr - wl)/b
    return x + v*np.cos(th)*dt, y + v*np.sin(th)*dt, th + w*dt

print(wheels_from_cmd(1.0, 0.5))        # (8.75, 11.25)
x = y = th = 0.0
for _ in range(int(3/dt)):              # 3초 동안 (4, 6) rad/s
    x, y, th = odom_step(x, y, th, 4, 6)
print(round(x, 2), round(y, 2), round(np.degrees(th)))   # 그림의 초록 곡선 끝점 근처
```

## 4. 비홀로노믹 (Nonholonomic) 제약
- 차동 구동 로봇은 **옆으로 미끄러질 수 없다**: $\dot{x}\sin\theta - \dot{y}\cos\theta = 0$
- 그래서 옆 칸에 주차하려면 앞뒤로 여러 번 움직여야 한다. 경로 계획기가 이 제약을 알아야 한다(Nav2의 Smac Planner 등).
- 메카넘휠 로봇은 이 제약이 없다(홀로노믹).

## 5. 다리 로봇은? (간단히)
- 각 다리는 짧은 로봇 팔이다. **발 위치 = 다리의 FK**, 원하는 발 위치 → **다리의 IK**
- 몸통 이동은 "어느 발이 땅에 닿아 있나(접촉)"에 따라 달라진다 → [[Legged-Locomotion]]

## 6. Isaac Sim/Lab에서 해 보기
- `amr_sensors.py`는 AMR을 단순화해서 **몸체 속도를 직접** 준다. 여기에 위 식을 붙이면 "바퀴 속도 → 몸체 속도" 단계를 실험할 수 있다.
  ```python
  # amr_sensors.py 의 속도 명령 부분을 바꿔 보기
  wl, wr = 4.0, 6.0
  v, w = 0.1 * (wr + wl) / 2, 0.1 * (wr - wl) / 0.5
  vel = torch.zeros(1, 6, device=sim.device)
  yaw = euler_xyz_from_quat(amr.data.root_quat_w.torch)[2]      # isaaclab.utils.math
  vel[0, 0], vel[0, 1], vel[0, 5] = v * torch.cos(yaw), v * torch.sin(yaw), w
  ```
- 실제 바퀴가 달린 로봇(Nova Carter 등)은 Isaac Sim에서 ROS 2 `cmd_vel`로 움직이고 Nav2와 연결한다 → [[AMR-Sensors]] 8절
- 자세한 설명: **[[90_Isaac-Kinematics]]**

## 연결된 개념
- 이전: [[04_Inverse-Kinematics]]
- [[AMR-Sensors]], [[SLAM]], [[Motion-Planning]], [[05_MPC]] (경로 추종 제어)
