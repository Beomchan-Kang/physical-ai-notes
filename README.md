# Physical AI Notes

Physical AI를 공부하면서 **이론 · 용어 · 로봇 기초 · 툴 사용법 · 트렌드**를 함께 정리하는 지식 저장소입니다.
나중에 교육 자료나 책으로 엮는 것을 목표로, 작은 개념 노트를 링크로 연결해 가며 키워 나갑니다.

- 📖 **처음이라면** → [HOW-TO-USE.md](HOW-TO-USE.md) (키워드 추가·정리 방법, Ubuntu 24.04 터미널 사용법)
- 📚 **용어집** → [99_Meta/Glossary.md](99_Meta/Glossary.md)
- 📥 **정리 전 키워드** → [00_Inbox/Keyword-Backlog.md](00_Inbox/Keyword-Backlog.md)

## 전체 구조 (Tree)

상태: 🌱 시작 전 · 🌿 작성 중 · 🌳 완성

```
Physical-AI/
├── 00_Inbox/                         # 빠른 메모, 정리 전 키워드               🌿
│   └── Keyword-Backlog.md
├── 00_Overview/                      # ★ 루트: Physical AI란?                  🌱
│   ├── What-is-Physical-AI.md        #   정의, Embodied AI / Generative AI와 차이
│   ├── History-and-Timeline.md
│   ├── Landscape-Map.md              #   전체 지도 (MOC)
│   └── Why-Simulation-Matters.md
│
├── 01_Foundations/                   # 기초 체력                               🌿
│   ├── Math/                         #   선형대수, 회전 표현, 확률, 최적화
│   ├── Physics/                      #   강체 역학, 접촉·마찰, 수치 적분
│   ├── Control-Theory/               #   PID, LQR, MPC, 안정성
│   │   ├── 01_Control-Basics.md … 05_MPC.md   # ✅ 제어 기초·PID·안정성·LQR·MPC (그림 8장)
│   │   └── 90_Isaac-Control.md       #   ✅ Isaac Lab 액추에이터·IK·OSC·LQR·RL 적용
│   └── ML-DL-Basics/                 #   신경망, Transformer, 생성 모델
│
├── 02_Robotics-Core/                 # 로봇 기본 지식                          🌿
│   ├── Robot-Anatomy/                #   ✅ 로봇 구성 탑다운: 6개 서브시스템 → 부품 → 사양, 설계 실습·사업 관점 (그림 12장)
│   │   ├── 00_Top-Down-Map.md … 07_Design-Walkthrough-and-Business.md
│   │   └── 90_Isaac-Robot-Anatomy.md #   ✅ USD 구조·관절·액추에이터 해부, 부하 시험 (robot_anatomy_inspect.py)
│   ├── Kinematics/                   #   ✅ 좌표계·회전, FK(DH), 자코비안, IK, 이동 로봇
│   │   ├── 01_Frames-and-Rotations.md … 05_Mobile-Robot-Kinematics.md  # (그림 6장)
│   │   └── 90_Isaac-Kinematics.md    #   ✅ FK 검증·자코비안·IK 원 그리기·FrameTransformer
│   ├── Dynamics/                     #   운동방정식, 토크·임피던스 제어
│   ├── Motion-Planning/              #   RRT, A*, 궤적 최적화
│   ├── Perception/                   #   카메라, Depth, Point Cloud, 6D Pose
│   │   ├── Vision-Sensors.md         #   ✅ 비전 센서 종류·결과 이미지·센서 퓨전
│   │   ├── Humanoid-Sensors.md       #   ✅ 휴머노이드 센서 구성
│   │   └── AMR-Sensors.md            #   ✅ 물류 AMR 센서·안전 필드·위치 추정
│   ├── State-Estimation-SLAM/
│   ├── Manipulation/
│   └── Locomotion/
│
├── 03_Robot-Learning/                # AI × 로봇                               🌱
│   ├── Reinforcement-Learning/       #   MDP, PPO, SAC, 보상 설계
│   ├── Imitation-Learning/           #   BC, DAgger, Diffusion Policy, ACT
│   ├── Sim-to-Real/                  #   Domain Randomization, System ID
│   ├── World-Models/
│   ├── Foundation-Models-VLA/        #   RT-2, OpenVLA, π0, GR00T
│   └── LLM-for-Robotics/
│
├── 04_Simulation-and-Data/           #                                          🌿
│   ├── Physics-Engines/              #   PhysX, MuJoCo, Newton, Warp
│   ├── Rendering-Sensors-Sim/
│   ├── Scene-Description/            #   USD, URDF, MJCF
│   ├── Synthetic-Data/
│   ├── Digital-Twin/
│   ├── Data-Collection/              #   텔레오퍼레이션, 데이터셋
│   └── SIL-HIL/                      #   ✅ MIL·SIL·HIL, Jetson, ROS 2 실습 코드, Isaac Sim 연결
│
├── 05_Tools-and-Platforms/           # 툴 사용법                               🌿
│   ├── Git-GitHub/                   #   ✅ Git·GitHub, 오픈소스 로봇 저장소 활용
│   │   ├── 00_Version-Control-Concepts.md
│   │   ├── 01_Git-Basics.md
│   │   ├── 02_GitHub-Basics.md
│   │   ├── 03_Git-Workflow.md        #   add/commit, Staging, .gitignore
│   │   ├── 04_Git-History.md         #   git log
│   │   ├── 05_Remote-Repository.md   #   push/pull/fetch
│   │   ├── 06_Branch-and-Checkout.md
│   │   ├── 07_Merge-and-Conflict.md
│   │   ├── 08_Tag.md
│   │   ├── 09_README-and-Markdown.md
│   │   └── 90_Using-Robot-Repos.md   #   URDF/MJCF → Isaac Sim/Lab (MicroDuck 예제)
│   ├── NVIDIA-Stack/                 #   Omniverse, Isaac Sim/Lab/ROS, Newton, GR00T, Cosmos
│   │   ├── Isaac-Sensor-Setup.md     #   ✅ Isaac Lab 3.0 설치·센서 설정 (Ubuntu 24.04)
│   │   ├── Isaac-ROS-Segmentation/   #   ✅ Isaac ROS 영상 분할: 개념·NITROS·TensorRT·실습 6-2~6-5·모델 비교(vanilla vs shuffleseg)
│   │   └── examples/                 #   run_isaaclab.sh + 센서(humanoid/amr), 제어(PD/LQR), 기구학(FK/IK)
│   ├── Docker/                       #   ✅ Docker 개념·설치·이미지·GUI·Compose, 로봇용(ROS 2/GPU/Isaac)
│   ├── ROS2/
│   │   └── 01_ROS2-Basics.md         #   ✅ ROS 2 기초, Jazzy 설치
│   └── Other-Simulators/             #   MuJoCo, mjlab, Genesis, Gazebo
│
├── 06_Applications/                  # 휴머노이드, 매니퓰레이터, AMR, 자율주행   🌱
├── 07_Trends-and-Industry/           # 기업, 논문 로그, 학회, 트렌드 리포트      🌱
├── 08_Projects-and-Labs/             # 실습 기록                               🌿
│   ├── 2026-11-30_Nova-Carter-OmniGraph-ROS2.md  # ✅ OmniGraph + ROS 2로 Nova Carter 운전
│   ├── 2026-12-01_Person-Aware-Speed-Control/    # ✅ 사람 보면 감속·정지 (분할 → /speed_hint → /cmd_vel)
│   ├── 2026-12-02_Day07-HIL-and-SDG.md           # ✅ 7일차: PC 두 대 HIL · SDG(Replicator) · YOLO 미세조정
│   ├── 2026-12-02_Day07-Terms.md                 # ✅ 7일차 용어 사전 (Jetson, SSH, Replicator, KITTI, SDG, mAP …)
│   ├── 2026-12-02_Day07-SDG-5000/                # 🌿 공식 5000장 SDG(Isaac Sim 5.1 포팅) + YOLO 비교
│   ├── 2026-12-03_Day08-Kit-App-Streaming.md     # ✅ 8일차: USD Viewer 앱 · 브라우저 스트리밍 · 웹↔Kit 메시지 · 컨테이너
│   └── 2026-12-03_Day08-Terms.md                 # ✅ 8일차 용어 사전 (WebRTC, npm, React, 메시지 버스, Kubernetes …)
│
├── tools/setup_linux.sh             # Ubuntu 24.04 파이썬 환경 준비
├── requirements.txt
└── 99_Meta/
    ├── Glossary.md                   #   ✅ 용어집 (한/영, 약 150개)             🌿
    ├── Templates/
    │   └── Concept-Note.md           #   ✅ 개념 노트 템플릿
    ├── References.md                 #   (예정) 교재·강의·논문 목록
    └── Book-Outline.md               #   (예정) 책·강의 목차 초안
```

> 폴더 안의 하위 폴더는 노트가 생길 때 만듭니다. (Git은 빈 폴더를 저장하지 않습니다.)

## 학습 순서 제안
`00_Overview` → **`02_Robotics-Core/Robot-Anatomy` (로봇 전체 그림)** → `01_Foundations` → `02_Robotics-Core` → `03_Robot-Learning` → `04_Simulation-and-Data`
툴(`05`)은 처음부터 병행: **Git-GitHub → Isaac Sim → Isaac Lab → ROS 2**

## 추천 도구
- 편집: [Obsidian](https://obsidian.md) — 이 폴더를 vault로 열면 `[[링크]]`와 그래프 뷰를 쓸 수 있습니다.
- 나중에 책/사이트로: MkDocs, Quarto
