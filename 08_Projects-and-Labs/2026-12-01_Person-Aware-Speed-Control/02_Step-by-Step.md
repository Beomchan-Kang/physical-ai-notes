---
title: 따라 하기 — 사람 보면 느려지고 멈추는 로봇
aliases: [mask_counter 실행, speed_controller 실행, speed_hint 확인, rqt_plot person_ratio, fake_robot_world]
category: 08_Projects-and-Labs
level: 입문
status: growing
updated: 2026-12-01
---

# 따라 하기 — 사람 보면 느려지고 멈추는 로봇

> 터미널 표시: **🖥️ 호스트** (`leo@LEO-PC:~$`) · **🐳 컨테이너** (`isaac-ros activate` 후 `admin@LEO-PC:...$`) · **🎮 Isaac Sim** (마우스 조작)
> 코드 상자 하나 = 명령 하나. 상자 하나씩 복사 → 붙여 넣기 → Enter. 처음이면 [01_Terminal-Basics.md](01_Terminal-Basics.md) 부터.

## 0. 전체 순서 한눈에

| 단계 | 어디서 | 할 일 | 끝났다는 표시 |
|---|---|---|---|
| 1 | 🖥️ 호스트 | 파이썬 파일 2개 준비 | `python3 -m py_compile ...` → `OK` |
| 2 | 🎮 Isaac Sim | 장면 열고 **Play** | 로봇·Worker가 보임 |
| 3 | 🐳 터미널 2 | UNet launch | 마스크가 15~20 Hz 로 나옴 |
| 4 | 🐳 터미널 3 | `mask_counter.py` → **과제 확인** | Worker를 앞으로 옮기면 `GO -> SLOW` |
| 5 | 🐳 터미널 5 | (선택) 거리별 비율 재고 `stop_ratio` 정하기 | 표 채우기 |
| 6 | 🐳 터미널 4 | `speed_controller.py` 연습 모드 → 실제 주행 | 출발 → 감속 → 정지 |
| 7 | 전부 | 끄기 (순서 중요) | 로봇 정지 |

---

## 1단계. 파이썬 파일 준비 (처음 한 번)

필요한 파일: [code/mask_counter.py](code/mask_counter.py), [code/speed_controller.py](code/speed_controller.py)
→ 컨테이너의 `/workspaces/isaac_ros-dev/` 에 있어야 합니다 (= 호스트의 `~/nvidia_dli/isaac_ros-dev/`).

방법은 셋 중 하나 ([01](01_Terminal-Basics.md) 5절 자세히):

**방법 A — 이 저장소에서 복사** (🖥️ 호스트)
```bash
cp ~/physical-ai-notes/08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/code/*.py ~/nvidia_dli/isaac_ros-dev/
```
> 기존 `mask_counter.py` 가 덮어써집니다. 남겨 두려면 먼저 `cp ~/nvidia_dli/isaac_ros-dev/mask_counter.py ~/nvidia_dli/isaac_ros-dev/mask_counter.py.bak`

**방법 B — VS Code로 직접 만들기** (🖥️ 호스트): `code ~/nvidia_dli/isaac_ros-dev` → 새 파일 → 붙여 넣기 → Ctrl+S

**방법 C — 터미널 1의 Claude에게 부탁**

**확인** (🐳 컨테이너 아무 터미널)
```bash
cd /workspaces/isaac_ros-dev && python3 -m py_compile mask_counter.py speed_controller.py && echo OK
```

---

## 2단계. 🎮 Isaac Sim — 장면 열고 Play

1. 6-4에서 쓴 장면(Nova Carter + Worker)을 엽니다.
2. **Play** ▶ 를 누릅니다. (Play 중이어야 카메라 영상과 `/clock` 이 나옵니다)
3. Worker는 처음에 로봇 앞 **4 m 쯤, 정면 길 위**에 둡니다.
   - 마우스로 끌어서 옮기거나,
   - 매번 같은 자리에 두고 싶으면 [code/place_worker.py](code/place_worker.py) 를 **Window > Script Editor** 에 붙여 넣고 Run (파일 안 설명대로 `WORKER` 경로만 내 장면에 맞게 바꿈)

---

## 3단계. 🐳 터미널 2 — UNet (분할 모델) 띄우기

