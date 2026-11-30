---
title: OmniGraph로 Nova Carter 구동하기 (교재 5-3)
aliases: [Nova Carter, OmniGraph, Action Graph, cmd_vel, Twist, teleop_twist_keyboard, ROS_DOMAIN_ID, Differential Controller, Articulation Controller]
category: 08_Projects-and-Labs
level: 입문
status: growing
updated: 2026-11-30
---

# OmniGraph로 Nova Carter 구동하기 (교재 5-3)

> 통신 개념 → 터미널 코드 → Action Graph 노드와 선 → 노드 값 → 운전 명령 → 문제 해결 순서로 정리한 복습 노트입니다.
> 실습 환경: **Isaac Sim 5.1 · ROS 2 Jazzy · Ubuntu 24.04**

## 목차

0. [통신 개념](#0-통신-개념)
1. [터미널 1 — Isaac Sim 켜기](#1-터미널-1--isaac-sim-켜기)
2. [방과 로봇 놓기](#2-방과-로봇-놓기)
3. [Action Graph — 노드와 선](#3-action-graph--노드와-선)
4. [노드 값 넣기](#4-노드-값-넣기)
5. [터미널 2 — 로봇 운전하기](#5-터미널-2--로봇-운전하기)
6. [전체 흐름 한 장 요약](#6-전체-흐름-한-장-요약)
7. [안 움직일 때 확인 순서](#7-안-움직일-때-확인-순서)
8. [부록 — `jazzy`는 왜 쓰나?](#8-부록--jazzy는-왜-쓰나)

---

## 0. 통신 개념

### "통신"이 왜 필요한가

이번 실습에서는 서로 다른 두 프로그램이 대화해야 합니다.

| 프로그램 | 하는 일 |
|---|---|
| 터미널 | 키보드로 "앞으로 가!" 명령을 만든다 |
| Isaac Sim | 가상 로봇이 사는 곳 |

둘은 원래 서로를 모릅니다. **ROS 2**가 둘을 이어 주는 공용 통신 규칙이에요.

### ROS 2 통신 = 라디오 방송

| ROS 2 용어 | 라디오 비유 | 이번 실습에서 |
|---|---|---|
| 토픽 (Topic) | 주파수 (예: FM 89.1) | `/cmd_vel` |
| 발행 (Publish) | 방송국이 송출 | 터미널의 `ros2 topic pub`, `teleop` |
| 구독 (Subscribe) | 라디오로 듣기 | Isaac Sim의 **ROS2 Subscribe Twist** 노드 |
| 메시지 (Message) | 방송 내용의 형식 | `Twist` (선속도 + 각속도) |
| `ROS_DOMAIN_ID` | 지역 (서울 방송 / 부산 방송) | 내 좌석 번호 |

핵심은 이렇습니다.

- 방송국은 누가 듣는지 모르고 그냥 송출합니다.
- 라디오는 주파수만 맞추면 들립니다.
- 그래서 **토픽 이름과 도메인 번호만 같으면** 어떤 프로그램끼리든 통신이 됩니다.

### `ROS_DOMAIN_ID`가 왜 좌석 번호인가

교실 PC 20대가 모두 `/cmd_vel`로 방송하면, 내 키보드로 옆 사람 로봇이 움직일 수 있어요. 그래서 PC마다 다른 "지역 번호"를 줘서 **내 방송은 내 PC에서만 들리게** 합니다.

### ROS 2 Bridge

Isaac Sim 안에 들어 있는 **통역사**예요. 바깥 ROS 2 방송을 Isaac Sim 내부 언어로 바꿔 줍니다. Isaac Sim 5.1에서는 기본으로 켜져 있어요.

```mermaid
flowchart LR
  T["터미널<br/>ros2 topic pub / teleop"] -- "/cmd_vel (Twist)<br/>같은 ROS_DOMAIN_ID" --> B["ROS 2 Bridge<br/>(Isaac Sim 안의 통역사)"]
  B --> S["ROS2 Subscribe Twist 노드"]
```

---

## 1. 터미널 1 — Isaac Sim 켜기

```bash
source /opt/ros/jazzy/setup.bash
echo $ROS_DOMAIN_ID
~/nvidia_dli/isaacsim/isaac-sim.sh
```

| 줄 | 하는 일 | 쉬운 말 |
|---|---|---|
| `source /opt/ros/jazzy/setup.bash` | ROS 2(Jazzy 버전) 설정을 이 터미널에 적용 | "이 창에서 ROS 2 쓸 거야" 선언. **새 터미널을 열 때마다 매번** 해야 함 |
| `echo $ROS_DOMAIN_ID` | 변수 값을 화면에 출력 | `echo` = 말해 봐, `$` = 변수 안의 값. 내 좌석 번호가 나오는지 확인 |
| `~/nvidia_dli/isaacsim/isaac-sim.sh` | Isaac Sim 실행 | `~` = 내 홈 폴더, `.sh` = 실행 파일 |

> **순서가 중요한 이유:** `source`를 먼저 한 터미널에서 Isaac Sim을 켜야 Isaac Sim이 ROS 2 설정(도메인 번호 포함)을 물려받습니다.

---

## 2. 방과 로봇 놓기

코드가 아니라 메뉴 조작입니다.

| 단계 | 내용 |
|---|---|
| Simple Room | 가운데 탁자가 있는 방. 바닥 높이 **z = −0.77 m**, 탁자 윗면 **z ≈ 0** |
| Nova Carter 추가 | 처음엔 원점, 즉 **탁자 위**에 생김 |
| Translate = `(0, −2, −0.6)` | 탁자 옆, 바닥보다 17 cm 위로 옮김 (−0.6 − (−0.77) = 0.17 m) |
| Play 2초 | 로봇이 바닥으로 떨어지면 물리(중력)가 켜져 있다는 확인 |
| Stop | **그래프는 Stop 상태에서 만든다** |

---

## 3. Action Graph — 노드와 선

### 3-1. Action Graph란?

글자 대신 **블록(노드)과 선**으로 짜는 프로그램입니다. 블록 하나가 "작은 기계" 하나라고 생각하면 돼요. 공장 라인처럼, 앞 기계의 출력이 선을 타고 다음 기계의 입력으로 들어갑니다.

| 부분 | 뜻 |
|---|---|
| 블록 **왼쪽** 점 | 입력 (받는 곳) |
| 블록 **오른쪽** 점 | 출력 (내보내는 곳) |
| 선 잇기 | 오른쪽 점을 눌러 다른 블록의 왼쪽 점으로 끌어다 놓기 |

### 3-2. 선에는 두 종류가 있다

이 그래프가 헷갈리는 가장 큰 이유입니다.

| 선 종류 | 역할 | 비유 | 이름 예 |
|---|---|---|---|
| **실행선 (Exec)** | "지금 일해!" 신호 | 공장 출근 벨 | `Tick`, `Exec In`, `Exec Out` |
| **데이터선** | 값을 전달 | 컨베이어 벨트 위 부품 | `Linear Velocity`, `Value`, `Array` |

> ⚠️ **실행선이 연결돼 있지 않은 블록은 값이 있어도 일을 안 합니다.** 벨이 안 울리니까요.

### 3-3. 노드 11개 — 각자의 역할

| # | 노드 | 비유 | 하는 일 |
|---|---|---|---|
| 1 | On Playback Tick | ⏰ 시계 | Play 중 매 프레임(1초에 수십 번) "일해!" 신호를 냄. 그래프의 시작점 |
| 2 | ROS2 Context | 📻 지역 설정 | `ROS_DOMAIN_ID` 같은 연결 설정을 담음 |
| 3 | ROS2 Subscribe Twist | 👂 귀 (라디오) | `/cmd_vel` 방송을 듣고 선속도·각속도를 꺼냄 |
| 4 | Scale To/From Stage Units | 📏 단위 변환기 | ROS는 m를 쓰고 장면은 cm일 수도 있어서 맞춰 줌 (오늘은 둘 다 m라 값이 그대로) |
| 5, 6 | Break 3-Vector × 2 | ✂️ 포장 뜯기 | `(x, y, z)` 묶음을 x, y, z 낱개로 나눔 |
| 7 | Differential Controller | 🧮 계산기 | "앞으로 얼마, 회전 얼마" → "왼쪽 바퀴 얼마, 오른쪽 바퀴 얼마" |
| 8, 9 | Constant Token × 2 | 🏷️ 이름표 | 글자 하나를 담음 (바퀴 관절 이름) |
| 10 | Make Array | 📦 묶음 상자 | 이름표 두 개를 목록 하나로 묶음 |
| 11 | Articulation Controller | 🦾 손 | 실제 바퀴 관절에 속도를 넣어 돌림 |

### 3-4. 전체 그림

```
           ⏰ On Playback Tick
            │ Tick          │ Tick                     (━━ 실행선)
            ▼               ▼                          (── 데이터선)
📻 ROS2 Context            🦾 Articulation Controller ◀━━━━━━━━━━━━━┐
   │ Context                  ▲ Velocity    ▲ Joint Names          │
   ▼                          │ Command     │                      │
👂 ROS2 Subscribe Twist       │             │                      │
   │Exec Out  │Linear   │Angular            │                      │
   │          ▼         │                   │                      │
   │   📏 Scale Units   │              📦 Make Array               │
   │          │Result   │               ▲input0  ▲input1           │
   │          ▼         ▼               │        │                 │
   │   ✂️ Break(위)  ✂️ Break(아래)     🏷️ Token  🏷️ Token          │
   │       │ X          │ Z            (left)   (right)            │
   │       ▼            ▼                                          │
   └━━▶ 🧮 Differential Controller ─── Velocity Command ───────────┘
```

같은 그래프를 Mermaid로 그리면 다음과 같습니다(굵은 선 = 실행선, 가는 선 = 데이터선).

```mermaid
flowchart LR
  tick["⏰ On Playback Tick"]
  ctx["📻 ROS2 Context"]
  sub["👂 ROS2 Subscribe Twist"]
  scale["📏 Scale To/From Stage Units"]
  b1["✂️ Break 3-Vector (위)"]
  b2["✂️ Break 3-Vector (아래)"]
  diff["🧮 Differential Controller"]
  tl["🏷️ Constant Token<br/>joint_wheel_left"]
  tr["🏷️ Constant Token<br/>joint_wheel_right"]
  arr["📦 Make Array"]
  art["🦾 Articulation Controller"]

  tick == "Tick → Exec In" ==> sub
  tick == "Tick → Exec In" ==> art
  sub == "Exec Out → Exec In" ==> diff

  ctx -- "Context" --> sub
  sub -- "Linear Velocity" --> scale
  scale -- "Result" --> b1
  b1 -- "X → Linear Velocity" --> diff
  sub -- "Angular Velocity" --> b2
  b2 -- "Z → Angular Velocity" --> diff
  diff -- "Velocity Command" --> art

  tl -- "input0" --> arr
  tr -- "input1" --> arr
  arr -- "Array → Joint Names" --> art
```

### 3-5. 선 13개를 "세 갈래 흐름"으로 이해하기

교재 표의 선을 외우지 말고, 흐름 세 개로 묶어서 보세요. (교재 본문에는 "12개"라고 적혀 있지만 표의 줄은 **13개**입니다. 표대로 다 이으면 됩니다.)

#### 흐름 A: 실행 — 언제 일할지 (3개)

| # | 출력 → 입력 | 뜻 |
|---|---|---|
| A1 | On Playback Tick · `Tick` → ROS2 Subscribe Twist · `Exec In` | 매 프레임 "라디오 들어 봐" |
| A2 | On Playback Tick · `Tick` → Articulation Controller · `Exec In` | 매 프레임 "바퀴 돌려" |
| A3 | ROS2 Subscribe Twist · `Exec Out` → Differential Controller · `Exec In` | "메시지 왔으면 계산기 돌려" |

#### 흐름 B: 속도 값 — 얼마나 움직일지 (7개)

| # | 출력 → 입력 | 뜻 |
|---|---|---|
| B1 | ROS2 Context · `Context` → Subscribe Twist · `Context` | 어느 지역 방송을 들을지 |
| B2 | Subscribe Twist · `Linear Velocity` → Scale To/From Stage Units (입력) | 선속도를 단위 변환기로 |
| B3 | Scale · `Result` → Break 3-Vector(위) (입력) | 변환된 선속도 묶음을 뜯기 |
| B4 | Break(위) · `X` → Differential · `Linear Velocity` | 앞뒤 속도 |
| B5 | Subscribe Twist · `Angular Velocity` → Break 3-Vector(아래) (입력) | 각속도 묶음을 뜯기 |
| B6 | Break(아래) · `Z` → Differential · `Angular Velocity` | 제자리 회전 속도 |
| B7 | Differential · `Velocity Command` → Articulation · `Velocity Command` | 두 바퀴 속도 |

```
Context ──▶ Subscribe Twist                  (어느 지역 방송을 들을지)

Subscribe Twist ─Linear Velocity─▶ Scale ─Result─▶ Break(위) ─X─▶ Differential (앞뒤 속도)
Subscribe Twist ─Angular Velocity─────────────────▶ Break(아래) ─Z─▶ Differential (회전 속도)

Differential ─Velocity Command─▶ Articulation Controller (두 바퀴 속도)
```

**왜 Break 3-Vector로 나누나?** Twist 메시지의 선속도와 각속도는 각각 `(x, y, z)` 세 숫자가 한 묶음이에요. 바퀴 로봇은 그중 **선속도 x(앞뒤)**와 **각속도 z(제자리 회전)**만 씁니다. 묶음을 뜯어서 필요한 하나만 꺼내는 거예요.

```
Linear  (x=0.2, y=0, z=0)   → X만 사용 → 0.2  "앞으로 0.2 m/s"
Angular (x=0,   y=0, z=0.5) → Z만 사용 → 0.5  "왼쪽으로 0.5 rad/s"
```

#### 흐름 C: 바퀴 이름 — 어느 관절을 돌릴지 (3개)

| # | 출력 → 입력 | 뜻 |
|---|---|---|
| C1 | Constant Token(위) `"joint_wheel_left"` → Make Array · `input0` | 첫 번째 이름 |
| C2 | Constant Token(아래) `"joint_wheel_right"` → Make Array · `input1` | 두 번째 이름 |
| C3 | Make Array · `Array` → Articulation · `Joint Names` | 이름 목록 전달 |

**왜 이름이 필요한가?** 계산기가 Articulation Controller에 넘기는 건 숫자 목록 `[왼쪽 속도, 오른쪽 속도]`뿐이에요. 손 입장에서는 "이 숫자들을 어느 관절에 넣지?"를 알아야 합니다. 그래서 이름 목록을 **같은 순서**로 줍니다.

```
Velocity Command : [ 1.2 ,             1.6 ]
Joint Names      : [ joint_wheel_left , joint_wheel_right ]
                      ↑ 짝                ↑ 짝
```

> ⚠️ **Make Array에서 `+`를 눌러 `input1`을 꼭 만들어야 합니다.** 처음엔 입력이 `input0` 하나뿐이라 이름은 1개, 속도는 2개가 되어 짝이 안 맞습니다. 교재의 오류
> `shape mismatch: ... shape (1,2) ... shape (1,1)`
> 은 **"숫자는 2개인데 이름표는 1개"**라는 뜻이에요.

---

## 4. 노드 값 넣기

### Differential Controller (계산기 설정)

| 값 | 뜻 | 왜 필요한가 |
|---|---|---|
| `wheelRadius = 0.14` | 바퀴 반지름 (m) | 바퀴가 한 바퀴 돌 때 얼마나 가는지 |
| `wheelDistance = 0.413` | 두 바퀴 사이 거리 (m) | 회전할 때 양쪽 속도 차이를 얼마나 줄지 |
| `maxLinearSpeed = 2.0` | 최대 직진 속도 (m/s) | 안전 제한 |
| `maxAngularSpeed = 3.0` | 최대 회전 속도 (rad/s) | 안전 제한 |

계산기 속 공식 (v = 선속도, ω = 각속도, L = 바퀴 간격, r = 바퀴 반지름):

```
왼쪽 바퀴 각속도   ω_L = (v − ω·L/2) / r
오른쪽 바퀴 각속도 ω_R = (v + ω·L/2) / r
```

- 직진 (ω = 0): 양쪽 바퀴 속도가 같음
- 왼쪽 회전 (ω > 0): 오른쪽 바퀴가 더 빠름

예) v = 0.2 m/s, ω = 0.5 rad/s, L = 0.413 m, r = 0.14 m

```
ω_L = (0.2 − 0.5 × 0.2065) / 0.14 ≈ 0.69 rad/s
ω_R = (0.2 + 0.5 × 0.2065) / 0.14 ≈ 2.17 rad/s
```

이 그래프에서 유일하게 "물리(기구학)"가 들어간 블록입니다.

### Articulation Controller (손 설정)

| 값 | 뜻 |
|---|---|
| `targetPrim = /Nova_Carter/chassis_link` | 어느 로봇의 관절을 움직일지. 관절 묶음의 뿌리(**Articulation Root**)가 `chassis_link`에 있어서 여기를 고름 |

### Constant Token (이름표)

| 노드 | 값 |
|---|---|
| 위 | `joint_wheel_left` |
| 아래 | `joint_wheel_right` |

> ⚠️ 철자가 하나라도 틀리면 관절을 못 찾습니다. 그대로 정확히 입력하세요.

### ROS2 Subscribe Twist (귀)

| 값 | 뜻 |
|---|---|
| `topicName = cmd_vel` | 들을 주파수. 기본값 그대로 둠 |

### 저장

`File > Save As` → `~/nvidia_dli/work/day05/nova_carter_ros.usd`

폴더가 없으면 터미널에서 만듭니다.

```bash
mkdir -p ~/nvidia_dli/work/day05
```

| 조각 | 뜻 |
|---|---|
| `mkdir` | 폴더 만들기 (make directory) |
| `-p` | 중간 폴더까지 한 번에 만들기 (이미 있어도 오류 없음) |

---

## 5. 터미널 2 — 로봇 운전하기

> 먼저 Isaac Sim에서 **▶ Play**를 누르세요. 그래야 귀(Subscribe 노드)가 켜집니다.

### ① 주파수가 열렸는지 확인

```bash
source /opt/ros/jazzy/setup.bash
ros2 topic list
```

| 조각 | 뜻 |
|---|---|
| `ros2 topic list` | 지금 존재하는 토픽(주파수) 목록 보여 줘 |

출력에 `/cmd_vel`이 보이면 Isaac Sim이 그 주파수를 듣고 있다는 뜻이에요. `/parameter_events`, `/rosout`은 ROS 2가 기본으로 만드는 것이라 무시해도 됩니다.

### ② 손으로 명령 하나 보내기

```bash
ros2 topic pub /cmd_vel geometry_msgs/Twist "{'linear': {'x': 0.2, 'y': 0.0, 'z': 0.0}, 'angular': {'x': 0.0, 'y': 0.0, 'z': 0.0}}"
```

| 조각 | 뜻 |
|---|---|
| `ros2 topic pub` | 토픽에 메시지를 방송해라 (pub = publish) |
| `/cmd_vel` | 어느 주파수로? |
| `geometry_msgs/Twist` | 어떤 형식으로? (`geometry_msgs` 패키지의 `Twist` 양식) |
| `"{ ... }"` | 방송 내용 |

내용 부분만 펼치면:

```
{
  'linear':  {'x': 0.2, 'y': 0.0, 'z': 0.0},   ← 앞으로 0.2 m/s
  'angular': {'x': 0.0, 'y': 0.0, 'z': 0.0}    ← 회전 없음
}
```

- `{ }` = 묶음, `'이름': 값` = 이름표 붙은 값
- 바깥 `" "` = "이 전체가 한 덩어리"라고 터미널에 알려 주는 표시
- 이 명령은 멈출 때까지 계속 방송합니다 (기본 1초에 1번).

### ③ 멈추기 — 주의할 점

`Ctrl + C`로 방송을 꺼도 **로봇은 계속 갑니다.** 귀가 마지막으로 들은 명령을 기억하고 있기 때문이에요. 그래서 "속도 0"을 한 번 보내야 멈춥니다.

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/Twist "{'linear': {'x': 0.0, 'y': 0.0, 'z': 0.0}, 'angular': {'x': 0.0, 'y': 0.0, 'z': 0.0}}"
```

| 조각 | 뜻 |
|---|---|
| `--once` | 딱 한 번만 보내고 끝내라 |

### ④ 키보드로 운전

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

- 형식: `ros2 run [패키지 이름] [프로그램 이름]` — 두 이름이 우연히 같을 뿐입니다.
- ②번 `pub` 명령을 키를 누를 때마다 자동으로 만들어 보내는 **리모컨**이에요.
- 없다고 나오면 설치합니다.

```bash
sudo apt install ros-jazzy-teleop-twist-keyboard
```

| 조각 | 뜻 |
|---|---|
| `sudo` | 관리자 권한으로 |
| `apt install` | 프로그램 설치 |

| 키 | 동작 |
|---|---|
| `i` / `,` | 앞 / 뒤 |
| `j` / `l` | 제자리 왼쪽 / 오른쪽 회전 |
| `u` / `o` | 앞으로 가면서 왼쪽 / 오른쪽 |
| `k` | 멈춤 |
| `q` / `z` | 속도 10% 올리기 / 내리기 |

> ⚠️ 키를 누를 때는 **이 터미널 창을 클릭해 둔 상태**여야 합니다. Isaac Sim 창이 선택돼 있으면 안 됩니다.

### (덤) 방송 내용 엿듣기

```bash
ros2 topic echo /cmd_vel     # /cmd_vel로 오가는 메시지를 화면에 출력
ros2 topic info /cmd_vel     # 이 토픽의 형식, 발행자·구독자 수
```

teleop로 키를 누르면서 `echo`를 보면 `linear.x`, `angular.z` 값이 바뀌는 걸 직접 볼 수 있어요. `info`의 Subscription count가 1 이상이면 Isaac Sim이 듣고 있다는 뜻입니다.

---

## 6. 전체 흐름 한 장 요약

```
[터미널 2]                         [Isaac Sim]
키 'i' 누름
  ↓
teleop가 Twist 방송          ──/cmd_vel──▶  👂 Subscribe Twist (Tick 신호에 맞춰 들음)
  linear.x = 0.5                              ↓ ✂️ x, z만 꺼냄
                                             🧮 Differential: 왼쪽·오른쪽 바퀴 속도 계산
                                              ↓
                                             🦾 Articulation: [left, right] 관절에 속도 넣기
                                              ↓
                                             🚗 Nova Carter 앞으로!
```

```mermaid
sequenceDiagram
  participant K as 터미널 2 (teleop)
  participant R as ROS 2 (/cmd_vel)
  participant S as Subscribe Twist
  participant D as Differential Controller
  participant A as Articulation Controller
  K->>R: Twist 발행 (linear.x, angular.z)
  loop 매 프레임 (On Playback Tick)
    R->>S: 최신 메시지 수신
    S->>D: Exec Out + 선속도 x, 각속도 z
    D->>A: Velocity Command [왼쪽, 오른쪽]
    A->>A: joint_wheel_left/right 회전
  end
```

---

## 7. 안 움직일 때 확인 순서

| # | 확인할 것 | 해결 |
|---|---|---|
| 1 | Isaac Sim에서 **Play**를 눌렀나? | Stop 상태에선 구독 노드가 꺼져 있음 |
| 2 | 두 터미널 모두 `source` 했나? `echo $ROS_DOMAIN_ID` 번호가 같나? | 다르면 서로 못 들음 |
| 3 | `ros2 topic list`에 `/cmd_vel`이 보이나? | 안 보이면 Play 상태와 `topicName` 확인 |
| 4 | Console에 `shape mismatch` 오류가 있나? | Make Array의 `input1`이 빠짐 → `+`로 추가 |
| 5 | 실행선 3개(Tick → Subscribe, Tick → Articulation, Subscribe Exec Out → Differential)가 다 이어졌나? | 실행선이 없으면 블록이 일을 안 함 |
| 6 | 관절 이름 철자와 `targetPrim` 경로가 맞나? | `joint_wheel_left`, `joint_wheel_right`, `/Nova_Carter/chassis_link` |
| 7 | `Ctrl+C` 후에도 계속 가나? | 정상. 속도 0을 `--once`로 보내거나 teleop에서 `k` |

---

## 8. 부록 — `jazzy`는 왜 쓰나?

```bash
source /opt/ros/jazzy/setup.bash
```

### `jazzy`는 ROS 2의 버전 이름

안드로이드 옛 버전에 "Oreo", "Pie" 같은 이름이 붙었던 것처럼, ROS 2도 버전마다 **거북이 이름**을 붙입니다. 알파벳 순서로 나와요.

| 이름 | 출시 | 짝이 되는 Ubuntu |
|---|---|---|
| Humble | 2022 | Ubuntu 22.04 |
| Jazzy | 2024 | Ubuntu 24.04 |

이 과정은 **Isaac Sim 5.1 · ROS 2 Jazzy · Ubuntu 24.04** 기준이라 Jazzy를 씁니다. NVIDIA 공식 과정 문서는 Humble 기준이라 `humble`로 적혀 있을 수 있어요. 그대로 따라 하지 말고 내 컴퓨터의 버전으로 바꿔서 쓰세요.

### 경로 풀어 보기

```
/opt/ros/jazzy/setup.bash
 │    │    │       └ 설정 파일
 │    │    └ Jazzy 버전 폴더
 │    └ ROS 폴더
 └ 추가 프로그램이 설치되는 곳
```

즉 "Jazzy 버전 ROS 2가 설치된 폴더의 설정 파일을 불러와라"라는 뜻입니다.

### 왜 버전 이름까지 써야 하나

한 컴퓨터에 여러 버전이 깔려 있을 수 있어서, 어느 버전을 쓸지 콕 집어 알려 주는 거예요. 설치되지 않은 버전 이름을 쓰면 `No such file or directory`(그런 파일 없음) 오류가 납니다.

내 컴퓨터에 어떤 버전이 있는지 확인:

```bash
ls /opt/ros        # ls = 폴더 안의 목록 보기
```

`jazzy`가 나오면 맞게 쓰고 있는 거예요. 같은 이유로 패키지를 설치할 때도 이름에 버전이 들어갑니다. 예: `ros-jazzy-teleop-twist-keyboard`

### 매번 `source`하기 귀찮다면

```bash
echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
```

`~/.bashrc`는 새 터미널을 열 때마다 자동으로 실행되는 설정 파일이에요. `>>`는 파일 끝에 한 줄 덧붙이기입니다. 한 번만 하면 이후 새 터미널에서는 자동으로 적용됩니다.

---

## 관련 노트

- [이동 로봇 기구학 (차동 구동)](../02_Robotics-Core/Kinematics/05_Mobile-Robot-Kinematics.md) — Differential Controller 공식의 이론
- [AMR 센서](../02_Robotics-Core/Perception/AMR-Sensors.md)

---
## 관련 개념 노트
- 이 실습이 왜 **SIL**인지: [04_Simulation-and-Data/SIL-HIL/02_SIL.md](../04_Simulation-and-Data/SIL-HIL/02_SIL.md)
- 내가 만든 노드로 같은 로봇 운전하기, HIL(두 PC): [04_Simulation-and-Data/SIL-HIL/90_Isaac-SIL-HIL.md](../04_Simulation-and-Data/SIL-HIL/90_Isaac-SIL-HIL.md)
- ROS 2 기초: [05_Tools-and-Platforms/ROS2/01_ROS2-Basics.md](../05_Tools-and-Platforms/ROS2/01_ROS2-Basics.md)
