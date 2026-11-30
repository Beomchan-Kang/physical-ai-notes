---
title: X-in-the-Loop 큰 그림 (MIL · SIL · PIL · HIL)
aliases: [XIL, X-in-the-Loop, MIL, PIL, V-model, 단계별 시험]
category: 04_Simulation-and-Data/SIL-HIL
level: 입문
status: growing
source:
  - 개인 학습자료 5-1 ROS 2 핵심과 SIL, 5-2 HIL과 Jetson (PinkLAB, NVIDIA DLI S-OV-31/32 기반)
  - MathWorks, NI 자료 (MIL/SIL/PIL/HIL 정의와 V-모델)
updated: 2026-11-30
---

# X-in-the-Loop 큰 그림

## 0. 한 문장으로
> **"로봇을 다 만들기 전에, 일부는 진짜로 일부는 가짜(시뮬레이션)로 바꿔 끼우며 단계적으로 시험하는 방법"**이다.

## 1. 비유: 비행기 조종사 훈련
| 단계 | 조종사 훈련 | 로봇 개발 |
|---|---|---|
| 1 | 책으로 비행 원리 공부 | **MIL**: 수식·모델로 제어 아이디어 확인 |
| 2 | 컴퓨터 게임형 시뮬레이터에서 조작 연습 | **SIL**: 진짜 로봇 프로그램을 가상 로봇에 연결해 시험 |
| 3 | 실제 조종석과 똑같은 장비가 달린 시뮬레이터 | **HIL**: 진짜 로봇 컴퓨터를 가상 세계에 연결해 시험 |
| 4 | 실제 비행 | **실제 시험**: 진짜 로봇, 진짜 환경 |
→ 뒤로 갈수록 **현실에 가깝지만 비싸고 위험하고 느리다.** 그래서 앞 단계에서 문제를 최대한 많이 잡는다.

## 2. "루프"는 무엇을 말하나
로봇은 다음을 끝없이 반복한다.
```
      ┌──────────────► [ 두뇌: 소프트웨어 ] ───────────────┐
      │   센서 데이터        (판단: 어디로 갈까?)        명령 (/cmd_vel)
      │                                                      ▼
 [ 센서 ] ◄──────── [ 세상(환경) ] ◄────────── [ 몸: 모터·바퀴 ]
   카메라·LiDAR          바닥·장애물·사람              움직임
```
**X-in-the-Loop** = 이 고리의 어느 부분을 진짜로 두고 어느 부분을 시뮬레이션으로 바꾸느냐에 따라 이름이 붙는다.

## 3. 네 단계 비교

```
 MIL   [ 제어 모델(수식/블록) ] ⇄ [ 가상 로봇+세상 ]          ← 모두 수식, 개발 PC 안
 SIL   [ 진짜 로봇 SW (ROS 2 노드) ] ⇄ [ 가상 로봇+세상 ]     ← 같은 개발 PC (또는 두 PC)
 PIL   [ 진짜 SW, 실제 칩(프로세서) 위 ] ⇄ [ 가상 로봇+세상 ]  ← 칩이 계산을 똑같이 하나?
 HIL   [ 진짜 SW, 실제 로봇 컴퓨터(Jetson) ] ⇄ [ 가상 로봇+세상 ] ← 네트워크·메모리·속도·전력까지
 실제  [ 진짜 SW, 실제 컴퓨터 ] ⇄ [ 진짜 로봇+진짜 세상 ]
```

| 단계 | 소프트웨어 | 돌아가는 곳 | 로봇·환경 | 확인하는 것 | 비용·위험 |
|---|---|---|---|---|---|
| **MIL** (Model) | 수식·블록 모델 | 개발 PC | 시뮬레이션 | 제어 아이디어가 맞나 | 가장 낮음 |
| **SIL** (Software) | **실제 코드** | 개발 PC | 시뮬레이션 | **알고리즘·논리가 맞나**, 버그 | 낮음 |
| **PIL** (Processor) | 실제 코드 | **실제 칩**(보드) | 시뮬레이션 | 칩에서 계산 결과·속도가 같나 | 중간 |
| **HIL** (Hardware) | 실제 코드 | **실제 로봇 컴퓨터** (Jetson, ECU) | 시뮬레이션 | **실제 하드웨어에서도 돌아가나** (속도·메모리·전력·통신) | 중간 |
| 실제 시험 | 실제 코드 | 실제 컴퓨터 | **실제** | 최종 확인 | 가장 높음 |

