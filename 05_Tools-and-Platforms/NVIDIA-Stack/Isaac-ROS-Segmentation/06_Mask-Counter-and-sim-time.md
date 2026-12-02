---
title: "[확장] 마스크 세기 노드 · sim time과 지연"
aliases: [mask_counter, raw_segmentation_mask, sim time 지연, rosbag --clock, speed_hint]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation
level: 입문~중급
status: growing
source:
  - 개인 학습자료 6-5 마스크 세기 노드·sim time과 지연·정리 (PinkLAB)
  - 이 저장소의 code/mask_counter.py, fake_mask_publisher.py (ROS 2 Jazzy 컨테이너에서 실행 확인)
updated: 2026-12-01
---

# [확장] 마스크 세기 노드 · sim time과 지연

## 1. 왜 내 노드가 필요한가
`rqt_image_view`로 **눈으로 보는 것**을 넘어, 분할 결과를 **숫자로** 만들어야 로봇이 판단할 수 있다.
> 예: "앞에 사람이 많이 보이면 천천히 가라" → 사람 픽셀 비율 계산 → `SLOW`/`GO`

```
 /unet/raw_segmentation_mask ──▶ [mask_counter.py] ──▶ /speed_hint ("SLOW" / "GO")
   (960×544, 값 0/1)              사람 비율, Hz, 지연 계산          → 주행 노드가 속도를 줄이는 데 사용
```
- **`raw`를 쓰는 이유**: `colored_...`는 사람이 보기 좋게 색칠한 RGB 이미지라 계산하기 불편하다. **`raw`는 픽셀 값 = 클래스 번호**(0 배경, 1 사람)라서 바로 셀 수 있다.

## 2. 핵심 코드 5줄 (학습자료)
```python
mask = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.width)
person = np.count_nonzero(mask == 1) / mask.size                  # 클래스 1 = 사람
now = self.get_clock().now().nanoseconds                          # 지금 (노드의 시계)
stamp = msg.header.stamp.sec * 10**9 + msg.header.stamp.nanosec   # 카메라가 찍은 때
delay_ms = (now - stamp) / 1e6
```
| 줄 | 설명 | 예 |
|---|---|---|
| `np.frombuffer(msg.data, dtype=np.uint8)` | 메시지의 **바이트 덩어리**를 0~255 숫자 배열로 (복사 없이) | 960×544 = 522,240개 숫자 |
| `.reshape(msg.height, msg.width)` | 1줄로 늘어선 숫자를 **세로×가로** 2차원으로 | (544, 960) |
| `mask == 1` | 각 픽셀이 사람이면 True | True/False 배열 |
| `np.count_nonzero(...)` | True의 개수 = 사람 픽셀 수 | 8,355 |
| `/ mask.size` | 전체 픽셀 수로 나눔 = **비율** | 8,355 / 522,240 = 1.6% |
| `self.get_clock().now().nanoseconds` | 노드 시계의 지금 시각 (나노초, 10⁻⁹초) | — |
| `stamp.sec * 10**9 + stamp.nanosec` | 메시지의 촬영 시각을 나노초 하나로 합침 (초 부분 + 나머지 나노초) | — |
| `(now - stamp) / 1e6` | 차이를 **밀리초**로 (나노초 ÷ 1,000,000) | 67 ms |

## 3. 이 저장소의 확장판: [code/mask_counter.py](code/mask_counter.py)
학습자료 코드에 다음을 더했다.
| 추가 | 이유 |
|---|---|
| `msg.step`으로 자르기 | 이미지 한 줄 끝에 여백(padding)이 있으면 `reshape(height, width)`가 실패한다. `step`(한 줄 바이트 수)로 자른 뒤 `width`만큼 쓴다 |
| `encoding` 확인 (`mono8`) | 다른 형식이 오면 경고하고 건너뜀 |
| 수신 주기(Hz) 계산 | 마스크가 1초에 몇 장 오는지 (처리 속도) |
| **`/speed_hint` 발행** (`SLOW`/`GO`) | 학습자료의 "해 볼 것" 1번 (임계값 `slow_ratio`, 기본 5%) |
| 파라미터 (`mask_topic`, `person_class`, `slow_ratio`, `print_every`) | 코드 수정 없이 실행 옵션으로 바꾸기 |
| `ExternalShutdownException` 처리 | Docker·launch가 종료 신호를 보낼 때 조용히 끝내기 → [[90_Docker-for-Robotics]] |

