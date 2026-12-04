---
title: Physical AI 용어집 (Glossary)
status: growing
updated: 2026-12-04
---

# Physical AI 용어집

> 사용 규칙
> - 한 용어 = 한 줄. 정의는 **한 문장**으로만 쓰고, 자세한 설명은 `[[개념 노트]]`로 보낸다.
> - `노트` 칸의 `[[링크]]`가 아직 없는 노트면 → 앞으로 공부할 목록이다.
> - 상태: 🌱 정의만 있음 · 🌿 개념 노트 작성 중 · 🌳 노트 완성
> - 카테고리 안에서는 영문 알파벳 순으로 정렬한다.
> - 새 용어는 바로 여기 넣지 말고 [[Keyword-Backlog]]에 먼저 적어도 된다.

---

## 0. 큰 그림 (Overview)

| 용어 (EN) | 한글 | 한 줄 정의 | 노트 | 상태 |
|---|---|---|---|---|
| Embodied AI | 체화된 AI | 몸(로봇·에이전트)을 가지고 환경과 상호작용하며 배우고 행동하는 AI. | [[Embodied-AI]] | 🌱 |
| Embodiment | 체화 / 신체 형태 | 에이전트가 가진 물리적 몸의 형태와 능력(팔, 다리, 센서 구성 등). | [[Embodiment]] | 🌱 |
| Generalist Robot | 범용 로봇 | 하나의 정책으로 여러 작업·환경을 수행하도록 목표하는 로봇. | [[Generalist-Robot]] | 🌱 |
| Physical AI | 피지컬 AI | 물리 세계를 인지·이해하고, 그 안에서 실제로 행동하는 AI 시스템의 총칭. | [[What-is-Physical-AI]] | 🌱 |
| Sense–Plan–Act | 인지-계획-행동 | 센서로 인지하고, 계획을 세우고, 액추에이터로 실행하는 고전적 로봇 제어 구조. | [[Sense-Plan-Act]] | 🌱 |

## 1. 기초 수학·물리 (Foundations)

| 용어 (EN) | 한글 | 한 줄 정의 | 노트 | 상태 |
|---|---|---|---|---|
| Coordinate Frame | 좌표계 | 위치·자세를 표현하는 기준 축의 집합(world, base, end-effector 등). | [[01_Frames-and-Rotations]] | 🌿 |
| Euler Angles | 오일러 각 | 세 번의 축 회전(roll, pitch, yaw)으로 자세를 표현하는 방식, 짐벌 락 문제가 있다. | [[01_Frames-and-Rotations]] | 🌿 |
| Friction | 마찰 | 접촉면에서 상대 운동을 방해하는 힘, 정지/운동 마찰 계수로 모델링한다. | [[Contact-and-Friction]] | 🌱 |
| Homogeneous Transform | 동차 변환 행렬 | 회전과 이동을 하나의 4×4 행렬로 표현한 것. | [[01_Frames-and-Rotations]] | 🌿 |
| Numerical Integration | 수치 적분 | 운동방정식을 작은 시간 간격(dt)으로 나눠 다음 상태를 계산하는 방법(Euler, RK4 등). | [[Numerical-Integration]] | 🌱 |
| Pose | 포즈 | 위치(position) + 자세(orientation)를 합친 6자유도 상태. | [[01_Frames-and-Rotations]] | 🌿 |
| Quaternion | 쿼터니언 | 4개 수(w, x, y, z)로 3D 회전을 표현하는 방식, 짐벌 락이 없고 보간이 쉽다. | [[01_Frames-and-Rotations]] | 🌿 |
| Rigid Body | 강체 | 힘을 받아도 형태가 변하지 않는다고 가정한 물체. | [[Rigid-Body-Dynamics]] | 🌱 |
| SE(3) / SO(3) | 특수 유클리드군 / 특수 직교군 | 3D 강체 변환(SE3)과 3D 회전(SO3)을 나타내는 수학적 군. | [[Lie-Groups-for-Robotics]] | 🌱 |

## 2. 로봇 구조·기구학·동역학 (Robotics Core)

| 용어 (EN) | 한글 | 한 줄 정의 | 노트 | 상태 |
|---|---|---|---|---|
| Actuator | 액추에이터 | 전기·유압 등의 에너지를 움직임(힘·토크)으로 바꾸는 장치(모터 등). | [[03_Actuation]] | 🌿 |
| Articulation | 관절체 | 링크와 조인트로 연결된 다관절 구조(로봇 팔, 휴머노이드 등). | [[Articulation]] | 🌱 |
| Backdrivability | 역구동성 | 출력축을 밖에서 돌렸을 때 모터까지 쉽게 따라 돌아가는 성질(감속비가 클수록 나쁨). | [[03_Actuation]] | 🌿 |
| Backlash | 백래시 | 기어 이 사이 틈 때문에 회전 방향을 바꿀 때 생기는 헛도는 각도(단위 arcmin). | [[03_Actuation]] | 🌿 |
| Battery Management System (BMS) | 배터리 관리 시스템 | 배터리 셀의 전압·온도를 감시하고 과충전·과방전을 막으며 잔량을 계산하는 장치. | [[05_Compute-Power-Comms]] | 🌿 |
| Bill of Materials (BOM) | 자재 명세서 | 제품 한 대를 만드는 데 들어가는 부품 목록과 수량·단가. | [[07_Design-Walkthrough-and-Business]] | 🌿 |
| Damped Least Squares (DLS) | 감쇠 최소제곱 | 자코비안 역행렬에 감쇠 λ²I를 더해 특이점 근처에서도 안정적인 수치 IK 방법. | [[04_Inverse-Kinematics]] | 🌿 |
| Degrees of Freedom (DoF) | 자유도 | 시스템이 독립적으로 움직일 수 있는 방향의 수. | [[02_Mechanism]] | 🌿 |
| Denavit–Hartenberg (DH) | DH 파라미터 | 4개의 파라미터로 인접 링크 간 좌표 관계를 표현하는 규칙. | [[02_Forward-Kinematics]] | 🌿 |
| Differential Drive | 차동 구동 | 좌우 바퀴 속도 차로 전진·회전하는 이동 로봇 구동 방식(옆으로 이동 불가). | [[05_Mobile-Robot-Kinematics]] | 🌿 |
| End-Effector | 엔드 이펙터 | 로봇 팔 끝에 달려 작업을 수행하는 부분(그리퍼, 툴 등). | [[02_Mechanism]] | 🌿 |
| EtherCAT | 이더캣 | 이더넷 케이블 한 줄로 여러 모터 드라이버를 1 ms 이하 주기로 동기화하는 산업용 실시간 통신. | [[05_Compute-Power-Comms]] | 🌿 |
| Field-Oriented Control (FOC) | 벡터 제어 | BLDC/PMSM 모터 전류를 고속으로 제어해 원하는 토크를 정확히 만드는 방법. | [[03_Actuation]] | 🌿 |
| Floating Base | 떠 있는 베이스 | 몸통이 땅에 고정되지 않아 모터 없이 6 자유도로 움직이는 베이스(휴머노이드·사족보행). | [[02_Mechanism]] | 🌿 |
| Forward Kinematics (FK) | 정기구학 | 관절 각도로부터 엔드 이펙터의 포즈를 계산하는 것. | [[02_Forward-Kinematics]] | 🌿 |
| Harmonic Drive (Strain Wave Gear) | 하모닉 감속기 | 탄성 기어를 이용해 작고 가볍게 큰 감속비와 거의 0의 백래시를 내는 감속기. | [[03_Actuation]] | 🌿 |
| Inverse Dynamics | 역동역학 | 원하는 운동(가속도)을 내기 위해 필요한 관절 토크를 계산하는 것. | [[Robot-Dynamics]] | 🌱 |
| Inverse Kinematics (IK) | 역기구학 | 원하는 엔드 이펙터 포즈를 만들기 위한 관절 각도를 구하는 것. | [[04_Inverse-Kinematics]] | 🌿 |
| Jacobian | 자코비안 | 관절 속도와 엔드 이펙터 속도 사이의 선형 관계를 나타내는 행렬. | [[03_Jacobian]] | 🌿 |
| Joint | 조인트 / 관절 | 링크를 연결하며 상대 운동을 허용하는 요소(revolute, prismatic 등). | [[02_Mechanism]] | 🌿 |
| Link | 링크 | 조인트 사이를 잇는 로봇의 강체 부품. | [[Articulation]] | 🌱 |
| Manipulability | 조작성 | 자세별로 손끝을 얼마나 자유롭게 움직일 수 있는지 나타내는 지수 √det(JJᵀ). | [[03_Jacobian]] | 🌿 |
| Nonholonomic Constraint | 비홀로노믹 제약 | 속도에 걸리는 제약(예: 차동 구동 로봇은 옆으로 미끄러질 수 없음). | [[05_Mobile-Robot-Kinematics]] | 🌿 |
| Null Space | 영공간 | 손끝은 움직이지 않는 관절 움직임의 집합. 여유 자유도를 부가 목표에 쓸 때 사용. | [[04_Inverse-Kinematics]] | 🌿 |
| Pseudo-inverse | 의사역행렬 | 정사각이 아니거나 역행렬이 없는 행렬의 일반화된 역행렬 J⁺. | [[04_Inverse-Kinematics]] | 🌿 |
| Quasi-Direct Drive (QDD) | 준직접구동 | 큰 모터에 낮은 감속비(약 6~10)를 붙여 충격 흡수와 역구동성을 높인 액추에이터. | [[03_Actuation]] | 🌿 |
| Redundancy | 여유 자유도 | 작업에 필요한 자유도보다 관절이 많은 상태(7축 팔, 휴머노이드). | [[04_Inverse-Kinematics]] | 🌿 |
| Robot Anatomy | 로봇 구성 | 로봇을 기구·구동·센서·컴퓨팅·전원·소프트웨어 6개 서브시스템으로 나눠 보는 틀. | [[00_Top-Down-Map]] | 🌿 |
| Safe Torque Off (STO) | 안전 토크 차단 | 드라이버의 안전 입력으로 모터에 토크가 가지 않게 전력 경로를 끊는 기능. | [[05_Compute-Power-Comms]] | 🌿 |
| Singularity | 특이점 | 자코비안이 특이(역행렬 불가)해져 특정 방향으로 움직일 수 없는 자세. | [[03_Jacobian]] | 🌿 |
| Workspace | 작업 공간 | 엔드 이펙터가 도달할 수 있는 공간의 범위. | [[02_Forward-Kinematics]] | 🌿 |

