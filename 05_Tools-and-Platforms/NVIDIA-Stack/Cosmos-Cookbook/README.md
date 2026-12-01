# NVIDIA Cosmos Cookbook 학습 노트

> **Cosmos**(NVIDIA의 월드 파운데이션 모델)를 실제 문제에 쓰는 레시피 모음인 **Cosmos Cookbook**을 정리하고, **Isaac Sim / Isaac Lab과 잇는 방법**을 실습한다.
> 기준: cosmos-cookbook main (2026-12-01 clone) · Cosmos Predict 2.5 / Transfer 2.5 / Reason 2 · Isaac Lab **3.0** · Ubuntu 24.04
> ⚠️ Cookbook은 2026년 현재 **유지보수 모드**다. 후속은 Predict·Transfer·Reason·Policy를 한 모델로 합친 **Cosmos 3** (https://github.com/nvidia/cosmos).

![model map](images/cosmos_01_model_map.png)

## 읽는 순서
| # | 노트 | 내용 |
|---|---|---|
| 1 | [01_Cosmos-Models.md](01_Cosmos-Models.md) | Cosmos 모델 4종: **Predict**(미래 영상), **Transfer**(겉모습 바꾸기), **Reason**(물리 상식 VLM), **Curator**(데이터 정제). 데이터 몇 배로 늘리기 계산 예 |
| 2 | [02_Cookbook-Map.md](02_Cookbook-Map.md) | 저장소 구조(docs/scripts), 레시피 36개 지도(작업 종류 × 분야), 레시피 읽는 법, 요구 사항, Ubuntu에서 문서 사이트 띄우기, **Isaac 사용자용 추천 순서** |
| 3 | [03_Transfer-Control-Modalities.md](03_Transfer-Control-Modalities.md) | edge·seg·vis·depth 제어, guidance, **가중치 정규화 규칙**(계산 예 4개), 이진 마스크, 목표별 조절표 |
| 90 | [90_Isaac-Cosmos.md](90_Isaac-Cosmos.md) | Isaac 기능 ↔ Cookbook 레시피 연결표, 실습 A~D: **GPU 없이 연습 → Isaac Lab 녹화 → Transfer 2.5 실사화 → Reason 2 판정**, 내 프로젝트 아이디어, 막히는 곳 표 |

## 코드 ([code/](code/))
| 파일 | 역할 | 실행 | 확인 |
|---|---|---|---|
| `control_tools.py` | RGB → edge, depth → 흑백, seg → 색·마스크, spec.json + 가중치 정규화. `demo`는 Isaac 없이 합성 장면으로 전부 실행 | `.venv/bin/python <경로>/control_tools.py demo --out ~/cosmos_demo` | ✅ 실행 확인 |
| `isaaclab_record_controls.py` | Isaac Lab 3.0 창고 장면에서 카메라 rgb·depth·semantic seg 녹화 → `.npz` | `examples/run_isaaclab.sh ../Cosmos-Cookbook/code/isaaclab_record_controls.py --headless` | ⚠️ GPU 없어 미실행 (문법만 확인) |
| `reason_critic.py` | Cosmos Reason 2(OpenAI 호환 서버)로 영상마다 물리 위반·과제 성공 판정 → keep/reject CSV | `python3 reason_critic.py --dry-run --task "..." *.mp4` | ✅ 가짜 서버로 확인 |
| `make_figures.py` | 이 폴더 그림 생성 | `.venv/bin/python <경로>/make_figures.py` | ✅ |

준비 (한 번만, opencv가 requirements.txt에 추가됨):
```bash
cd ~/physical-ai-notes
./tools/setup_linux.sh
```

## 연결된 노트
- 제어 입력이 되는 센서 영상: [../../../02_Robotics-Core/Perception/Vision-Sensors.md](../../../02_Robotics-Core/Perception/Vision-Sensors.md)
- 분할·마스크 개념: [../Isaac-ROS-Segmentation/01_Segmentation-Basics.md](../Isaac-ROS-Segmentation/01_Segmentation-Basics.md)
- Isaac Lab 3.0 설치·카메라: [../Isaac-Sensor-Setup.md](../Isaac-Sensor-Setup.md)
- 용어: [../../../99_Meta/Glossary.md](../../../99_Meta/Glossary.md) (Cosmos, Control Modality …)

## 필수 참고 자료
| 자료 | 왜 보나 |
|---|---|
| [Cosmos Cookbook 문서 사이트](https://nvidia-cosmos.github.io/cosmos-cookbook/) | 레시피 원문 (영상 포함) |
| [cosmos-cookbook 저장소](https://github.com/nvidia-cosmos/cosmos-cookbook) | docs/·scripts/ 원본 |
| [Control Modalities](https://nvidia-cosmos.github.io/cosmos-cookbook/core_concepts/control_modalities/overview.html) | 03 노트의 원문 |
| [Prompt Guide — Reason 2](https://nvidia-cosmos.github.io/cosmos-cookbook/getting_started/prompt_guide/reason_guide.html) | Reason 프롬프트·샘플링 설정 |
| [cosmos-transfer2.5](https://github.com/nvidia-cosmos/cosmos-transfer2.5) · [cosmos-predict2.5](https://github.com/nvidia-cosmos/cosmos-predict2.5) · [cosmos-reason2](https://github.com/nvidia-cosmos/cosmos-reason2) | 모델 설치·추론 코드 (최신 명령은 여기가 기준) |
| [Cosmos 하드웨어 요구 사항](https://docs.nvidia.com/cosmos/latest/prerequisites.html) | 모델별 GPU 메모리 |
| [Cosmos 3](https://github.com/nvidia/cosmos) | 후속 플랫폼 |
