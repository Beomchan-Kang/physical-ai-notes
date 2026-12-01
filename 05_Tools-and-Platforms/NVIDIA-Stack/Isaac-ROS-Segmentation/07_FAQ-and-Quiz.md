---
title: Isaac ROS 영상 분할 — 자주 묻는 질문, 문제 해결, 퀴즈
aliases: [Isaac ROS FAQ, 영상 분할 문제 해결]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation
level: 입문
status: growing
updated: 2026-12-01
---

# 자주 묻는 질문 · 문제 해결 · 퀴즈

## Part 1. 개념 질문
**Q1. 왜 그냥 PyTorch로 모델을 돌리지 않고 Isaac ROS를 쓰나요?**
A. 로봇에서는 **실시간**이 중요하다. Isaac ROS는 ① TensorRT로 모델을 GPU에 맞게 최적화하고, ② NITROS로 노드 사이 **복사를 없애고**, ③ ROS 2 토픽으로 다른 로봇 소프트웨어와 바로 연결된다. 그리고 같은 패키지가 **Jetson**에서도 돈다.

**Q2. `model.onnx`와 `model.plan`의 차이는?**
A. ONNX는 어디서나 읽히는 **모델 공용 형식**이고, plan은 TensorRT가 **내 GPU 전용으로 최적화한 실행 파일(엔진)**이다. plan은 GPU 종류와 TensorRT 버전이 바뀌면 다시 만들어야 한다.

**Q3. 사람 두 명이 겹치면 왜 한 덩어리로 나오나요?**
A. PeopleSemSegNet은 **의미 분할**이라 "사람인지 아닌지"만 정한다. 누가 누구인지는 구분하지 않는다. 사람마다 나누려면 **인스턴스 분할**(예: Segment Anything)이 필요하다 → [[01_Segmentation-Basics]]

**Q4. NITROS를 몰라도 내 파이썬 노드로 결과를 받을 수 있나요?**
A. 된다. NITROS는 Isaac ROS 노드끼리만 GPU로 넘기고, 바깥 노드에게는 **보통 ROS 2 메시지**(`sensor_msgs/Image`)로도 내보낸다. `mask_counter.py`가 그렇게 받는다.

**Q5. 왜 rosbag으로 먼저 하고 Isaac Sim으로 하나요?**
A. rosbag은 **매번 똑같은 입력**이라 소프트웨어 자체의 문제만 찾기 좋다. 소프트웨어가 확인되면 Isaac Sim으로 입력을 바꿔 **상황을 바꿔 가며**(사람 위치, 조명) 시험한다 → [[02_Isaac-ROS-and-Acceleration]] 6절

**Q6. 이게 왜 SIL인가요?**
A. 분할 노드는 실제 로봇에서 쓸 것과 **똑같고**, 카메라 영상만 시뮬레이터가 만든다. 실제 Nova Carter에서 같은 토픽 이름의 영상을 받으면 코드 수정 없이 돈다 → [[02_SIL]]

**Q7. 컨테이너를 닫았더니 패키지가 사라졌어요.**
A. 정상이다. `isaac-ros activate` 컨테이너는 첫 터미널을 닫으면 지워진다(`--rm`). **호스트와 연결된 폴더**(`/workspaces/isaac_ros-dev` = `~/nvidia_dli/isaac_ros-dev`)에 둔 모델·rosbag·코드만 남는다. 다시 들어오면 apt 설치만 다시 한다 → [[03_Setup-Isaac-ROS-4.0]]

**Q8. 지연이 4년이라고 나와요.**
A. rosbag의 메시지에는 **녹화하던 날의 시각**이 찍혀 있다. `ros2 bag play --clock` + `use_sim_time:=true`로 재야 한다 → [[06_Mask-Counter-and-sim-time]] 4절

**Q9. 내 창고·내 작업복에서는 분할이 잘 안 돼요.**
A. 사전 학습 모델의 학습 데이터와 환경이 다르기 때문이다(외삽). Isaac Sim으로 비슷한 장면과 **정답 마스크**를 만들고, TAO Toolkit 등으로 **재학습(파인튜닝)**한다 → [[Synthetic-Data]]

