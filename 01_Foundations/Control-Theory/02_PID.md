---
title: PID 제어
aliases: [PID, PD Control, 비례적분미분, Kp Ki Kd]
category: 01_Foundations/Control-Theory
level: 입문
status: growing
updated: 2026-11-29
---

# PID 제어

## 한 줄 정의
오차의 **현재(P), 누적(I), 변화율(D)**에 각각 게인을 곱해 더한 값을 입력으로 쓰는, 가장 널리 쓰이는 피드백 제어기다.

$$u(t) = K_p\, e(t) + K_i \int_0^t e(\tau)\,d\tau + K_d\, \frac{de(t)}{dt}$$

## 1. 세 항의 역할 (비유: 차를 정지선에 세우기)
| 항 | 보는 것 | 효과 | 비유 |
|---|---|---|---|
| **P** (비례) | 지금 오차 | 오차가 클수록 세게 민다. 키우면 빨라지지만 **흔들린다** | 정지선이 멀면 액셀을 많이 |
| **I** (적분) | 쌓인 오차 | 오래 남은 오차를 없앤다 (**정상상태 오차 제거**) | 오르막이라 계속 모자라면 점점 더 밟기 |
| **D** (미분) | 오차가 변하는 속도 | 빨리 다가오면 미리 브레이크 (**댐핑, 오버슈트 감소**) | 정지선에 빨리 다가가면 미리 감속 |

> 로봇 관절에서는 $\frac{de}{dt} \approx -\dot{q}$(목표가 고정일 때)라서 **PD = 스프링 + 댐퍼**로 생각하면 쉽다.
> $\tau = K_p(q_{target} - q) - K_d\,\dot{q}$ → Kp = 스프링 강성(stiffness), Kd = 댐퍼 감쇠(damping)

## 2. 예제: 관절에 걸린 하중 (중력 2 N·m)

![P vs PD vs PID](images/02_pid_gains.png)

| 제어기 | 결과 | 이유 |
|---|---|---|
| P (Kp=40) | 계속 출렁인다 | 댐핑(D)이 거의 없다 (마찰만) |
| PD (Kp=40, Kd=8) | 안정적이지만 **0.95 rad에서 멈춘다** | 하중 2 N·m를 버티려면 오차가 필요하다: $e = 2/40 = 0.05$ rad |
| PID (+Ki=60) | 1.0 rad에 정확히 도달 | I 항이 쌓여서 하중만큼 토크를 채운다 |

**손으로 계산해 보기**: PD의 정상상태 오차 = 하중 토크 / Kp = 2 / 40 = **0.05 rad (약 2.9°)**. Kp를 400으로 올리면 0.005 rad로 줄어든다. 그래서 Isaac Lab의 로봇 팔 설정(`FRANKA_PANDA_HIGH_PD_CFG`)은 Kp를 크게(400) 쓰거나 중력을 끈다.

## 3. 게인 하나씩 바꿔 보기

![tuning](images/03_pid_tuning_grid.png)

- **Kp↑**: 빨라지지만 오버슈트와 진동이 커진다.
- **Kd↑**: 오버슈트가 줄어든다. 너무 크면 굼뜨게 느려진다(과감쇠).

### 감쇠비로 Kd 고르기 (관절 PD의 실전 공식)
관절을 $J\ddot{q} = -K_p q - K_d \dot{q}$인 질량-스프링-댐퍼로 보면 다음과 같다.
$$\omega_n = \sqrt{K_p / J}, \qquad \zeta = \frac{K_d}{2\sqrt{K_p J}}$$
- **임계 감쇠(ζ = 1)**: 오버슈트 없이 가장 빠름 → $K_d = 2\sqrt{K_p J}$
- 예: J = 0.5, Kp = 40 → $K_d = 2\sqrt{20} \approx 8.9$ (위 그림의 Kd=6~8 근처가 깔끔한 이유)
- 예: J = 0.5, Kp = 400 → $K_d \approx 28$

## 4. 튜닝 순서 (현장에서 쓰는 방법)
1. Ki = 0, Kd = 0에서 시작한다.
2. **Kp**를 키워서, 약간 출렁일 정도까지 빠르게 만든다.
3. **Kd**를 키워서 출렁임을 없앤다 (위 공식으로 시작값을 잡는다).
4. 남는 오차가 있으면 **Ki**를 조금 넣는다. 너무 크면 느리게 출렁인다.
5. 실제 로봇에서는 토크 한계, 소음, 센서 노이즈를 보며 줄여 나간다.