## 3. 제어 (Control)

| 용어 (EN) | 한글 | 한 줄 정의 | 노트 | 상태 |
|---|---|---|---|---|
| Actuator Model (Isaac Lab) | 액추에이터 모델 | 관절 목표를 토크로 바꾸는 시뮬레이션 모델(Implicit/IdealPD/DCMotor/Delayed/ActuatorNet). | [[90_Isaac-Control]] | 🌿 |
| Admittance Control | 어드미턴스 제어 | 측정한 힘에 따라 움직임을 조절하는 제어(임피던스 제어의 반대 방향). | [[Impedance-Admittance-Control]] | 🌱 |
| Anti-windup | 와인드업 방지 | 액추에이터 포화 중 적분항이 과도하게 쌓이지 않게 막는 기법. | [[02_PID]] | 🌿 |
| Damping Ratio (ζ) | 감쇠비 | 2차 시스템의 출렁임 정도. ζ=1이면 오버슈트 없이 가장 빠르다(임계 감쇠). | [[02_PID]] | 🌿 |
| Decimation | 데시메이션 | 상위 제어기(정책)가 몇 물리 스텝마다 한 번 명령을 내는지 나타내는 값. | [[90_Isaac-Control]] | 🌿 |
| Feedback Control | 피드백 제어 | 측정값과 목표값의 오차를 이용해 제어 입력을 계산하는 방식. | [[01_Control-Basics]] | 🌿 |
| Hysteresis | 히스테리시스 | 켜지는 문턱과 꺼지는 문턱을 다르게 두어 경계 근처에서 상태가 깜빡이지 않게 하는 방법. | [[04_Must-Know-Concepts]] | 🌿 |
| Impedance Control | 임피던스 제어 | 로봇이 가상의 스프링·댐퍼처럼 행동하도록 힘과 위치의 관계를 제어하는 방식. | [[Impedance-Admittance-Control]] | 🌱 |
| LQR | 선형 2차 레귤레이터 | 선형 시스템에서 2차 비용을 최소화하는 최적 피드백 제어기. | [[04_LQR]] | 🌿 |
| MPC | 모델 예측 제어 | 모델로 미래를 예측하며 매 순간 최적 제어 입력을 다시 계산하는 방식. | [[05_MPC]] | 🌿 |
| Open / Closed Loop | 개루프 / 폐루프 | 측정 없이 미리 정한 입력을 내는 방식 / 출력을 측정해 입력을 고치는 방식. | [[01_Control-Basics]] | 🌿 |
| Operational Space Control (OSC) | 작업 공간 제어 | 관절 공간이 아닌 엔드 이펙터 공간에서 직접 힘·운동을 제어하는 방식. | [[Operational-Space-Control]] | 🌱 |
| Overshoot | 오버슈트 | 응답이 목표값을 넘어서는 정도. | [[01_Control-Basics]] | 🌿 |
| PD / PID Control | PD / PID 제어 | 비례(P)·적분(I)·미분(D) 항으로 오차를 줄이는 가장 기본적인 제어기. | [[02_PID]] | 🌿 |
| Pole | 극점 | 시스템 행렬 A의 고유값. 실수부가 모두 음수면 선형 시스템은 안정하다. | [[03_Stability]] | 🌿 |
| Rate Limiter (Ramp) | 변화율 제한 (램프) | 명령값이 한 번에 바뀌지 않도록 초당 변화량(예: 가속도)을 제한하는 것. | [[04_Must-Know-Concepts]] | 🌿 |
| Receding Horizon | 이동 구간 | 미래 N스텝을 최적화하고 첫 입력만 실행한 뒤 다시 계산하는 MPC 방식. | [[05_MPC]] | 🌿 |
| Riccati Equation | 리카티 방정식 | LQR의 최적 게인을 구할 때 푸는 행렬 방정식. | [[04_LQR]] | 🌿 |
| Stability (Lyapunov) | 안정성 (리아푸노프) | 교란 후 평형으로 돌아오는 성질. 에너지 같은 함수가 줄어드는지로 판단한다. | [[03_Stability]] | 🌿 |
| State Space | 상태공간 | 시스템을 상태 벡터와 ẋ = Ax + Bu 꼴의 식으로 표현하는 방법. | [[01_Control-Basics]] | 🌿 |
| Steady-state Error | 정상상태 오차 | 충분히 시간이 지나도 남는 목표와 출력의 차이. I 항으로 없앤다. | [[02_PID]] | 🌿 |
| Stiffness / Damping | 강성 / 감쇠 | PD 제어의 P 게인(스프링)과 D 게인(댐퍼)에 해당하는 값. | [[02_PID]] | 🌿 |
| Watchdog / Fail-safe | 워치독 / 페일세이프 | 일정 시간 소식이 없거나 고장 나면 안전한 상태(예: 정지)로 가게 하는 감시 장치·설계. | [[04_Must-Know-Concepts]] | 🌿 |
| Whole-Body Control (WBC) | 전신 제어 | 휴머노이드처럼 자유도가 많은 로봇의 여러 작업·제약을 동시에 만족시키는 제어. | [[Whole-Body-Control]] | 🌱 |

