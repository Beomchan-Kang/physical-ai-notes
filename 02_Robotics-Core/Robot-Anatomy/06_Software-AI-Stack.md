---
title: ⑥ 소프트웨어·AI 스택 — 펌웨어에서 VLA까지
aliases: [Robot Software Stack, 로봇 소프트웨어, 펌웨어, 미들웨어, ROS 2, 제어 주기, VLA, 로봇 파운데이션 모델, Fleet Management, 관제]
category: 02_Robotics-Core/Robot-Anatomy
level: 입문
status: growing
updated: 2026-12-04
---

# ⑥ 소프트웨어·AI 스택

## 한 줄 정의
**로봇의 지능.** 아래층은 **빠르고 단순하게**(모터 전류를 초당 수만 번), 위층은 **느리지만 똑똑하게**(작업 계획을 초당 몇 번) 동작하는 여러 층의 소프트웨어가 쌓여 있다.

![control rates](images/ra_09_control_rates.png)

## 1. Level 2 — 소프트웨어 계층 (아래에서 위로)

| 층 | 하는 일 | 주기 | 어디서 | 기술 예 |
|---|---|---|---|---|
| ⓪ 펌웨어 | 모터 전류(FOC), 엔코더 읽기, 보호(과전류·과열) | 10~40 kHz | 드라이버 MCU | C, RTOS |
| ① 관절 제어 | 목표 위치·속도 따라가기 (PID) | 1~4 kHz | 드라이버 / 실시간 제어기 | [[02_PID]] |
| ② 전신 제어 / 보행 정책 | 여러 관절을 함께: 균형, 힘 제어, 강화학습 보행 정책 | 50~1000 Hz | 실시간 CPU / GPU | WBC, MPC([[05_MPC]]), RL 정책 |
| ③ 상태 추정 | "나는 어디에, 어떤 자세로?" | 100~1000 Hz | CPU | 칼만 필터, 오도메트리 |
| ④ 인지 (Perception) | 물체·사람·바닥 인식, 지도 만들기 (SLAM) | 5~60 Hz | GPU | 분할·검출 AI, Isaac ROS |
| ⑤ 계획 (Planning) | 경로·팔 궤적 만들기, 충돌 피하기 | 1~50 Hz | CPU/GPU | Nav2, MoveIt, cuMotion |
| ⑥ 작업 지능 | "컵을 치워"를 동작 순서로 바꾸기 | 0.1~30 Hz | GPU | **VLA**, LLM, 행동 트리 |
| ⑦ 운영·관제 | 여러 로봇에 일 배분, 지도 공유, 원격 모니터링, OTA 업데이트 | 초~분 | 서버·클라우드 | Fleet 관리, 대시보드 |
| (옆) 개발 도구 | 시뮬레이션, 데이터 생성, 학습, 테스트 | 오프라인 | 워크스테이션·클라우드 | **Isaac Sim, Isaac Lab, Cosmos, GR00T** |

```mermaid
flowchart TB
    T["⑥ 작업 지능 (VLA / LLM)<br/>'선반에서 빨간 상자를 가져와'"] --> P["⑤ 계획<br/>경로, 팔 궤적"]
    PER["④ 인지<br/>상자 위치, 사람"] --> P
    SE["③ 상태 추정<br/>내 위치·자세"] --> P
    P --> WBC["② 전신 제어 / 보행 정책<br/>관절 목표 30개"]
    WBC --> J["① 관절 PID × 30"]
    J --> FW["⓪ 펌웨어 FOC × 30"]
    FW --> M((모터))
    SENS((센서)) --> PER
    SENS --> SE
```

## 2. 미들웨어: ROS 2
- 여러 프로그램(노드)이 **토픽**으로 데이터를 주고받게 해 주는 "로봇 소프트웨어의 공용 배관". → [[01_ROS2-Basics]]
- 장점: 오픈소스 부품(Nav2, MoveIt, 드라이버) 재사용, 시뮬레이터(Isaac Sim)와 실물을 같은 코드로 연결 ([[01_X-in-the-Loop]]).
- 주의: ROS 2는 주로 ③~⑦층을 담당한다. ⓪~①층은 펌웨어와 EtherCAT 같은 실시간 영역이다.

## 3. 로봇 "설명 파일" — 하드웨어를 소프트웨어가 아는 방법
| 파일 | 내용 | 쓰는 곳 |
|---|---|---|
| **URDF** | 링크·관절·질량·충돌 모양 (XML) | ROS, MoveIt, 대부분의 오픈소스 |
| **MJCF** | MuJoCo용 모델 (XML) | MuJoCo, mjlab |
| **USD** | 장면 전체 + 물리 + 재질 + 센서 | **Isaac Sim / Isaac Lab**, Omniverse |
| SRDF | 그룹·충돌 무시 규칙 등 계획용 추가 정보 | MoveIt |

→ 기구(①)·구동(②)·센서(③)의 사양이 이 파일 안에 **숫자로** 들어간다. 파일이 실물과 다르면 시뮬레이션 결과가 실물과 다르다(Sim-to-Real 갭의 원인 중 하나).