```bash
isaac-ros activate
```
```bash
ros2 launch isaac_ros_unet isaac_ros_unet_tensor_rt_isaac_sim.launch.py engine_file_path:=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/deployable_quantized_vanilla_unet_onnx_v2.0/1/model.plan input_binding_names:=['input_1:0']
```
| 부분 | 뜻 |
|---|---|
| `isaac_ros_unet_tensor_rt_isaac_sim.launch.py` | Isaac Sim 카메라(`/front_stereo_camera/left/image_rect_color`, 1920×1200)를 받도록 미리 맞춰진 launch |
| `engine_file_path:=...vanilla.../model.plan` | 어떤 모델 엔진을 쓸지 (vanilla) |
| `input_binding_names:=['input_1:0']` | 그 모델의 입력 이름 |

- 이 터미널은 **켜 둔 채로** 둡니다. 로그가 계속 올라가도 정상.
- 처음엔 엔진을 읽느라 수십 초 걸릴 수 있습니다.

**잘 되는지 확인** — 새 터미널(터미널 5)에서 🐳
```bash
isaac-ros activate
```
```bash
ros2 topic hz /unet/raw_segmentation_mask
```
- `average rate: 18.xxx` 처럼 숫자가 나오면 정상 → **Ctrl+C** 로 끔
- 아무것도 안 나오면: Isaac Sim이 Play 상태인지, 터미널 2에 빨간 ERROR 가 없는지 확인

로봇이 `/cmd_vel` 을 받을 준비가 됐는지도 확인:
```bash
ros2 topic info /cmd_vel
```
- `Subscription count: 1` 이상 → 로봇(OmniGraph의 ROS2 Subscribe Twist)이 듣고 있음
- `0` → 5일차 Action Graph가 이 장면에 없거나 토픽 이름이 다름. 이 상태면 힌트는 바뀌어도 로봇은 안 움직입니다

---

## 4단계. 🐳 터미널 3 — mask_counter (★ 교재 과제)

```bash
isaac-ros activate
```
```bash
python3 /workspaces/isaac_ros-dev/mask_counter.py --ros-args -p use_sim_time:=true
```
| 부분 | 뜻 |
|---|---|
| `python3 파일` | 파이썬으로 그 파일 실행 |
| `--ros-args -p 이름:=값` | ROS 파라미터 넘기기 |
| `use_sim_time:=true` | Isaac Sim의 시계(`/clock`)를 따름 → 지연(delay) 값이 맞게 나옴 |

**정상 출력**
```
[INFO] [mask_counter]: listening on /unet/raw_segmentation_mask: slow>5% stop>15% hyst=1% up=2 down=10 roi_x=(0.0, 1.0) roi_y=(0.0, 1.0)
[WARN] [mask_counter]: speed_hint: None -> GO (person=1.6%)
[INFO] [mask_counter]: 960x544 classes=[0, 1] person=1.6%  hint=GO  delay=67 ms  rate=18.2 Hz
```
| 값 | 뜻 |
|---|---|
| `classes=[0, 1]` | 배경(0)과 사람(1)이 보임. 사람이 화면에 없으면 `[0]` |
| `person=1.6%` | 화면에서 사람 픽셀 비율 |
| `hint=GO` | 지금 내보내는 힌트 |
| `delay=67 ms` | 카메라가 찍은 뒤 여기 도착까지 (시뮬레이션 시간 기준) |
| `rate=18.2 Hz` | 1초에 마스크 몇 장 |

**🎮 과제 확인:** Isaac Sim에서 Worker를 로봇 쪽으로 끌어오면
```
[WARN] [mask_counter]: speed_hint: GO -> SLOW (person=5.3%)
```
→ **이게 보이면 교재 과제 완료.** 더 가까이 두면 `SLOW -> STOP`.

**교재 조건 그대로(5 % 넘으면 SLOW, 아니면 GO)만 보고 싶을 때** — Ctrl+C 로 끄고:
```bash
python3 /workspaces/isaac_ros-dev/mask_counter.py --ros-args -p use_sim_time:=true -p stop_ratio:=1.0 -p hysteresis:=0.0 -p up_frames:=1 -p down_frames:=1
```
(`stop_ratio:=1.0` = 100 % 넘어야 STOP → 사실상 STOP 끔. 나머지는 깜빡임 방지를 끔)

**힌트 토픽 직접 보기** — 🐳 터미널 5
```bash
ros2 topic echo /speed_hint
```
```
data: SLOW
---
```

---

## 5단계. (선택) 🐳 터미널 5 — 멈출 거리 정하기

로봇이 몇 m 앞에서 멈출지는 `stop_ratio` 가 정합니다. 장면(카메라 높이·화각, Worker 크기)마다 다르므로 **직접 잽니다.**