## Part 2. 막힐 때 확인 순서
| 증상 | 확인 |
|---|---|
| `docker run --gpus all ... nvidia-smi`가 실패 | NVIDIA 드라이버(`nvidia-smi` 호스트에서), NVIDIA Container Toolkit 설치, `sudo systemctl restart docker`, 재부팅 |
| `isaac-ros activate`가 오래 걸림 | 처음엔 이미지 24.2 GB를 받는다. 디스크 여유 확인 `df -h` |
| `ros2: command not found` (컨테이너 안) | 컨테이너 밖 터미널일 수 있다. 프롬프트가 `admin@...`인지 확인 |
| `Package 'isaac_ros_unet' not found` | 이번 컨테이너에서 ⑤ apt 설치를 안 함 |
| 엔진 파일을 찾을 수 없다 | ⑥ 모델 설치를 안 했거나 폴더 이름이 다름 → `ls ${ISAAC_ROS_WS}/isaac_ros_assets/models/peoplesemsegnet/` |
| binding 관련 에러 | `input_binding_names`가 모델과 다름 (vanilla `input_1:0`, shuffleseg `input_2`) |
| rqt 창이 안 뜸 / 까맣다 | 토픽 선택 확인. `raw` 마스크는 0/1 값이라 원래 까맣다 → `colored_...`를 본다 |
| 마스크가 안 나옴 (rosbag) | 터미널 2의 `ros2 bag play`가 돌고 있나, `ros2 topic hz /image_rect` |
| Isaac Sim 토픽이 컨테이너에서 안 보임 | Isaac Sim ▶ Play 했나, 양쪽 `echo $ROS_DOMAIN_ID` 같은가 |
| 같은 노드 이름이 두 개씩 | 남은 `component_container_mt` → `pkill -f component_container` 또는 컨테이너 새로 시작 |
| 지연·Hz 값이 이상하게 낮음 | 큰 영상에서는 `ros2 topic hz` 자체가 못 따라감. 내 노드(`mask_counter.py`)로 잰다 |

## Part 3. 확인 퀴즈
1. 분류·검출·분할 중 "픽셀마다 이름"을 붙이는 것은?
2. PeopleSemSegNet의 출력에서 숫자 1과 0은 각각 무엇인가?
3. NITROS가 빠른 이유를 한 문장으로?
4. 다른 PC에서 만든 `model.plan`을 복사해 쓰면 안 되는 이유는?
5. 6-3과 6-4에서 **바뀐 것**과 **바뀌지 않은 것**은?
6. `mask_counter.py`가 `colored_...`가 아니라 `raw_...` 마스크를 받는 이유는?
7. rosbag 입력에서 지연이 수년으로 나오는 이유와 해결 방법은?
8. `isaac-ros activate` 컨테이너를 닫으면 남는 것과 사라지는 것은?
9. 960 × 544 마스크에서 사람 픽셀이 26,112개라면 사람 비율은?
10. vanilla와 shuffleseg 중 더 가벼운 것은? 바꿀 때 달라지는 launch 인자 두 개는?

<details><summary>정답 보기</summary>

1. 분할 (segmentation)
2. 1 = 사람, 0 = 배경
3. Isaac ROS 노드끼리 데이터를 GPU 메모리에 둔 채 주소만 넘겨 CPU↔GPU 복사를 없애기 때문
4. 엔진이 GPU 종류와 TensorRT 버전에 맞춰 최적화되어 있어서
5. 바뀐 것: 입력(rosbag `/image_rect` → Isaac Sim 카메라 `/front_stereo_camera/left/image_rect_color`)과 launch 파일 / 바뀌지 않은 것: 분할 노드, 엔진 파일 (= SIL)
6. raw는 픽셀 값이 클래스 번호(0/1)라 바로 셀 수 있고, colored는 보기용 RGB 색이라서
7. 메시지에 녹화 당시의 실제 시각이 찍혀 있어서. `ros2 bag play --clock` + 노드 `use_sim_time:=true`
8. 남는 것: 호스트와 연결된 `/workspaces/isaac_ros-dev`(모델, 엔진, rosbag, 코드) / 사라지는 것: apt로 설치한 패키지
9. 26,112 / 522,240 = 0.05 = **5%**
10. shuffleseg. `engine_file_path`(엔진 경로)와 `input_binding_names`(`['input_2']`), 그리고 `use_planar_input:=False`
</details>