> 그 밖에 Ziegler–Nichols 방법(진동이 시작되는 Kp와 주기로 게인을 계산)도 있지만, 로봇 관절은 위 감쇠비 방식이 더 직관적이다.

## 5. 실전에서 만나는 문제

### (1) 적분 와인드업 (Integral Windup)
모터 토크에는 한계(포화)가 있다. 포화된 동안에도 I 항이 계속 쌓이면, 목표에 도달한 뒤에도 쌓인 값 때문에 **크게 넘어갔다가** 돌아온다.

![windup](images/04_integral_windup.png)

- 파랑(대책 없음): 토크가 ±4 N·m에 붙어 있는 동안 적분이 쌓여 1.8 rad까지 넘어간다.
- 주황(anti-windup): 포화 중에는 적분을 멈춘다(conditional integration) → 오버슈트가 거의 없다.
- 다른 방법: 적분값 상한 두기(clamping), back-calculation

### (2) 미분 킥 (Derivative Kick)
목표가 계단처럼 바뀌는 순간 $de/dt$가 무한대가 되어 토크가 튄다 → **오차가 아니라 측정값을 미분**한다($-K_d\dot{q}$). 이 노트의 코드도 이렇게 했다.

### (3) 노이즈
D 항은 센서 노이즈를 키운다 → 저역 통과 필터를 거친 미분을 쓰거나 엔코더 속도를 직접 쓴다.

## 6. 코드 예제 (파이썬, 이산 PID)
```python
class PID:
    def __init__(self, kp, ki, kd, dt, u_max=None):
        self.kp, self.ki, self.kd, self.dt, self.u_max = kp, ki, kd, dt, u_max
        self.i = 0.0

    def step(self, ref, y, y_dot):
        e = ref - y
        u = self.kp * e + self.ki * self.i - self.kd * y_dot   # D on measurement
        saturated = self.u_max is not None and abs(u) >= self.u_max
        if not (saturated and e * u > 0):                      # anti-windup
            self.i += e * self.dt
        if self.u_max is not None:
            u = max(-self.u_max, min(self.u_max, u))
        return u

pid = PID(kp=40, ki=60, kd=8, dt=0.001, u_max=4.0)
tau = pid.step(ref=1.0, y=q, y_dot=qd)   # 1 kHz 루프에서 매번 호출
```

## 7. 어디에 쓰이나 (예)
| 대상 | 무엇을 PID로 | 비고 |
|---|---|---|
| 로봇 팔 관절 | 관절 각도 → 토크 | 대부분 PD + 중력 보상 |
| 휴머노이드·사족 보행 | RL 정책이 낸 **목표 각도**를 PD로 추종 | Kp≈20~100, Kd≈0.5~5 (로봇마다 다름) |
| AMR 바퀴 | 목표 속도 → 모터 전류 | 모터 드라이버 안에 PI 루프 |
| 드론 | 자세(롤·피치) → 모터 추력 차이 | 이중 루프(각도 → 각속도) |
| 그리퍼 | 손가락 위치 / 힘 | 힘 제어는 PI |

## 8. Isaac Sim/Lab에서 해 보기
- Isaac Lab의 `ImplicitActuatorCfg(stiffness=Kp, damping=Kd)`가 곧 관절 PD 제어기다.
- 예제 **`pd_gain_sweep.py`**: Franka 팔 3대에 서로 다른 Kp/Kd를 주고 같은 계단 명령을 보내 응답을 CSV·그래프로 저장한다.
  ```bash
  cd ~/physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/examples
  ./run_isaaclab.sh pd_gain_sweep.py            # 결과: outputs/pd_gain_sweep.png
  ```
- `IdealPDActuatorCfg`(파이썬에서 PD 계산 + 토크 한계), `DCMotorCfg`(모터 토크-속도 곡선)와의 차이 등 자세한 내용: **[[90_Isaac-Control]]**

## 연결된 개념
- 이전: [[01_Control-Basics]] · 다음: [[03_Stability]]
- [[Impedance-Admittance-Control]]: PD를 "가상 스프링"으로 쓰는 힘 제어