## 4. 인지·상태 추정 (Perception & Estimation)

| 용어 (EN) | 한글 | 한 줄 정의 | 노트 | 상태 |
|---|---|---|---|---|
| 6D Pose Estimation | 6D 자세 추정 | 물체의 3D 위치와 3D 회전을 영상으로부터 추정하는 작업. | [[6D-Pose-Estimation]] | 🌱 |
| Active Stereo | 액티브 스테레오 | 스테레오 카메라에 적외선 패턴을 비춰 질감 없는 면에서도 깊이를 구하는 방식(RealSense D400). | [[Vision-Sensors]] | 🌿 |
| BEV (Bird's-Eye View) | 조감도 | 센서 데이터를 위에서 내려다본 2D 평면 좌표로 표현한 것. 자율주행 인식·퓨전에서 널리 쓴다. | [[Vision-Sensors]] | 🌿 |
| Bounding Box | 바운딩 박스 | 검출한 물체를 감싸는 사각형(2D) 또는 직육면체(3D). | [[Vision-Sensors]] | 🌿 |
| Camera Intrinsics / Extrinsics | 카메라 내부 / 외부 파라미터 | 렌즈·센서 특성(초점거리 등)과 카메라의 위치·자세. | [[Camera-Model]] | 🌱 |
| Channel Shuffle | 채널 셔플 | 그룹 합성곱 뒤 채널 순서를 섞어 그룹끼리 정보가 오가게 하는 ShuffleNet의 연산. | [[08_Model-Comparison-vanilla-vs-shuffleseg]] | 🌿 |
| Confidence Score | 확신도 | 모델이 예측(예: 이 상자가 팔레트잭)을 얼마나 확신하는지 나타내는 0~1 값. | [[2026-12-02_Day07-Terms]] | 🌿 |
| Depth Image | 깊이 영상 | 각 픽셀에 카메라로부터의 거리 값을 담은 영상. | [[Vision-Sensors]] | 🌿 |
| Depthwise Separable Convolution | 깊이별 분리 합성곱 | 채널별 공간 합성곱과 1×1 채널 합성곱으로 나눠 계산량을 크게 줄인 합성곱. | [[08_Model-Comparison-vanilla-vs-shuffleseg]] | 🌿 |
| Disparity | 시차 | 스테레오 좌·우 영상에서 같은 점의 픽셀 위치 차이. 거리에 반비례한다(Z = fB/d). | [[Vision-Sensors]] | 🌿 |
| Event Camera | 이벤트 카메라 | 밝기가 변한 픽셀만 µs 단위로 비동기 출력하는 뉴로모픽 센서. | [[Vision-Sensors]] | 🌿 |
| False Positive / False Negative | 오탐 / 미탐 | 없는 것을 찾았다고 함(FP) / 있는 것을 놓침(FN). | [[2026-12-02_Day07-Terms]] | 🌿 |
| Force/Torque Sensor (F/T) | 힘/토크 센서 | 3축 힘과 3축 토크를 재는 6축 센서. 로봇 손목·발목에 단다. | [[Humanoid-Sensors]] | 🌿 |
| Ground Truth (GT) | 정답 | 평가 기준이 되는 참값(진짜 상자·마스크). | [[2026-12-02_Day07-Terms]] | 🌿 |
| Height Scan | 높이 스캔 | 로봇 주변 지면의 높이를 격자로 측정한 값. 지형을 보며 걷는 정책의 입력. | [[Isaac-Sensor-Setup]] | 🌿 |
| IMU | 관성 측정 장치 | 가속도와 각속도를 측정하는 센서. | [[IMU]] | 🌱 |
| Instance Segmentation | 인스턴스 분할 | 같은 클래스라도 개체마다 따로 구분해 픽셀을 나누는 작업. | [[01_Segmentation-Basics]] | 🌿 |
| IoU / mIoU | 교집합 대 합집합 | 정답과 예측 영역이 겹친 넓이 / 합친 넓이. 분할 성능 지표(mIoU는 클래스 평균). | [[01_Segmentation-Basics]] | 🌿 |
| Joint Encoder | 관절 엔코더 | 관절(모터)의 회전 각도를 재는 센서. 속도는 미분으로 구한다. | [[Humanoid-Sensors]] | 🌿 |
| Kalman Filter | 칼만 필터 | 노이즈가 있는 측정과 모델 예측을 결합해 상태를 추정하는 필터. | [[Kalman-Filter]] | 🌱 |
| LiDAR | 라이다 | 레이저를 쏘아 거리를 측정하고 3D 점군을 만드는 센서. | [[Vision-Sensors]] | 🌿 |
| mAP50 / mAP50-95 | 평균 정밀도 | IoU 0.5 기준 / 0.5~0.95 기준을 평균한 물체 탐지 대표 점수. | [[2026-12-02_Day07-Terms]] | 🌿 |
| Mask (Segmentation) | 분할 마스크 | 픽셀 값이 클래스 번호인 이미지(예: 0 배경, 1 사람). | [[01_Segmentation-Basics]] | 🌿 |
| Object Detection | 물체 탐지 | 그림에서 물체마다 상자와 클래스 이름을 찾는 작업. | [[2026-12-02_Day07-Terms]] | 🌿 |
| PeopleSemSegNet | 피플셈세그넷 | NVIDIA의 사전 학습 사람 의미 분할 모델(입력 960×544, 0 배경/1 사람). | [[01_Segmentation-Basics]] | 🌿 |
| Pinhole Camera Model | 핀홀 카메라 모델 | 화면 크기 = 초점거리 × 실제 크기 / 거리로 투영을 근사하는 가장 단순한 카메라 모델. | [[04_Must-Know-Concepts]] | 🌿 |
| Point Cloud | 점군 | 3D 공간상의 점들의 집합으로 표현한 형상 데이터. | [[Point-Cloud]] | 🌱 |
| Precision / Recall | 정밀도 / 재현율 | 찾았다고 한 것 중 진짜 비율 / 진짜 중 찾아낸 비율. | [[2026-12-02_Day07-Terms]] | 🌿 |
| Proprioception | 고유 감각 | 관절 각도·속도·토크 등 로봇이 자기 몸 상태를 아는 감각. | [[Proprioception]] | 🌱 |
| RGB-D Camera | RGB-D 카메라 | 컬러 영상과 픽셀별 깊이를 함께 주는 카메라. | [[Vision-Sensors]] | 🌿 |
| Semantic Segmentation | 의미론적 분할 | 영상의 각 픽셀에 물체 클래스를 할당하는 작업. | [[01_Segmentation-Basics]] | 🌿 |
| Sensor Fusion | 센서 퓨전 | 여러 센서 데이터를 합쳐 각 센서의 약점을 보완하는 기술. | [[Vision-Sensors]] | 🌿 |
| ShuffleSeg | 셔플세그 | ShuffleNet을 인코더로 쓰는 가벼운 실시간 의미 분할 구조(PeopleSemSegNet의 경량 변형). | [[08_Model-Comparison-vanilla-vs-shuffleseg]] | 🌿 |
| SLAM | 동시적 위치 추정 및 지도 작성 | 지도를 만들면서 동시에 그 지도 안에서 자기 위치를 추정하는 기술. | [[SLAM]] | 🌱 |
| Stereo Camera | 스테레오 카메라 | 나란히 놓인 카메라 두 대의 시차로 거리를 계산하는 카메라. | [[Vision-Sensors]] | 🌿 |
| Structured Light | 구조광 | 알려진 적외선 패턴을 투사하고 그 왜곡으로 깊이를 계산하는 방식. | [[Vision-Sensors]] | 🌿 |
| Tactile Sensing | 촉각 센싱 | 접촉 위치·힘·미끄러짐 등을 감지하는 센싱. | [[Tactile-Sensing]] | 🌱 |
| Thermal Camera (LWIR) | 열화상 카메라 | 물체가 방출하는 장파장 적외선(열)을 영상화하는 카메라. | [[Vision-Sensors]] | 🌿 |
| Time-of-Flight (ToF) | 비행시간 측정 | 빛이 왕복하는 시간(또는 위상차)으로 거리를 재는 방식. ToF 카메라·LiDAR의 원리. | [[Vision-Sensors]] | 🌿 |
| U-Net | 유넷 | 줄이며 특징을 뽑고(인코더) 다시 키워(디코더) 픽셀 단위 답을 내는 분할 신경망 구조. | [[01_Segmentation-Basics]] | 🌿 |
| YOLO | 욜로 | 그림을 한 번 보고 모든 상자를 동시에 예측하는 빠른 물체 탐지 모델 계열(Ultralytics). | [[2026-12-02_Day07-Terms]] | 🌿 |

## 5. 계획·조작·이동 (Planning, Manipulation, Locomotion)

| 용어 (EN) | 한글 | 한 줄 정의 | 노트 | 상태 |
|---|---|---|---|---|
| AGV / AMR | 무인 운반차 / 자율 이동 로봇 | 정해진 경로를 따라가는 운반차 / 지도를 만들고 스스로 경로를 계획하는 이동 로봇. | [[AMR-Sensors]] | 🌿 |
| AMCL | 적응형 몬테카를로 위치추정 | 파티클 필터로 LiDAR 스캔을 지도에 맞춰 위치를 추정하는 방법(ROS 2 Nav2). | [[AMR-Sensors]] | 🌿 |
| Collision Checking | 충돌 검사 | 주어진 자세·경로에서 로봇이 장애물과 부딪히는지 판별하는 것. | [[Collision-Checking]] | 🌱 |
| Configuration Space (C-space) | 형상 공간 | 로봇의 모든 관절 값 조합으로 이루어진 공간. | [[Configuration-Space]] | 🌱 |
| Dexterous Manipulation | 정밀 조작 | 다지 로봇 손 등으로 물체를 섬세하게 다루는 작업. | [[Dexterous-Manipulation]] | 🌱 |
| Gait | 보행 패턴 | 다리를 움직이는 순서와 타이밍(trot, walk 등). | [[Legged-Locomotion]] | 🌱 |
| Grasping | 파지 | 물체를 안정적으로 잡는 것과 그 자세를 찾는 문제. | [[Grasping]] | 🌱 |
| Loco-manipulation | 이동 조작 | 이동(보행·주행)과 조작을 동시에 수행하는 작업. | [[Loco-manipulation]] | 🌱 |
| Motion Planning | 모션 플래닝 | 충돌 없이 시작 상태에서 목표 상태로 가는 경로를 찾는 문제. | [[Motion-Planning]] | 🌱 |
| Occupancy Grid | 점유 격자 지도 | 공간을 격자로 나눠 칸마다 장애물이 있을 확률을 저장한 지도. | [[AMR-Sensors]] | 🌿 |
| Odometry | 오도메트리 | 바퀴 회전·IMU를 적분해 이동량을 추정하는 것. 오차가 누적된다. | [[AMR-Sensors]] | 🌿 |
| Protective / Warning Field | 보호 / 경고 필드 | 안전 LiDAR에 설정한 정지 영역 / 감속 영역. 속도에 따라 크기를 바꾼다. | [[AMR-Sensors]] | 🌿 |
| RRT | 급속 탐색 랜덤 트리 | 무작위 샘플링으로 트리를 확장해 경로를 찾는 샘플링 기반 플래너. | [[Sampling-Based-Planning]] | 🌱 |
| Safety Laser Scanner | 안전 레이저 스캐너 | 보호 필드 침입 시 인증된 정지 신호를 내는 2D LiDAR (IEC 61496-3). | [[AMR-Sensors]] | 🌿 |
| Trajectory | 궤적 | 시간에 따른 위치·속도·가속도가 정해진 경로. | [[Trajectory-Optimization]] | 🌱 |
| ZMP | 영 모멘트 점 | 보행 로봇의 동적 균형을 판단하는 지면 위의 기준점. | [[Legged-Locomotion]] | 🌱 |

## 6. 로봇 학습 (Robot Learning)

| 용어 (EN) | 한글 | 한 줄 정의 | 노트 | 상태 |
|---|---|---|---|---|
| Action Chunking | 행동 청킹 | 한 번에 여러 스텝의 행동을 묶어 예측하는 기법(ACT 등). | [[ACT]] | 🌱 |
| Behavior Cloning (BC) | 행동 복제 | 전문가 시연 데이터를 지도학습으로 그대로 따라 하도록 학습하는 방법. | [[Imitation-Learning]] | 🌱 |
| Curriculum Learning | 커리큘럼 학습 | 쉬운 과제부터 어려운 과제로 점진적으로 학습시키는 방법. | [[Curriculum-Learning]] | 🌱 |
| DAgger | 데이터 집계 | 학습 정책이 방문한 상태에 전문가 라벨을 추가하며 반복 학습하는 모방학습 기법. | [[Imitation-Learning]] | 🌱 |
| Diffusion Policy | 확산 정책 | 확산 모델로 행동 분포를 생성하는 정책. | [[Diffusion-Policy]] | 🌱 |
| Epoch / Batch | 에포크 / 배치 | 학습 데이터 전체를 한 번 보는 단위 / GPU에 한 번에 넣는 샘플 수. | [[2026-12-02_Day07-Terms]] | 🌿 |
| Fine-tuning | 미세조정 | 사전 학습 모델을 내 과제 데이터로 조금 더 학습시키는 것. | [[2026-12-02_Day07-Terms]] | 🌿 |
| Imitation Learning (IL) | 모방 학습 | 시연 데이터로부터 행동을 배우는 학습 방법의 총칭. | [[Imitation-Learning]] | 🌱 |
| MDP | 마르코프 결정 과정 | 상태·행동·보상·전이확률로 의사결정 문제를 정의하는 수학적 틀. | [[MDP]] | 🌱 |
| Observation / Action Space | 관측 / 행동 공간 | 정책이 입력으로 받는 정보와 출력하는 행동의 형태·범위. | [[MDP]] | 🌱 |
| Overfitting | 과적합 | 학습 데이터를 외워 새 데이터에서 성능이 떨어지는 현상. | [[2026-12-02_Day07-Terms]] | 🌿 |
| Policy | 정책 | 관측을 받아 행동을 내는 함수(보통 신경망). | [[Policy]] | 🌱 |
| PPO | 근접 정책 최적화 | 업데이트 폭을 제한해 안정적으로 학습하는 대표적 on-policy 강화학습 알고리즘. | [[PPO]] | 🌱 |
| Pretrained Model | 사전 학습 모델 | 큰 데이터셋으로 이미 학습해 둔 모델(예: COCO로 학습한 yolo11n.pt). | [[2026-12-02_Day07-Terms]] | 🌿 |
| Reinforcement Learning (RL) | 강화 학습 | 보상을 최대화하도록 시행착오를 통해 정책을 학습하는 방법. | [[Reinforcement-Learning]] | 🌱 |
| Reward Shaping | 보상 설계 | 학습이 잘 되도록 보상 함수를 설계·조정하는 일. | [[Reward-Design]] | 🌱 |
| SAC | 소프트 액터-크리틱 | 엔트로피 최대화를 함께 고려하는 off-policy 강화학습 알고리즘. | [[SAC]] | 🌱 |
| Teacher–Student (Privileged Learning) | 교사-학생 학습 | 시뮬레이션의 특권 정보로 학습한 교사 정책을 실제 센서만 쓰는 학생 정책으로 증류하는 방법. | [[Teacher-Student]] | 🌱 |

## 7. Sim-to-Real & 데이터

| 용어 (EN) | 한글 | 한 줄 정의 | 노트 | 상태 |
|---|---|---|---|---|
| Digital Twin | 디지털 트윈 | 실제 시스템·공간을 가상에 똑같이 재현한 모델. | [[Digital-Twin]] | 🌱 |
| Distractor | 방해물 | 합성 데이터 장면에 넣는 레이블 없는 물체. 모델이 '대상이 아닌 것'을 배우게 함. | [[2026-12-02_Day07-Terms]] | 🌿 |
| Domain Gap (Appearance / Content) | 도메인 차이 (외관 / 내용) | 시뮬레이션과 현실의 차이: 보이는 모습이 다름 / 현실의 물체·상황이 시뮬레이션에 없음. | [[2026-12-02_Day07-Terms]] | 🌿 |
| Domain Randomization (DR) | 도메인 랜덤화 | 시뮬레이션의 물리·시각 파라미터를 무작위로 바꿔 실제 환경에 강건하게 만드는 기법. | [[Domain-Randomization]] | 🌱 |
| HIL (Hardware-in-the-Loop) | 하드웨어 인 더 루프 | 시뮬레이션 환경에 실제 로봇 컴퓨터(Jetson 등)를 연결해 소프트웨어를 시험하는 방법. | [[03_HIL]] | 🌿 |
| KITTI Format | KITTI 형식 | 물체 한 줄에 클래스, 잘림·가림, 2D 상자(x1 y1 x2 y2 픽셀), 3D 정보를 적는 레이블 형식. | [[2026-12-02_Day07-Terms]] | 🌿 |
| Latency / RTT | 지연 / 왕복 시간 | 데이터가 도착·처리되기까지 걸리는 시간 / 보내고 답이 돌아오기까지의 시간. | [[03_HIL]] | 🌿 |
| LOCO | LOCO | 실제 물류 창고 사진 공개 데이터셋. 7일차에 합성 데이터 모델의 실제 사진 시험에 씀. | [[2026-12-02_Day07-Terms]] | 🌿 |
| MIL / PIL | 모델·프로세서 인 더 루프 | 제어 모델만으로 시험(MIL) / 실제 칩에서 코드를 돌려 시험(PIL). | [[01_X-in-the-Loop]] | 🌿 |
| Reality Gap | 현실 격차 | 시뮬레이션과 실제 세계 사이의 차이로 인한 성능 저하. | [[Sim-to-Real]] | 🌱 |
| SDG (Synthetic Data Generation) | 합성 데이터 생성 | 시뮬레이터로 장면을 렌더링해 학습용 그림과 정답 레이블을 함께 만드는 것. | [[2026-12-02_Day07-Terms]] | 🌿 |
| SIL (Software-in-the-Loop) | 소프트웨어 인 더 루프 | 실제 하드웨어 없이 가상 로봇에 진짜 로봇 소프트웨어를 연결해 시험하는 방법. | [[02_SIL]] | 🌿 |
| Sim-to-Real | 시뮬레이션→실제 전이 | 시뮬레이션에서 학습한 정책을 실제 로봇에 옮기는 것. | [[Sim-to-Real]] | 🌱 |
| Synthetic Data | 합성 데이터 | 시뮬레이션·생성 모델로 만든 학습용 데이터. | [[Synthetic-Data]] | 🌱 |
| System Identification | 시스템 식별 | 실제 데이터로 시뮬레이션 모델의 물리 파라미터를 추정하는 것. | [[System-Identification]] | 🌱 |
| Teleoperation | 원격 조종 | 사람이 원격으로 로봇을 조종하는 것, 시연 데이터 수집에 많이 쓴다. | [[Teleoperation]] | 🌱 |
| V-model | V 모델 | 설계 단계와 시험 단계를 짝지어 단계적으로 검증하는 개발 모델. | [[01_X-in-the-Loop]] | 🌿 |
| YOLO Format | YOLO 형식 | 물체 한 줄에 클래스번호, 중심 x·y, 너비, 높이를 그림 크기로 나눈 0~1 값으로 적는 레이블 형식. | [[2026-12-02_Day07-Terms]] | 🌿 |

## 8. 파운데이션 모델·최신 트렌드 (Foundation Models)

| 용어 (EN) | 한글 | 한 줄 정의 | 노트 | 상태 |
|---|---|---|---|---|
| Cross-Embodiment | 교차 체화 | 서로 다른 형태의 로봇 데이터로 함께 학습해 여러 로봇에 쓰는 것. | [[Cross-Embodiment]] | 🌱 |
| Foundation Model | 파운데이션 모델 | 대규모 데이터로 사전학습되어 다양한 작업에 적응할 수 있는 범용 모델. | [[Foundation-Models]] | 🌱 |
| System 1 / System 2 | 시스템 1 / 시스템 2 | 빠른 반응형 제어(1)와 느린 추론·계획(2)을 나눈 이중 구조 설계. | [[Dual-System-Architecture]] | 🌱 |
| VLA (Vision-Language-Action) | 시각-언어-행동 모델 | 영상과 언어 지시를 입력받아 로봇 행동을 직접 출력하는 모델. | [[VLA]] | 🌱 |
| VLM (Vision-Language Model) | 시각-언어 모델 | 영상과 텍스트를 함께 이해하는 모델. | [[VLM]] | 🌱 |
| World Model | 월드 모델 | 현재 상태와 행동으로부터 미래 상태(영상 등)를 예측하는 모델. | [[World-Models]] | 🌱 |
| World Foundation Model (WFM) | 월드 파운데이션 모델 | 물리 세계 영상을 대규모로 학습한 범용 월드 모델(NVIDIA Cosmos 등). | [[World-Models]] | 🌱 |

## 9. 시뮬레이션·툴·플랫폼 (Tools)

| 용어 (EN) | 한글 | 한 줄 정의 | 노트 | 상태 |
|---|---|---|---|---|
| Container Entrypoint | 엔트리포인트 | 컨테이너가 켜지자마자 자동으로 실행하는 명령. | [[2026-12-03_Day08-Terms]] | 🌿 |
| Cosmos | 코스모스 | NVIDIA의 월드 파운데이션 모델 플랫폼. | [[NVIDIA-Cosmos]] | 🌱 |
| DDS | DDS | ROS 2가 내부에서 쓰는 통신 표준. 같은 네트워크의 노드를 자동으로 찾아 연결한다. | [[01_ROS2-Basics]] | 🌿 |
| Diagnostics (/diagnostics) | 진단 토픽 | 기기·노드 상태를 DiagnosticArray(OK/WARN/ERROR/STALE)로 알리는 ROS 2 표준 토픽. | [[2026-12-02_Day07-Terms]] | 🌿 |
| Docker | 도커 | 프로그램을 실행 환경(라이브러리·설정)과 함께 컨테이너로 묶어 어디서나 똑같이 실행하게 하는 플랫폼. | [[01_About-Docker]] | 🌿 |
| Docker Compose | 도커 컴포즈 | 여러 컨테이너를 YAML 파일 하나로 정의해 한 번에 실행·관리하는 도구. | [[05_Docker-Advanced]] | 🌿 |
| Docker Container | 컨테이너 | 이미지를 실행한 것. 안에서 바꾼 내용은 그 컨테이너에만 남는다. | [[01_About-Docker]] | 🌿 |
| Docker Image | 도커 이미지 | 실행 환경 전체를 담은 읽기 전용 묶음(여러 층으로 구성). | [[01_About-Docker]] | 🌿 |
| Docker Registry / Tag | 레지스트리 / 태그 | 이미지를 저장·공유하는 서버(Docker Hub, NGC) / 같은 이미지의 버전 구분표. | [[03_Docker-Basics]] | 🌿 |
| Dockerfile | 도커파일 | 이미지를 만드는 순서를 적은 텍스트 파일(FROM, RUN, COPY, CMD …). | [[04_Building-Images]] | 🌿 |
| Edge Computing | 에지 컴퓨팅 | 클라우드로 보내지 않고 로봇 안의 컴퓨터에서 바로 처리하는 방식. | [[03_HIL]] | 🌿 |
| GR00T | 그루트 | NVIDIA의 휴머노이드용 로봇 파운데이션 모델·개발 플랫폼. | [[NVIDIA-GR00T]] | 🌱 |
| Headless | 헤드리스 | 화면(창) 없이 프로그램을 실행하는 것(--headless). | [[2026-12-02_Day07-Terms]] | 🌿 |
| Helm Chart | 헬름 차트 | Kubernetes에 프로그램을 한 번에 설치하는 설치 꾸러미. | [[2026-12-03_Day08-Terms]] | 🌿 |
| Isaac Lab | 아이작 랩 | Isaac Sim 위에서 돌아가는 로봇 학습(RL/IL) 프레임워크. | [[Isaac-Lab]] | 🌱 |
| Isaac ROS | 아이작 ROS | GPU 가속 ROS 2 패키지 모음. | [[02_Isaac-ROS-and-Acceleration]] | 🌿 |
| Isaac Sim | 아이작 심 | Omniverse 기반 NVIDIA 로봇 시뮬레이터. | [[Isaac-Sim]] | 🌱 |
| JetPack | 젯팩 | Jetson용 운영체제·드라이버·CUDA·TensorRT 묶음 설치판. | [[2026-12-02_Day07-Terms]] | 🌿 |
| Jetson | 젯슨 | 로봇·엣지 기기에 탑재하는 NVIDIA 임베디드 컴퓨팅 보드. | [[03_HIL]] | 🌿 |
| JSON | 제이슨 | {"이름": 값} 모양으로 데이터를 적는 글자 형식. 웹·앱 메시지에 널리 씀. | [[2026-12-03_Day08-Terms]] | 🌿 |
| Kit App Streaming | 킷 앱 스트리밍 | Kit 앱을 GPU 서버에서 돌리고 화면을 WebRTC 영상으로 브라우저에 보내는 NVIDIA 방식. | [[2026-12-03_Day08-Terms]] | 🌿 |
| Kit Extension | 킷 확장 | Kit 앱에 기능 하나를 더하는 부품(플러그인). .kit 파일에서 켜고 끔. | [[2026-12-03_Day08-Terms]] | 🌿 |
| Kit SDK (.kit file) | 킷 SDK (.kit 파일) | Omniverse 앱을 만드는 틀 / 앱이 켤 확장과 설정을 적은 설계서. | [[2026-12-03_Day08-Terms]] | 🌿 |
| Kubernetes (K8s) | 쿠버네티스 | 컨테이너를 여러 서버에 자동으로 배치·실행·복구·정리하는 관리 시스템. | [[2026-12-03_Day08-Terms]] | 🌿 |
| Mesh (STL/OBJ/DAE) | 메시 | 로봇 모델이 참조하는 3D 형상 파일, 시각용(visual)과 충돌용(collision)으로 나뉜다. | [[Robot-Description-Formats]] | 🌱 |
| Message Bus (Kit) | 메시지 버스 | Kit 안 확장들이 이벤트를 방송(dispatch)하고 구독(subscribe)하는 공용 통로. | [[2026-12-03_Day08-Terms]] | 🌿 |
| MJCF | MJCF | MuJoCo의 XML 기반 모델 기술 형식. | [[Robot-Description-Formats]] | 🌱 |
| mjlab | mjlab | MuJoCo Warp 기반 GPU 로봇 학습 프레임워크(Isaac Lab 스타일 API). | [[90_Using-Robot-Repos]] | 🌱 |
| MuJoCo | 무조코 | 접촉 동역학에 강한 물리 시뮬레이터, 연구에서 널리 쓴다. | [[MuJoCo]] | 🌱 |
| Newton | 뉴턴 | NVIDIA·Google DeepMind·Disney Research가 함께 개발한, Warp 기반 오픈소스 GPU 물리 엔진. | [[Newton]] | 🌱 |
| NITROS | 나이트로스 | Isaac ROS 노드끼리 데이터를 GPU 메모리에 둔 채 넘기는 전송 방식(type adaptation/negotiation). | [[02_Isaac-ROS-and-Acceleration]] | 🌿 |
| Node / Topic / Message | 노드 / 토픽 / 메시지 | ROS 2의 프로그램 단위 / 이름 붙은 통신 통로 / 오가는 데이터 형식. | [[01_ROS2-Basics]] | 🌿 |
| Node.js / npm | 노드 / npm | 브라우저 밖에서 JavaScript를 실행하는 프로그램 / 그 패키지 관리자. | [[2026-12-03_Day08-Terms]] | 🌿 |
| NVIDIA Container Toolkit | 엔비디아 컨테이너 툴킷 | 컨테이너에서 호스트 GPU를 쓰게 해 주는 도구(`--gpus all`). | [[02_Install-Docker]] | 🌿 |
| NVML / pynvml | NVML | NVIDIA 드라이버의 GPU 상태(사용률·온도·전력) 조회 라이브러리 / 그 파이썬 바인딩. | [[2026-12-02_Day07-Terms]] | 🌿 |
| OKAS | OKAS | Omniverse Kit App Streaming. Kubernetes에서 사용자마다 Kit 앱 컨테이너를 띄우고 정리하는 서비스. | [[2026-12-03_Day08-Terms]] | 🌿 |
| OmniGraph (Action Graph) | 옴니그래프 | Isaac Sim에서 블록을 선으로 이어 ROS 2·로봇을 연결하는 시각적 프로그래밍. | [[90_Isaac-SIL-HIL]] | 🌿 |
| Omniverse | 옴니버스 | USD 기반 NVIDIA 3D 시뮬레이션·협업 플랫폼. | [[Omniverse]] | 🌱 |
| ONNX | 오닉스 | 학습한 신경망을 프레임워크와 무관하게 배포하기 위한 모델 파일 형식. | [[02_Isaac-ROS-and-Acceleration]] | 🌿 |
| PhysX | 피직스 | NVIDIA의 물리 엔진, Isaac Sim의 기본 물리 백엔드. | [[PhysX]] | 🌱 |
| Port | 포트 | 한 컴퓨터 안에서 어느 프로그램에 가는 통신인지 나누는 번호(예: 49100, 5173). | [[2026-12-03_Day08-Terms]] | 🌿 |
| RayCaster | 레이캐스터 | 광선을 쏴서 맞는 지점을 계산하는 Isaac Lab 센서. LiDAR·높이 스캐너를 흉내 낸다. | [[Isaac-Sensor-Setup]] | 🌿 |
| React | 리액트 | 화면을 컴포넌트로 나눠 만드는 JavaScript 라이브러리. state가 바뀌면 화면이 자동 갱신. | [[2026-12-03_Day08-Terms]] | 🌿 |
| Remapping | 리매핑 | 코드를 고치지 않고 실행할 때 토픽 이름을 바꿔 연결하는 것(`-r /a:=/b`). | [[04_Code-Explained]] | 🌿 |
| Replicator | 레플리케이터 | Isaac Sim에서 장면·랜덤화·렌더링·레이블 저장을 파이썬으로 자동화하는 합성 데이터 도구(omni.replicator.core). | [[2026-12-02_Day07-Terms]] | 🌿 |
| RMW | RMW | ROS 2와 DDS 구현(Fast DDS 등)을 잇는 미들웨어 어댑터(RMW_IMPLEMENTATION). | [[2026-12-02_Day07-Terms]] | 🌿 |
| ROS 2 | 로스 2 | 로봇 소프트웨어용 미들웨어 및 도구 모음(노드, 토픽, 서비스). | [[01_ROS2-Basics]] | 🌿 |
| ROS_DOMAIN_ID | 도메인 ID | 같은 번호의 ROS 2 노드끼리만 통신하게 하는 채널 번호. | [[01_ROS2-Basics]] | 🌿 |
| rosbag (ros2 bag) | 로스백 | ROS 2 토픽을 시간과 함께 녹화·재생하는 도구와 파일. | [[04_Lab-rosbag]] | 🌿 |
| Shader Compile / Cache | 셰이더 컴파일 / 캐시 | GPU 그리기 프로그램을 내 GPU용으로 번역하는 것 / 번역 결과를 저장해 다음 실행을 빠르게 함. | [[2026-12-03_Day08-Terms]] | 🌿 |
| SimReady Asset | 심레디 에셋 | 재질·물리 속성·의미 레이블이 붙어 시뮬레이션에 바로 쓸 수 있는 USD 모델. | [[2026-12-02_Day07-Terms]] | 🌿 |
| SSH | 에스에스에이치 | 네트워크 너머 컴퓨터에 암호화된 원격 터미널로 접속하는 방법(ssh 사용자@IP). | [[2026-12-02_Day07-Terms]] | 🌿 |
| Static IP / Subnet | 고정 IP / 서브넷 | 직접 정해 두는 기기 주소 / 넷마스크로 정한 같은 네트워크 범위. | [[2026-12-02_Day07-Terms]] | 🌿 |
| TAO Toolkit | 타오 툴킷 | 적은 코드로 모델을 미세조정·최적화하는 NVIDIA 학습 도구(Docker). | [[2026-12-02_Day07-Terms]] | 🌿 |
| TensorRT | 텐서알티 | ONNX 모델을 내 GPU에 맞게 최적화한 엔진(.plan)으로 바꿔 빠르게 추론하는 NVIDIA 라이브러리. | [[02_Isaac-ROS-and-Acceleration]] | 🌿 |
| TF (Transform) | TF | ROS에서 좌표계 간 변환 관계를 관리하는 시스템. | [[ROS2-TF]] | 🌱 |
| TiledCamera | 타일드 카메라 | 수천 개 병렬 환경의 카메라를 한 번에 렌더링하는 Isaac Lab 카메라. | [[Isaac-Sensor-Setup]] | 🌿 |
| TOPS | 초당 조 단위 연산 | AI 처리 성능의 대략적 척도(Tera Operations Per Second). | [[03_HIL]] | 🌿 |
| Twist | 트위스트 | 선속도·각속도를 담는 ROS 2 속도 명령 메시지(`geometry_msgs/Twist`). | [[01_ROS2-Basics]] | 🌿 |
| Ultralytics | 울트라리틱스 | YOLO를 만든 회사이자 yolo 명령으로 학습·검증·추론·내보내기를 하는 파이썬 패키지. | [[2026-12-02_Day07-Terms]] | 🌿 |
| URDF | URDF | ROS에서 쓰는 XML 기반 로봇 구조 기술 형식. | [[Robot-Description-Formats]] | 🌱 |
| USD | 유니버설 씬 디스크립션 | Pixar가 만든 3D 장면 기술 형식, Omniverse의 기본 포맷. | [[USD]] | 🌱 |
| use_sim_time | 시뮬레이션 시간 사용 | ROS 2 노드가 실제 시계 대신 시뮬레이터의 `/clock`을 따르게 하는 설정. | [[01_ROS2-Basics]] | 🌿 |
| uv | uv | 빠른 파이썬 패키지·가상환경 관리 도구. Isaac Lab 3.0의 기본 실행 방식(`uv run`). | [[Isaac-Sensor-Setup]] | 🌿 |
| Vite | 비트 | 웹 프로젝트를 빠르게 실행·빌드하는 도구. npm run dev로 개발 서버를 켬. | [[2026-12-03_Day08-Terms]] | 🌿 |
| Volume (Bind mount) | 볼륨 (바인드 마운트) | 호스트 폴더나 Docker 관리 저장 공간을 컨테이너에 연결해 데이터를 보존·공유하는 것(`-v`). | [[05_Docker-Advanced]] | 🌿 |
| Warp | 워프 | Python으로 GPU 시뮬레이션 커널을 작성하는 NVIDIA 프레임워크. | [[NVIDIA-Warp]] | 🌱 |
| WebRTC | 웹알티씨 | 브라우저와 서버가 영상·소리·데이터를 실시간으로 주고받는 표준. 신호(signaling) 후 미디어 연결. | [[2026-12-03_Day08-Terms]] | 🌿 |
| xacro | 재커로 | 매크로로 URDF를 생성하는 ROS용 XML 형식, 사용 전에 URDF로 변환해야 한다. | [[90_Using-Robot-Repos]] | 🌿 |

## 10. 개발 도구: Git & GitHub

| 용어 (EN) | 한글 | 한 줄 정의 | 노트 | 상태 |
|---|---|---|---|---|
| 2FA (Two-Factor Authentication) | 2단계 인증 | 비밀번호에 더해 앱이나 SMS 코드로 한 번 더 확인하는 로그인 방식. | [[02_GitHub-Basics]] | 🌿 |
| Annotated Tag | 주석 태그 | 작성자·날짜·메시지를 함께 저장하는 태그(`git tag -a`), 정식 릴리스에 쓴다. | [[08_Tag]] | 🌿 |
| Branch | 브랜치 | 이력에서 독립적으로 작업하는 갈래, 기본은 `main`. | [[06_Branch-and-Checkout]] | 🌿 |
| Centralized VCS (CVCS) | 중앙집중식 버전 관리 | 중앙 서버 하나에 이력을 모아 관리하는 방식(CVS, SVN). | [[00_Version-Control-Concepts]] | 🌿 |
| Checkout | 체크아웃 | 특정 commit이나 브랜치로 Working Directory와 HEAD를 옮기는 것. | [[06_Branch-and-Checkout]] | 🌿 |
| Clone | 클론 | 원격 저장소 전체(이력 포함)를 내 컴퓨터로 복사하는 것. | [[01_Git-Basics]] | 🌿 |
| Commit ID (Hash) | 커밋 해시 | commit마다 붙는 고유 식별 문자열(SHA-1, 앞 7자리로 줄여 씀). | [[04_Git-History]] | 🌿 |
| Commit | 커밋 | 특정 시점의 파일 상태를 메시지와 함께 저장한 스냅샷. | [[03_Git-Workflow]] | 🌿 |
| Conflict | 충돌 | 같은 부분을 서로 다르게 고쳐 Git이 자동 병합하지 못하는 상태. | [[07_Merge-and-Conflict]] | 🌿 |
| CRLF / LF | 줄바꿈 문자 | OS마다 다른 줄바꿈 문자(Windows는 CRLF, Unix/Mac은 LF). `core.autocrlf`로 맞춘다. | [[01_Git-Basics]] | 🌿 |
| Detached HEAD | 분리된 HEAD | HEAD가 브랜치가 아닌 commit을 직접 가리키는 상태. | [[06_Branch-and-Checkout]] | 🌿 |
| Distributed VCS (DVCS) | 분산 버전 관리 | 모든 사용자가 전체 이력을 가진 저장소를 따로 갖는 방식(Git, Mercurial). | [[00_Version-Control-Concepts]] | 🌿 |
| Fast-forward | 빨리 감기 병합 | 받는 브랜치에 새 commit이 없을 때 merge commit 없이 포인터만 앞으로 옮기는 병합. | [[07_Merge-and-Conflict]] | 🌿 |
| Fetch | 페치 | Remote의 새 commit을 받아오기만 하고 합치지는 않는 것. | [[05_Remote-Repository]] | 🌿 |
| Fork | 포크 | 남의 GitHub 저장소를 내 GitHub 계정으로 복사하는 것. | [[02_GitHub-Basics]] | 🌿 |
| git config | 깃 설정 | Git 설정 명령. 범위는 system, global, local 세 가지다. | [[01_Git-Basics]] | 🌿 |
| git init | 깃 이닛 | 현재 폴더를 새 Git 저장소로 만드는 명령(`.git` 폴더 생성). | [[01_Git-Basics]] | 🌿 |
| Git LFS | 깃 LFS | 메시·USD·체크포인트 같은 큰 파일을 별도로 저장하는 Git 확장. | [[02_GitHub-Basics]] | 🌿 |
| git log | 깃 로그 | commit 이력을 최신순으로 보여주는 명령. | [[04_Git-History]] | 🌿 |
| Git | 깃 | 파일 변경 이력을 commit 단위로 관리하는 분산 버전 관리 시스템. | [[01_Git-Basics]] | 🌿 |
| GitHub | 깃허브 | Git 저장소를 온라인에 올려 공유·협업하는 플랫폼. | [[02_GitHub-Basics]] | 🌿 |
| `.gitignore` | 깃이그노어 | Git이 추적하지 않을 파일·폴더 목록. | [[03_Git-Workflow]] | 🌿 |
| GitLab | 깃랩 | 설치형과 클라우드형을 모두 제공하는 Git 호스팅 서비스. | [[02_GitHub-Basics]] | 🌿 |
| HEAD | 헤드 | 지금 작업 중인 위치(보통 현재 브랜치)를 가리키는 포인터. | [[06_Branch-and-Checkout]] | 🌿 |
| License | 라이선스 | 오픈소스를 어떤 조건으로 사용·수정·배포할 수 있는지 정한 규칙. | [[02_GitHub-Basics]] | 🌿 |
| Markdown | 마크다운 | `#`, `-`, `**` 같은 간단한 기호로 서식을 표현하는 텍스트 문법. | [[09_README-and-Markdown]] | 🌿 |
| Merge Commit | 병합 커밋 | 두 갈래를 합칠 때 생기는, 부모가 둘인 commit. | [[07_Merge-and-Conflict]] | 🌿 |
| Merge | 머지 | 다른 브랜치의 변경을 현재 브랜치에 합치는 것. | [[07_Merge-and-Conflict]] | 🌿 |
| Modified / Staged / Committed | 수정됨 / 스테이징됨 / 커밋됨 | Git에서 추적 중인 파일이 거치는 세 가지 상태. | [[03_Git-Workflow]] | 🌿 |
| Personal Access Token (PAT) | 개인 액세스 토큰 | 터미널에서 GitHub에 인증할 때 비밀번호 대신 쓰는 토큰. | [[02_GitHub-Basics]] | 🌿 |
| Pull Request (PR) | 풀 리퀘스트 | 내 브랜치의 변경을 합쳐 달라고 요청하고 리뷰받는 GitHub 기능. | [[02_GitHub-Basics]] | 🌿 |
| Pull | 풀 | Remote의 새 commit을 받아 현재 브랜치에 합치는 것(fetch + merge). | [[05_Remote-Repository]] | 🌿 |
| Push | 푸시 | Local commit을 Remote 저장소에 올리는 것. | [[05_Remote-Repository]] | 🌿 |
| README | 리드미 | 프로젝트 설명·설치·사용법·라이선스를 적는 파일, GitHub 첫 화면에 표시된다. | [[09_README-and-Markdown]] | 🌿 |
| Release / Tag | 릴리스 / 태그 | 특정 commit에 붙인 버전 이름(v2.3.0 등), 안정 버전을 고를 때 쓴다. | [[08_Tag]] | 🌿 |
| Remote (origin) | 원격 저장소 | GitHub 등 외부에 있는 저장소, 기본 이름은 `origin`. | [[05_Remote-Repository]] | 🌿 |
| Repository (repo) | 저장소 | Git이 이력을 관리하는 프로젝트 폴더. | [[01_Git-Basics]] | 🌿 |
| Snapshot | 스냅샷 | commit 시점의 전체 파일 상태 기록. Git은 diff가 아니라 스냅샷으로 저장한다. | [[03_Git-Workflow]] | 🌿 |
| Staging Area (Index) | 스테이징 영역 | 다음 commit에 넣을 변경을 모아 두는 중간 영역. | [[03_Git-Workflow]] | 🌿 |
| Submodule | 서브모듈 | 저장소 안에 포함된 다른 Git 저장소. | [[02_GitHub-Basics]] | 🌿 |
| Untracked | 추적 안 됨 | Git이 아직 관리하지 않는 새 파일 상태. | [[03_Git-Workflow]] | 🌿 |
| Version Control System (VCS) | 버전 관리 시스템 | 소스와 변경 이력을 함께 저장해 협업·추적·복구를 가능하게 하는 시스템. | [[00_Version-Control-Concepts]] | 🌿 |
| Working Directory | 작업 디렉터리 | 실제로 파일을 편집하는 폴더(저장소의 현재 작업본). | [[03_Git-Workflow]] | 🌿 |

---

## 새 용어 추가 템플릿

```markdown
| English Term (약어) | 한글 | 한 문장 정의. | [[Note-Name]] | 🌱 |
```