숫자로 보기:
```bash
ros2 topic echo /person_ratio
```
그래프로 보기 (처음 한 번 설치):
```bash
sudo apt update && sudo apt install -y ros-${ROS_DISTRO}-rqt-plot
```
```bash
ros2 run rqt_plot rqt_plot --force-discover /person_ratio/data
```
> `--force-discover` 가 없으면 설치 직후 `found no plugin matching "rqt_plot.plot.Plot"` 오류가 납니다 ([05](05_Troubleshooting.md)).
> 컨테이너를 새로 만들면 apt 로 설치한 것이 사라져서 다시 설치해야 할 수 있습니다.

**🎮 재는 법:** 로봇은 세워 둔 채로 Worker를 4 m, 3 m, 2 m, 1.5 m, 1 m 에 차례로 두고 비율을 적습니다.

| 거리 | person % |
|---|---|
| 4 m | |
| 3 m | |
| 2 m | |
| 1.5 m | |
| 1 m | |

**정하는 법:** "1.5 m에서 멈추고 싶다" → 1.5 m에서 나온 값(예: 9 %)을 `stop_ratio` 로. 🐳 터미널 3을 Ctrl+C 로 끄고:
```bash
python3 /workspaces/isaac_ros-dev/mask_counter.py --ros-args -p use_sim_time:=true -p stop_ratio:=0.09
```
- `stop_ratio` 를 **낮추면 더 멀리서**, **높이면 더 가까이 가서** 멈춥니다.
- `slow_ratio` 도 같은 방법으로 (예: 3 m에서 줄이기 시작).
- 옆 통로의 사람은 무시하려면 `-p roi_x_min:=0.25 -p roi_x_max:=0.75` 추가 (화면 가운데 절반만 셈).

---

## 6단계. 🐳 터미널 4 — speed_controller (자동 주행)

```bash
isaac-ros activate
```

**6-1. 연습 모드 — 로봇은 안 움직이고 로그만**
```bash
python3 /workspaces/isaac_ros-dev/speed_controller.py --ros-args -p use_sim_time:=true -p enabled:=false
```
정상 출력:
```
[INFO] [speed_controller]: /cmd_vel: GO=0.5 SLOW=0.2 m/s, accel=0.3 decel=0.6 brake=1.5 m/s², timeout=1.0 s, enabled=False
[WARN] [speed_controller]: None -> GO: target=0.50 m/s (now 0.02)
[INFO] [speed_controller]: hint=GO v=0.50 m/s
```
- 터미널 3을 아직 안 켰다면 `None -> TIMEOUT` → 정상 (힌트가 없으면 멈춤)
- 🎮 Worker를 옮겨서 `GO -> SLOW -> STOP` 로그가 바뀌는지 확인 → 확인되면 **Ctrl+C**

**6-2. 실제 주행**
1. 🎮 Worker를 로봇 정면 4 m 쯤 길 위에 둡니다.
2. 🐳 터미널 4:
```bash
python3 /workspaces/isaac_ros-dev/speed_controller.py --ros-args -p use_sim_time:=true
```
3. 🎮 지켜보기: **0.5 m/s 출발 → 가까워지면 0.2 m/s → 더 가까워지면 정지**
4. 🎮 Worker를 옆으로 치우기 → 약 0.5 초 뒤 다시 출발

**급하게 멈추기**
- 가장 확실한 방법: 🎮 Isaac Sim **Stop** ■
- 또는 🐳 아무 컨테이너 터미널에서:
```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{}"
```
(`"{}"` = 모든 값 0 → 정지 명령 한 번. 단, 터미널 4가 켜져 있으면 곧바로 다시 덮어씀 → 터미널 4를 먼저 Ctrl+C)

**속도 바꿔 보기** (터미널 4를 Ctrl+C 후)
```bash
python3 /workspaces/isaac_ros-dev/speed_controller.py --ros-args -p use_sim_time:=true -p go_speed:=0.3 -p slow_speed:=0.1
```

### 시험해 볼 경우

| 경우 | 🎮 하는 것 | 기대 결과 |
|---|---|---|
| 기본 | Worker 정면 4 m | 출발 → 감속 → 정지 |
| 비키기 | 정지 후 Worker를 옆으로 | 약 0.5 초 뒤 출발 |
| 옆 사람 | Worker를 길 옆 1~2 m 에 | ROI 없으면 멈출 수 있음 / ROI 0.25~0.75 면 그냥 지나감 |
| 판단 노드 고장 | 🐳 터미널 3을 Ctrl+C | 터미널 4에 `GO -> TIMEOUT`, 1 초 뒤 정지 |
| 운전 노드 끄기 | 🐳 터미널 4를 Ctrl+C | `stopped: sent zero /cmd_vel` 후 정지 |