## 4. AI가 들어가는 자리 (Physical AI)
| 방식 | 어느 층 | 설명 | 예 |
|---|---|---|---|
| 고전 제어 + 규칙 | ①~⑤ | 사람이 수식·규칙을 설계 | PID, MPC, A* |
| 인지 AI | ④ | 카메라 영상에서 물체·사람·바닥 인식 | 분할·검출 모델 ([[02_Isaac-ROS-and-Acceleration]]) |
| 강화학습 (RL) | ② | 시뮬레이터에서 수백만 번 시행착오로 보행·조작 정책 학습 | Isaac Lab 보행 정책 |
| 모방학습 (IL) | ②~⑥ | 사람 시연(텔레오퍼레이션) 데이터를 따라 하기 | Diffusion Policy, ACT |
| **VLA** (Vision-Language-Action) | ⑥ (→②) | 영상 + 말 → 동작을 바로 출력하는 큰 모델 | GR00T N 시리즈, π0, OpenVLA |
| 월드 모델 | 개발 도구 | 세상이 어떻게 변할지 예측·생성, 학습 데이터 생성 | Cosmos |

> 💡 요즘 흐름: **위층(⑥)은 큰 AI 모델로**, **아래층(⓪①)은 여전히 고전 제어로**, 중간층(②)은 강화학습 정책으로 바뀌는 중. 그리고 이 AI들을 학습시킬 **데이터를 시뮬레이션(Isaac Sim/Lab)과 합성 데이터로** 만든다.

## 5. 사업 관점: 소프트웨어가 차지하는 것
- 하드웨어 BOM에서 소프트웨어 비중은 작아 보이지만, **개발 인건비와 제품 차별화의 대부분**은 소프트웨어·통합에서 나온다.
- 하드웨어는 한 번 팔면 끝이지만, 소프트웨어(관제·AI 업데이트·데이터)는 **구독(RaaS: Robot-as-a-Service)** 같은 반복 수익 모델로 연결될 수 있다.
- 많이 부딪히는 문제: 현장마다 다른 환경 → 맞춤 개발(SI) 비용 증가. 범용 AI(VLA)는 이 비용을 줄이려는 시도다.

## 6. 헷갈리기 쉬운 점
- **펌웨어 vs 소프트웨어**: 펌웨어는 특정 칩(MCU)에 들어가는 작은 프로그램. "모터가 이상하게 떨린다"는 펌웨어(전류 루프) 문제일 수도, 상위 제어 게인 문제일 수도 있다.
- **정책(Policy)**: 강화학습·모방학습에서 "관측 → 행동"을 내는 신경망. 기존 제어기 자리를 대신한다.
- **주기가 다른 층을 잇는 법**: 위층의 느린 명령(10 Hz)을 아래층(1 kHz)이 그대로 쓰면 뚝뚝 끊긴다 → 보간(interpolation)으로 부드럽게 이어 준다.

## Isaac Sim/Lab에서 해 보기
| 층 | Isaac에서 대응되는 것 | 이 저장소 예제 |
|---|---|---|
| ⓪① 펌웨어·관절 PD | 액추에이터 모델 (`ImplicitActuatorCfg`, `DCMotorCfg`) | `pd_gain_sweep.py` ([[90_Isaac-Control]]) |
| ② 전신 제어 / RL 정책 | Isaac Lab RL 환경 (`decimation` = 정책 주기 ÷ 물리 주기) | Isaac Lab 보행 학습 예제, MicroDuck |
| ③ 상태 추정 | IMU·관절 데이터 (`ImuCfg`, `joint_pos`) | `humanoid_sensors.py` |
| ④ 인지 | Isaac ROS 분할·검출, Replicator 합성 데이터 | [[01_Segmentation-Basics]], [[2026-12-02_Day07-HIL-and-SDG]] |
| ⑤ 계획 | 차동 IK, OSC 제어기, Nav2 연결 | `ik_circle.py` ([[90_Isaac-Kinematics]]) |
| ⑥ VLA | GR00T 정책을 Isaac Lab에서 평가 | (예정) |

**주기 계층을 Isaac Lab에서 확인하기**: RL 환경 설정에서 `sim.dt = 0.005`(물리 200 Hz)이고 `decimation = 4`이면 정책은 200 ÷ 4 = **50 Hz**로 행동을 낸다. 그 사이 4 스텝 동안은 관절 PD(액추에이터 모델)가 목표를 따라간다 — 위 표의 ②층(정책)과 ①층(PD)이 그대로 재현된 것이다.
```python
# Isaac Lab 환경 설정(예) — 주기 계층
self.sim.dt = 0.005          # 물리·관절 PD 주기: 200 Hz   (①층 흉내)
self.decimation = 4          # 정책 주기: 200 / 4 = 50 Hz   (②층)
```

## 연결된 개념
- 이전: [[05_Compute-Power-Comms]] · 다음: [[07_Design-Walkthrough-and-Business]]
- [[01_ROS2-Basics]], [[01_X-in-the-Loop]], [[01_Control-Basics]]
