# 05. Tools & Platforms — 툴 사용법

이론(01~04)과 분리해서, 버전이 바뀌는 툴 사용법만 모아 둔다.

| 폴더 | 내용 | 상태 |
|---|---|---|
| [Git-GitHub/](Git-GitHub/) | Git·GitHub 사용법, 오픈소스 로봇 저장소 활용법 | 🌿 |
| [NVIDIA-Stack/](NVIDIA-Stack/) | [Isaac-ROS-Segmentation/](NVIDIA-Stack/Isaac-ROS-Segmentation/): Isaac ROS 4.0 영상 분할(PeopleSemSegNet, NITROS, TensorRT, rosbag → Isaac Sim SIL) / [Isaac-Sensor-Setup.md](NVIDIA-Stack/Isaac-Sensor-Setup.md): Isaac Lab 3.0 설치(Ubuntu 24.04), 센서 설정 GUI·코드, G1 예제 / [Cosmos-Cookbook/](NVIDIA-Stack/Cosmos-Cookbook/): Cosmos 모델 4종(Predict·Transfer·Reason·Curator), Cookbook 구조·레시피 지도, Transfer 제어 입력, **Isaac Lab → Cosmos Sim2Real·Reason 판정 실습** / (예정) Omniverse, Newton, GR00T, Jetson | 🌿 |
| [ROS2/](ROS2/) | [01_ROS2-Basics.md](ROS2/01_ROS2-Basics.md): 노드·토픽·Twist·sim time, Jazzy 설치, 명령어 / (예정) TF, Nav2, MoveIt | 🌿 |
| [Docker/](Docker/) | Docker 개념·설치·기본 명령·이미지 만들기·GUI/포트/VSCode/배포/Compose + **로봇 개발용(ROS 2, GPU, Isaac Sim·Isaac ROS)** | 🌿 |
| Other-Simulators/ | MuJoCo, mjlab, Genesis, Gazebo, PyBullet | 예정 |

## Git-GitHub 읽는 순서
0. [00_Version-Control-Concepts.md](Git-GitHub/00_Version-Control-Concepts.md): 버전 관리 시스템 개념
1. [01_Git-Basics.md](Git-GitHub/01_Git-Basics.md): 설치, 설정, 저장소 만들기, 기본 명령어
2. [02_GitHub-Basics.md](Git-GitHub/02_GitHub-Basics.md): 가입, 2FA, 토큰, 저장소 읽는 법, LFS, submodule
3. [03_Git-Workflow.md](Git-GitHub/03_Git-Workflow.md): Git 동작 원리, add/commit/rm/mv, .gitignore
4. [04_Git-History.md](Git-GitHub/04_Git-History.md): git log로 이력 보기·검색
5. [05_Remote-Repository.md](Git-GitHub/05_Remote-Repository.md): remote, push/pull/fetch
6. [06_Branch-and-Checkout.md](Git-GitHub/06_Branch-and-Checkout.md): checkout, 브랜치
7. [07_Merge-and-Conflict.md](Git-GitHub/07_Merge-and-Conflict.md): merge, conflict 해결
8. [08_Tag.md](Git-GitHub/08_Tag.md): 태그, 버전 고정
9. [09_README-and-Markdown.md](Git-GitHub/09_README-and-Markdown.md): README, Markdown 문법
- 응용: [90_Using-Robot-Repos.md](Git-GitHub/90_Using-Robot-Repos.md): URDF/MJCF/USD 로봇 모델을 Isaac Sim/Lab에서 쓰기 (예제: MicroDuck)