---

## 7단계. 끄는 순서

| 순서 | 어디 | 하는 것 | 이유 |
|---|---|---|---|
| 1 | 🐳 터미널 4 | **Ctrl+C** | 정지 명령을 보내고 끝남 → 로봇 멈춤 |
| 2 | 🐳 터미널 3 | Ctrl+C | |
| 3 | 🐳 터미널 2 | Ctrl+C | UNet 끄기 |
| 4 | 🎮 Isaac Sim | Stop | |

> ⚠️ 터미널 4를 **창 X 버튼으로 닫으면** 정지 명령이 못 나가서, Isaac Sim이 마지막 속도로 로봇을 계속 몰 수 있습니다. 항상 **Ctrl+C**.
> 강제로 끈 뒤 `ros2 node list` 에 같은 이름이 둘씩 보이면 → [05](05_Troubleshooting.md) "노드 이름이 둘씩".

---

## 부록 A. GPU · Isaac Sim 없이 연습하기 (fake_robot_world)

[code/fake_robot_world.py](code/fake_robot_world.py) 는 로봇·사람·카메라를 흉내 내는 가짜 세계입니다.
`/cmd_vel` 을 받아 로봇을 움직이고, 거리에 맞게 커지는 사람 모양 마스크를 `/unet/raw_segmentation_mask` 로 내보냅니다.
**Isaac Sim과 UNet은 꺼 둔 상태**에서 합니다 (같은 토픽을 둘이 내보내면 섞임).

🖥️ 호스트에서 파일 복사:
```bash
cp ~/physical-ai-notes/08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/code/fake_robot_world.py ~/nvidia_dli/isaac_ros-dev/
```

🐳 터미널 2 (가짜 세계):
```bash
python3 /workspaces/isaac_ros-dev/fake_robot_world.py
```
🐳 터미널 3:
```bash
python3 /workspaces/isaac_ros-dev/mask_counter.py
```
🐳 터미널 4:
```bash
python3 /workspaces/isaac_ros-dev/speed_controller.py
```
> 여기서는 `use_sim_time` 을 **붙이지 않습니다** (가짜 세계는 `/clock` 을 안 내보냄. 붙이면 시계가 멈춰서 아무것도 안 됨).

터미널 2에 1초마다 이런 줄이 나옵니다:
```
t= 8.0s gap= 2.54 m ratio= 4.1% hint=GO    v=0.50 m/s
t= 9.0s gap= 2.10 m ratio= 5.8% hint=SLOW  v=0.26 m/s
t=15.0s gap= 1.04 m ratio=15.7% hint=STOP  v=0.00 m/s
t=17.5s person steps aside (gap was 1.04 m)
t=19.0s gap= 0.92 m ratio= 0.0% hint=GO    v=0.25 m/s
```
다시 처음부터 하려면 세 터미널 모두 Ctrl+C 후 다시 실행.

**Isaac ROS 컨테이너도 없을 때** (🖥️ 호스트, Docker만 있으면 됨): 공식 ROS 2 이미지로 세 노드를 한 번에 돌립니다.
```bash
cd ~/physical-ai-notes/08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/code
```
```bash
docker run --rm -it --network host -v $PWD:/c:ro -w /c ros:jazzy-ros-core bash -c "apt-get update -qq && apt-get install -y -qq python3-numpy >/dev/null; python3 fake_robot_world.py & python3 mask_counter.py > /dev/null 2>&1 & sleep 1; python3 speed_controller.py > /dev/null 2>&1 & wait"
```
(가짜 세계의 출력만 보입니다. 끝내려면 Ctrl+C)

## 부록 B. shuffleseg 모델로 같은 실험

3단계의 launch 명령만 바꿉니다. 자세한 비교 방법과 이론은 → [08_Model-Comparison-vanilla-vs-shuffleseg.md](../../05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/08_Model-Comparison-vanilla-vs-shuffleseg.md)

🐳 터미널 2 (vanilla launch 를 Ctrl+C 로 끈 뒤):
```bash
ros2 launch isaac_ros_unet isaac_ros_unet_tensor_rt_isaac_sim.launch.py engine_file_path:=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/optimized_deployable_shuffleseg_unet_amr_v1.0/1/model.plan input_binding_names:=['input_2'] use_planar_input:=False
```
> 모델이 바뀌면 같은 거리에서도 person % 가 조금 달라집니다 → 5단계 표를 모델별로 다시 재고 `stop_ratio` 를 맞춥니다.