### 실행 — 6-4 상태 (Isaac Sim Play + Isaac Sim용 launch)에서 컨테이너 터미널 하나 더
```bash
isaac-ros activate
```
```bash
python3 mask_counter.py --ros-args -p use_sim_time:=true
```
출력 예:
```
[mask_counter]: 960x544 classes=[0, 1] person=1.6% rate=18.2 Hz delay=67 ms -> GO
```
| 값 | 뜻 |
|---|---|
| `classes=[0, 1]` | 배경과 사람 두 가지만 나왔다 |
| `person=1.6%` | 화면에서 사람이 차지하는 비율 |
| `rate` | 마스크가 오는 속도. 강사 PC(Isaac Sim 장면): 약 **17~20 Hz** |
| `delay` | 카메라가 찍은 뒤 여기까지. 강사 PC: **67 ms** (시뮬레이션 시간 기준) |
| `-> GO / SLOW` | 사람 비율이 `slow_ratio`(5%)를 넘으면 SLOW |
→ Worker를 로봇 바로 앞으로 옮기면 `person`이 커지고 `SLOW`로 바뀐다. 다른 터미널에서 `ros2 topic echo /speed_hint`로 확인.

### ✅ GPU 없이 연습하기 (이 저장소에서 실제로 실행 확인)
[code/fake_mask_publisher.py](code/fake_mask_publisher.py)가 **가짜 마스크**(960×544, 사람 직사각형이 다가오며 커짐)를 `/unet/raw_segmentation_mask`로 내보낸다. Isaac ROS·GPU 없이 ROS 2 Jazzy만 있으면 된다.
```bash
python3 fake_mask_publisher.py          # 터미널 1
```
```bash
python3 mask_counter.py                 # 터미널 2 (numpy가 없으면: sudo apt install python3-numpy)
```
Docker로 한 번에 (호스트에 ROS 2가 없어도 됨):
```bash
cd ~/physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation/code
```
```bash
docker run --rm -it --network host -v $PWD:/c:ro -w /c ros:jazzy-ros-core bash -c "python3 fake_mask_publisher.py & sleep 2; python3 mask_counter.py --ros-args -p print_every:=20"
```
실제 실행 결과 (2026-12-01, `ros:jazzy-ros-core` 컨테이너):
```
[mask_counter]: 960x544 classes=[0, 1] person=0.9% rate=43.4 Hz delay=5 ms -> GO
[mask_counter]: 960x544 classes=[0, 1] person=2.7% rate=15.4 Hz delay=5 ms -> GO
[mask_counter]: 960x544 classes=[0, 1] person=3.9% rate=15.1 Hz delay=6 ms -> GO
[mask_counter]: 960x544 classes=[0, 1] person=5.4% rate=15.0 Hz delay=7 ms -> SLOW
[mask_counter]: 960x544 classes=[0, 1] person=9.0% rate=15.0 Hz delay=6 ms -> SLOW
[mask_counter]: 960x544 classes=[0, 1] person=0.6% rate=15.0 Hz delay=6 ms -> GO
```
→ 사람이 다가와 5%를 넘자 `SLOW`, 화면을 벗어나자 `GO`. 주기는 발행 설정(15 Hz)과 같고, 첫 줄의 43 Hz는 시작 직후 몰려 들어온 메시지 때문이다. 지연 5~9 ms는 **추론 없이 통신만** 한 값이다 (실제 분할 파이프라인은 67 ms).

## 4. sim time — 어느 시계로 재나 (가장 헷갈리는 부분)
같은 노드를 6-3의 **rosbag**에 붙이면 `delay=137160335408 ms` 같은 **엉뚱한 값**이 나온다. 왜일까?

| 입력 | 메시지에 찍힌 시각 (`header.stamp`) | 노드의 시계 | 지연 계산 |
|---|---|---|---|
| **Isaac Sim** | 시뮬레이션 시각 (`/clock`과 같은 시계) | `use_sim_time:=true` → `/clock`을 따름 | **의미 있음** (67 ms) |
| **rosbag** | **녹화하던 날의 실제 시각** | 지금의 실제 시각 | 녹화 후 지난 시간이 섞여 **엉뚱함** |

**손으로 풀어 보기**: 137,160,335,408 ms = 137,160,335 초 ≈ 1,587일 ≈ **4.3년**
→ "이 rosbag은 약 4.3년 전에 녹화됐다"는 뜻일 뿐, 처리 지연이 아니다.

```
 Isaac Sim:  [/clock = 12.300 s] 카메라 찍음 stamp=12.300 ──▶ 분할 ──▶ 노드 now(/clock)=12.367 → 지연 67 ms ✅
 rosbag:     stamp = (예) 몇 년 전 녹화일 10:00:00     ──▶ 분할 ──▶ 노드 now = 2026-12-01 (오늘) → 4.3년 ❌
```

