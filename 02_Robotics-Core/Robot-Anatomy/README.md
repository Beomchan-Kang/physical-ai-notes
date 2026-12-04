# Robot Anatomy — 로봇 구성 탑다운 학습

> **"로봇 한 대를 위에서 아래로 쪼개 보기"**
> 로봇 → 서브시스템 6개 → 부품 → 사양(숫자)까지, 한 단계씩 확대(zoom-in)하면서 공부한다.
> 사업을 준비하는 사람이 **"이 로봇은 무엇으로 만들어졌고, 어디가 어렵고, 돈은 어디에 드나?"**에 답할 수 있게 만드는 것이 목표다.

![top-down tree](images/ra_01_topdown_tree.png)

## 왜 탑다운(Top-Down)인가?
| 바텀업 (부품부터) | 탑다운 (전체부터) |
|---|---|
| 모터 → 감속기 → 관절 → 팔 → 로봇 | 로봇이 할 일 → 필요한 움직임 → 관절 사양 → 부품 |
| 부품 지식은 깊지만 "왜 이 부품인지" 모름 | **요구사항에서 부품이 결정되는 이유**를 이해 |
| 엔지니어가 설계할 때 | **기획자·사업가·PM이 로봇을 이해할 때**, 그리고 실제 설계 순서 |

실제 로봇 개발도 탑다운으로 시작한다. **"무엇을 할 로봇인가(요구사항)"** 가 정해져야 관절 개수, 토크, 센서, 배터리가 정해진다.

## 읽는 순서
| # | 노트 | 레벨 | 핵심 질문 | 대표 그림 |
|---|---|---|---|---|
| 0 | [00_Top-Down-Map.md](00_Top-Down-Map.md) | L0 → L1 | 로봇은 어떤 서브시스템으로 이루어지나? 감지-판단-행동 루프 | 전체 트리, 줌인 |
| 1 | [01_Robot-Types.md](01_Robot-Types.md) | L0 | 로봇 종류별로 구성이 어떻게 다른가? 어디가 어렵나? | 종류×서브시스템 지도, 자유도 비교 |
| 2 | [02_Mechanism.md](02_Mechanism.md) | L1-① | 링크·관절·자유도·말단장치·이동 방식 | 관절 종류, 바퀴/다리 |
| 3 | [03_Actuation.md](03_Actuation.md) | L1-② | 모터·감속기·드라이버·액추에이터 모듈, 토크 계산 | 모터 곡선, 감속비, 관절 토크 계산 |
| 4 | [04_Sensing.md](04_Sensing.md) | L1-③ | 고유 감각 vs 외부 인지 센서, 센서 고르는 법 | (→ Perception 노트 연결) |
| 5 | [05_Compute-Power-Comms.md](05_Compute-Power-Comms.md) | L1-④⑤ | 컴퓨터·통신 버스·배터리·전력 예산·안전 회로 | 통신 버스 비교, 전력 예산 |
| 6 | [06_Software-AI-Stack.md](06_Software-AI-Stack.md) | L1-⑥ | 펌웨어부터 AI 정책까지 소프트웨어 계층 | 제어 주기 피라미드 |
| 7 | [07_Design-Walkthrough-and-Business.md](07_Design-Walkthrough-and-Business.md) | 종합 | 요구사항→사양→부품 설계 실습, BOM·안전 규격·사업 체크리스트 | BOM 비중 |
| ⭐ | [90_Isaac-Robot-Anatomy.md](90_Isaac-Robot-Anatomy.md) | 실습 | **Isaac Sim/Lab에서 로봇을 해부해 보기** (USD 구조, 관절·액추에이터·센서 확인) | `robot_anatomy_inspect.py` |

> 처음이면 **0 → 1 → 7을 먼저** 읽어 큰 그림을 잡고, 그다음 2~6에서 궁금한 서브시스템을 깊게 보는 것을 추천한다.

## 한 장 요약
```
LEVEL 0  로봇 = 물리 세계에서  감지(Sense) → 판단(Think) → 행동(Act) 하는 기계
           │
LEVEL 1  ① 기구(몸)   ② 구동(근육)   ③ 센서(감각)   ④ 컴퓨팅·통신(뇌·신경)   ⑤ 전원·안전(심장·반사)   ⑥ 소프트웨어·AI(지능)
           │
LEVEL 2  링크·관절    모터·감속기    엔코더·IMU     MCU·Jetson            배터리·BMS            펌웨어·제어
         그리퍼·바퀴   드라이버·브레이크 카메라·LiDAR  EtherCAT·CAN          DC/DC·E-stop          인지·계획·ROS 2·VLA
           │
LEVEL 3  사양(숫자): "관절 피크 토크 60 Nm, 감속비 50:1, 엔코더 19 bit, 48 V, 1 kHz 제어"
```

## 다른 노트와의 연결
- 관절 각도 ↔ 손끝 위치 계산: [Kinematics](../Kinematics/)
- 모터를 원하는 대로 움직이는 법: [Control-Theory](../../01_Foundations/Control-Theory/)
- 센서 원리와 출력 이미지: [Perception](../Perception/) (Vision-Sensors, Humanoid-Sensors, AMR-Sensors)
- 시뮬레이션·실물 연결 테스트: [SIL-HIL](../../04_Simulation-and-Data/SIL-HIL/)
- 로봇 모델 파일(URDF/USD) 가져오기: [Git-GitHub/90_Using-Robot-Repos](../../05_Tools-and-Platforms/Git-GitHub/90_Using-Robot-Repos.md)

## 그림 다시 그리기 (Ubuntu 24.04, 호스트 터미널 `leo@LEO-PC:~$`)
처음 한 번만 (파이썬 가상환경 만들기):
```bash
cd ~/physical-ai-notes
```
```bash
./tools/setup_linux.sh
```
그림 12장 다시 만들기:
```bash
.venv/bin/python 02_Robotics-Core/Robot-Anatomy/scripts/robot_anatomy_figures.py
```
스크립트 안의 숫자(링크 길이, 탑재 무게, 배터리 용량, 전력 소비)를 바꿔 다시 실행하면 그래프가 바뀐다. **사업 아이디어의 로봇 숫자를 넣어 보는 것**이 가장 좋은 공부다.

## Isaac 예제 실행 (호스트 터미널, Isaac Lab 3.0 설치 후)
```bash
cd ~/physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/examples
```
```bash
./run_isaaclab.sh robot_anatomy_inspect.py --headless
```
자세한 내용은 [90_Isaac-Robot-Anatomy.md](90_Isaac-Robot-Anatomy.md).

> ⚠️ 이 폴더의 가격·비중·사양 숫자는 **개념 이해용 예시 또는 대략적인 일반 범위**다. 실제 사업 계획에는 부품사 카탈로그와 견적으로 반드시 확인한다.
