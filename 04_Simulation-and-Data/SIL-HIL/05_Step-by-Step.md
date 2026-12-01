---
title: 처음부터 끝까지 따라 하기 (SIL → Isaac Sim → HIL)
aliases: [SIL 실습 순서, HIL 실습 순서, 따라하기]
category: 04_Simulation-and-Data/SIL-HIL
level: 입문
status: growing
updated: 2026-11-30
---

# 처음부터 끝까지 따라 하기

> 각 단계마다 **① 무엇을 하나 → ② 명령 → ③ 화면에 이렇게 나오면 성공 → ④ 이 단계가 의미하는 것** 순서로 적었다.
> 환경: Ubuntu 24.04 · ROS 2 Jazzy · (Isaac Sim 5.1 / 6.x). 명령은 한 줄씩 복사해서 실행한다.

![architecture](images/sil_00_architecture.png)

---

## 단계 0. 준비 (처음 한 번)
**① 무엇을**: 노트 저장소를 받고, ROS 2가 설치됐는지 확인한다.
**② 명령**
```bash
cd ~
git clone https://github.com/Beomchan-Kang/physical-ai-notes.git
```
```bash
cd ~/physical-ai-notes && ./tools/setup_linux.sh
```
```bash
source /opt/ros/jazzy/setup.bash && ros2 --help | head -3
```
**③ 성공 화면**: `usage: ros2 [-h] ...`가 보인다. `ros2: command not found`가 나오면 ROS 2부터 설치한다 → [[01_ROS2-Basics]] 5절
**④ 의미**: `source`는 "이 터미널에서 ROS 2 명령을 쓰겠다"는 준비다. **새 터미널을 열 때마다** 필요하다 (`~/.bashrc`에 넣어 두면 자동).

---

## 단계 1. ROS 없이 SIL의 생각을 체험하기
**① 무엇을**: 같은 주행 소프트웨어 두 버전을 가상 조건 4가지에서 시험한다.
**② 명령**
```bash
cd ~/physical-ai-notes && .venv/bin/python 04_Simulation-and-Data/SIL-HIL/code/sil_offline_demo.py
```
**③ 성공 화면**
```
timed ['26.1', '26.1', '26.1', '26.1', '26.1', '26.1', '26.1']
feedback ['5.3', '5.3', '5.7', '4.6', '4.8', '2.2', '33.6']
saved: /home/<you>/physical-ai-notes/04_Simulation-and-Data/SIL-HIL/images
```
`images/sil_01_square_conditions.png`, `sil_02_delay_sweep.png`가 새로 그려진다.
**④ 의미**: 실제 로봇 없이 "시간만 재는 버전은 미끄러운 바닥에서 실패한다", "피드백 버전도 지연이 800 ms면 망가진다"를 알아냈다. **이것이 SIL로 얻는 정보다.**
**해 볼 것**: `sil_offline_demo.py`의 `cases`에 `("slip 30%", {"slip": 0.3})`을 추가하고 다시 실행해 보자.

---

## 단계 2. ROS 2 노드로 SIL (가짜 로봇)
**① 무엇을**: 진짜 ROS 2 노드 두 개를 띄운다. 하나는 **시험받는 소프트웨어**, 하나는 **가짜 로봇**이다.
**② 명령 (터미널 3개)**
```bash
# 터미널 1 — 가짜 로봇
source /opt/ros/jazzy/setup.bash && cd ~/physical-ai-notes/04_Simulation-and-Data/SIL-HIL/code && python3 fake_robot_sim.py
```
```bash
# 터미널 2 — 시험받는 소프트웨어
source /opt/ros/jazzy/setup.bash && cd ~/physical-ai-notes/04_Simulation-and-Data/SIL-HIL/code && python3 square_driver.py
```
```bash
# 터미널 3 — 관찰
source /opt/ros/jazzy/setup.bash && ros2 topic echo /cmd_vel
```
**③ 성공 화면**
- 터미널 1: `[INFO] [...] [fake_robot_sim]: fake robot ready: 50.0 Hz, noise=0.0 m, delay=0 steps`
- 터미널 2: `square_driver started: waiting for /odom ...` → 약 28초 뒤 `square finished at x=-0.05, y=0.04`
- 터미널 3: `linear: x: 0.3` (직진 중) ↔ `angular: z: 0.6` (회전 중)이 번갈아 나온다
**④ 의미**: 두 프로그램은 서로의 코드를 모른다. **`/cmd_vel`과 `/odom`이라는 약속**만으로 함께 동작했다.
**해 볼 것** (터미널 1을 Ctrl+C로 끄고 옵션을 바꿔 다시 실행):
```bash
python3 fake_robot_sim.py --ros-args -p cmd_delay_steps:=40     # 800 ms 지연 → 정사각형이 망가지는지
```
```bash
python3 square_driver.py --ros-args -p mode:=timed              # 약한 버전
```
그래프로 보기: `rqt_graph` → `/square_driver → /cmd_vel → /fake_robot_sim`, `/fake_robot_sim → /odom → /square_driver` 화살표가 보인다.

---