### rosbag으로 지연을 제대로 재려면
```bash
ros2 bag play -l --clock ${ISAAC_ROS_WS}/isaac_ros_assets/isaac_ros_unet/quickstart.bag     # 녹화 시각을 /clock 으로 내보냄
```
```bash
python3 mask_counter.py --ros-args -p use_sim_time:=true                                     # 노드도 /clock 을 따름
```
→ 이제 "지금"도 녹화 시각 기준이 되어 지연이 의미 있는 값이 된다 (학습자료 "해 볼 것").

### 지연 67 ms 안에 들어 있는 것
카메라 렌더링 후 ROS 2로 보내기 → 컨테이너로 전달 → 전처리(인코더) → TensorRT 추론 → 후처리(디코더) → 내 노드 도착.
HIL(7일차)에서는 여기에 **네트워크 전송**이 더해진다 → [[03_HIL]] (같은 PC 컨테이너 사이에서도 900 KB 메시지 왕복이 26 ms였다 → [[90_Docker-for-Robotics]] 4절)

> ⚠️ **측정 숫자는 참고용**: 강사 PC는 화면 녹화 프로그램과 함께 돌린 상태라 카메라 속도가 낮게 나왔다. 1920×1200 같은 큰 메시지는 `ros2 topic hz` 자체가 따라가지 못해 실제보다 낮게 나오기도 한다. **각자 PC에서 직접 재 본다.**

## 5. 해 볼 것
1. **사람 수에 따라 속도 정하기** — 이 저장소의 `mask_counter.py`에 이미 구현됨 (`/speed_hint`). 6-4에서 Worker를 로봇 앞으로 옮기며 `ros2 topic echo /speed_hint` 확인. 임계값 바꾸기: `-p slow_ratio:=0.02`
2. **가벼운 모델과 비교** (shuffleseg, 6-3 rosbag으로):
```bash
ros2 launch isaac_ros_examples isaac_ros_examples.launch.py launch_fragments:=unet \
    interface_specs_file:=${ISAAC_ROS_WS}/isaac_ros_assets/isaac_ros_unet/quickstart_interface_specs.json \
    engine_file_path:=${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/optimized_deployable_shuffleseg_unet_amr_v1.0/1/model.plan \
    input_binding_names:=['input_2'] use_planar_input:=False
```
   - 강사 PC (같은 rosbag): 사람 비율 **vanilla 22.3% · shuffleseg 21.0%**, 둘 다 rosbag 재생 속도(약 7 Hz)를 그대로 따라간다.
   - 비교할 것: 마스크 **경계**(팔·다리·머리카락), 작은 사람, 처리 Hz, GPU 사용률(`nvidia-smi`)
   - 이론(그룹 합성곱·채널 셔플)과 터미널별 비교 방법 → [08_Model-Comparison-vanilla-vs-shuffleseg.md](08_Model-Comparison-vanilla-vs-shuffleseg.md)
3. **SLOW를 실제 속도에 연결**: `/speed_hint`를 구독해서 `/cmd_vel`의 `linear.x`를 줄이는 노드를 만들어 [[02_SIL]]의 `square_driver.py`와 합쳐 보기 (사람이 보이면 감속하는 SIL)
   - ✅ 해 봄: GO/SLOW/**STOP** + 히스테리시스 + `speed_controller.py`(가감속 제한·워치독) → [사람을 보면 느려지고 멈추는 로봇](../../../08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/README.md)

## 6. 강사 메모 (문제 해결)
- 컨테이너를 강제로 끈 뒤 **`component_container_mt`가 남아 있으면** 다음 launch의 노드 이름이 겹친다 (`ros2 node list`에 같은 이름이 둘씩).
  - 확인·정리 (컨테이너 안):
```bash
ps -ef | grep component_container
```
```bash
pkill -f component_container
```
  - 또는 모든 컨테이너 터미널을 닫고 `isaac-ros activate`로 새로 시작

## 7. 정리 — SIL 과정 (S-OV-31) 마무리
| 일차 | 한 것 |
|---|---|
| 5일차 | SIL 개념, OmniGraph로 Nova Carter를 `/cmd_vel`로 운전, Script Editor · USD API · Core API |
| 6일차 | Isaac ROS 컨테이너, PeopleSemSegNet을 **rosbag → Isaac Sim 카메라** 순서로 시험, 사람을 옮기며 동적 시험 |
| 7일차 (다음) | **HIL**: 소프트웨어를 다른 컴퓨터(로봇 컴퓨터 역할)로 옮긴다. 2인 1조, PC 두 대를 같은 유선 LAN에, **두 PC의 `ROS_DOMAIN_ID`를 같게** (평소엔 좌석마다 달랐던 것을 짝끼리 같게). 로봇 컴퓨터 역할 PC는 오늘의 컨테이너·모델이 그대로 필요 (모델은 남아 있음, apt 설치만 다시) → [[03_HIL]] 7절 |