> 로봇·Physical AI 쪽에서는 보통 **SIL → HIL → 실제 시험** 세 단계로 이야기한다. MIL·PIL은 자동차·항공에서 MATLAB/Simulink로 제어기를 만들 때 자주 쓰는 구분이다.

## 4. 각 단계에서만 잡히는 문제 (예)
| 문제 | MIL | SIL | HIL | 실제 |
|---|---|---|---|---|
| 제어 공식 자체가 틀림 (예: 부호 반대) | ✅ | ✅ | ✅ | ✅ |
| 코드 버그 (단위 m vs cm 혼동, 토픽 이름 틀림) | — | ✅ | ✅ | ✅ |
| AI 모델이 어두운 조명에서 실패 | — | ✅ (조명 바꿔 시험) | ✅ | ✅ |
| Jetson 메모리가 모자라 모델이 안 올라감 | — | — | ✅ | ✅ |
| 처리 속도가 카메라 30 FPS를 못 따라감 | — | (PC가 빨라 안 보임) | ✅ | ✅ |
| 네트워크로 영상을 보낼 때 지연 | — | — | ✅ | ✅ |
| 실제 바퀴 미끄러짐, 센서 고장, 진동 | — | (흉내만 가능) | (흉내만 가능) | ✅ |
→ **왼쪽에서 잡을 수 있는 문제는 왼쪽에서 잡는다.** 오른쪽으로 갈수록 고치는 비용이 커진다.

## 5. V-모델: 개발과 시험의 짝
```
 요구사항 정의 ─────────────────────────────── 실제 환경 시험 (인수 시험)
    시스템 설계 ───────────────────────── HIL (시스템 통합 시험)
       세부 설계(알고리즘) ──────────── SIL (소프트웨어 통합 시험)
          코드 작성 ─────────────── 단위 시험 / MIL·SIL
                    ╲      구현     ╱
```
- 왼쪽(설계)으로 내려가며 만들고, 오른쪽(시험)으로 올라가며 **같은 높이의 설계를 검증**한다.
- 실제로는 한 번에 끝나지 않고 **SIL ↔ HIL ↔ 실제를 여러 번 오가며 고친다(반복).**

## 6. 이 과정(DLI)에서의 흐름
| 일차 | 내용 | 단계 |
|---|---|---|
| 5일차 오전 | 개념 (5-1 SIL, 5-2 HIL) | — |
| 5일차 오후 | Isaac Sim에서 키보드로 Nova Carter 운전 (`teleop` → `/cmd_vel`) | **SIL** |
| 6일차 | 영상 분할 (Isaac ROS) | SIL |
| 7일차 | PC 두 대로 HIL 구조 재현 (PC A: Isaac Sim, PC B: 로봇 컴퓨터 역할) | **HIL** |

## 다음 읽을 것
- [[02_SIL]]: SIL 자세히, 실습 코드 포함
- [[03_HIL]]: HIL과 Jetson 자세히
- 용어가 어려우면: [[00_Terms-for-Beginners]]

## 참고 자료
- NVIDIA DLI — Developing Robots with SIL in Isaac Sim: https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-sim/latest/developing-robots-with-sil-in-isaac-sim/index.html
- NVIDIA DLI — Leveraging ROS 2 and HIL in Isaac Sim: https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-sim/latest/leveraging-ros-2-and-hil-in-isaac-sim/index.html
- MathWorks — What are MIL, SIL, PIL, and HIL?: https://mathworks.com/matlabcentral/answers/440277-what-is-mil-sil-pil-hil-and-how-do-they-integrate-in-model-based-design-approach
- MathWorks — V-model for system development: https://www.mathworks.com/help/ecoder/gs/v-model-for-system-development.html