## 단계 3. Isaac Sim으로 SIL (키보드 운전)
**① 무엇을**: 가짜 로봇 대신 Isaac Sim의 Nova Carter를 키보드로 운전한다.
**② 명령**
1. Isaac Sim 실행 → Nova Carter + ROS 2 OmniGraph 장면 열기 → ▶ Play (자세한 화면 순서: [08_Projects-and-Labs 실습 노트](../../08_Projects-and-Labs/2026-11-30_Nova-Carter-OmniGraph-ROS2.md))
2. 새 터미널:
```bash
source /opt/ros/jazzy/setup.bash && ros2 topic info /cmd_vel
```
```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```
**③ 성공 화면**: `ros2 topic info`에 `Subscription count: 1` (Isaac Sim이 듣고 있음). teleop 창에서 `i`를 누르면 Nova Carter가 앞으로 간다.
**④ 의미**: 같은 teleop 명령을 **실제 Nova Carter**에도 그대로 쓸 수 있다. 소프트웨어는 그대로 두고 로봇만 가상으로 바꿨다 = SIL.

---

## 단계 4. Isaac Sim + 내가 만든 노드 (코드 수정 없이 교체)
**① 무엇을**: 단계 2의 `square_driver.py`를 Isaac Sim 로봇에 연결한다.
**② 명령**
```bash
ros2 topic list | grep -i odom
```
→ 예: `/chassis/odom` (장면에 Odometry 발행 노드가 있어야 한다. 없으면 [[90_Isaac-SIL-HIL]] 2절의 `Isaac Compute Odometry` + `ROS2 Publish Odometry` 추가)
```bash
cd ~/physical-ai-notes/04_Simulation-and-Data/SIL-HIL/code && python3 square_driver.py --ros-args -r /odom:=/chassis/odom -p use_sim_time:=true
```
**③ 성공 화면**: Nova Carter가 1 m 정사각형을 그리고 `square finished at ...`
**④ 의미**: `-r`(리매핑) 옵션 하나로 상대를 바꿨다. 이제 결과(오차)를 단계 2의 가짜 로봇과 비교한다. 차이 = **물리 엔진(관성, 마찰, 바퀴 미끄러짐)이 더해진 효과**다.

---

## 단계 5. HIL 흉내: PC 두 대 (또는 한 PC의 터미널 두 개로 먼저)
**① 무엇을**: 시뮬레이터 PC와 "로봇 컴퓨터" PC를 ROS 2로 잇고, 통신 지연을 잰다.
**② 명령**
```bash
# 두 PC 모두 같은 채널 번호
export ROS_DOMAIN_ID=7
```
```bash
# 로봇 컴퓨터 역할 PC (PC B)
source /opt/ros/jazzy/setup.bash && cd ~/physical-ai-notes/04_Simulation-and-Data/SIL-HIL/code && python3 latency_probe.py pong
```
```bash
# 시뮬레이터 PC (PC A): 작은 메시지 → 영상 1장 크기 순서로
python3 latency_probe.py ping
```
```bash
python3 latency_probe.py ping --ros-args -p payload_kb:=900
```
**③ 성공 화면** — 아래는 이 저장소에서 **실제로 잰 값**이다 (2026-12-01, 같은 PC 안의 Docker 컨테이너 두 개, ROS 2 Jazzy). 내 PC·네트워크에서는 숫자가 다르니 직접 재서 기록한다.
```
received 50/50 | RTT ms: mean 1.37, median 1.36, p95 1.53, max 1.70 | one-way ~ 0.68 ms      ← 1 KB
received 50/50 | RTT ms: mean 22.66, median 26.07, p95 26.82, max 28.66 | one-way ~ 13.03 ms  ← 900 KB
```
> Docker로 같은 실험을 하는 방법: [Docker/90_Docker-for-Robotics.md](../../05_Tools-and-Platforms/Docker/90_Docker-for-Robotics.md) 4절

**④ 의미**: 작은 메시지는 1 ms 남짓이지만, **영상 한 장 크기(900 KB)는 같은 PC 안에서도 왕복 26 ms**가 걸렸다. 네트워크를 건너 Jetson으로 보내면 더 커진다. 이 숫자를 단계 1의 "지연을 견디는 정도"와 비교하면 HIL에서 문제가 될지 미리 알 수 있다.
**해 볼 것**: 유선 대신 Wi-Fi로 바꿔 같은 시험 → p95와 max가 어떻게 변하나?

---

## 단계 6. 기록하기 (실험 노트)
`08_Projects-and-Labs/YYYY-MM-DD_SIL-HIL-test.md`로 남긴다.
```markdown
## 조건
- PC: (CPU/GPU), 네트워크: 유선 1 Gbps, ROS_DOMAIN_ID=7
## 결과
| 시험 | 결과 |
|---|---|
| 단계 2 기본 | 끝 오차 5.5 cm |
| 단계 2 지연 800 ms | 끝 오차 ?? cm |
| 단계 4 Isaac Sim | 끝 오차 ?? cm |
| 단계 5 RTT (1 KB / 900 KB) | median ?? / ?? ms, p95 ?? / ?? ms |
## 배운 점
- ...
```

## 다음
- 막히면: [[06_FAQ]]
- 코드가 궁금하면: [[04_Code-Explained]]
