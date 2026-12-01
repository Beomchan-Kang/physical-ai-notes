---
title: "[실습] Isaac ROS 4.0 개발 환경 준비 (Ubuntu 24.04)"
aliases: [isaac-ros activate, isaac-ros CLI, ISAAC_ROS_WS, PeopleSemSegNet 설치]
category: 05_Tools-and-Platforms/NVIDIA-Stack/Isaac-ROS-Segmentation
level: 입문
status: growing
source: [개인 학습자료 6-2 Isaac ROS 개발 환경 준비 (PinkLAB)]
updated: 2026-12-01
---

# [실습] Isaac ROS 4.0 개발 환경 준비

> 순서: ① Docker + NVIDIA Container Toolkit → ② Isaac ROS CLI → ③ 컨테이너 들어가기 → ④ 실습 파일 → ⑤ 패키지 설치 → ⑥ 모델·엔진 → ⑦ 확인
> **컨테이너 밖(호스트)** 명령과 **컨테이너 안** 명령을 구분해서 친다. 프롬프트가 `admin@...:/workspaces/isaac_ros-dev$`이면 컨테이너 안이다.

## 공식 과정과 다른 점 (Isaac ROS 3.1 → 4.0)
| | 공식 DLI 과정 (Isaac ROS 3.1) | 이 실습 (Isaac ROS 4.0) |
|---|---|---|
| ROS 2 | Humble | **Jazzy** |
| 컨테이너 들어가기 | `isaac_ros_common` 저장소의 `run_dev.sh` | **`isaac-ros activate`** (CLI) |
| 패키지 | 소스에서 빌드 | **apt로 바로 설치** (빌드 없음) |
| 짝 Isaac Sim | 4.2 | **5.1** |

## ① Docker와 NVIDIA Container Toolkit (호스트, 처음 한 번)
- Docker 설치 명령과 각 줄의 뜻은 [[02_Install-Docker]] 1~4절과 같다 (학습자료는 예전 형식의 `docker.list` 줄을 쓰지만, 결과는 같다).
- 컨테이너에서 GPU를 쓰게 하는 **NVIDIA Container Toolkit**은 [[02_Install-Docker]] 6절. 학습자료는 `gpg`에 `--batch --yes`를 붙여, 다시 실행해도 "덮어쓸까요?" 질문 없이 진행되게 했다.
- **재부팅 후 확인:**
```bash
sudo reboot
```
```bash
docker run --rm --gpus all ubuntu nvidia-smi
```
→ GPU 이름이 든 표가 나오면 통과

## ② Isaac ROS CLI 설치 (호스트, 처음 한 번)
### 작업 폴더와 환경 변수
```bash
mkdir -p ~/nvidia_dli/isaac_ros-dev/src
echo '[ -f /.dockerenv ] || export ISAAC_ROS_WS="${HOME}/nvidia_dli/isaac_ros-dev/"' >> ~/.bashrc
source ~/.bashrc
```
| 조각 | 뜻 |
|---|---|
| `ISAAC_ROS_WS` | Isaac ROS가 **작업 폴더**를 찾는 환경 변수 이름 |
| `[ -f /.dockerenv ] \|\|` | `/.dockerenv` 파일은 **컨테이너 안에만** 있다. "그 파일이 있으면(=컨테이너 안이면) 뒤 명령을 건너뛴다"는 뜻. 컨테이너가 내 `~/.bashrc`를 그대로 읽기 때문에, 이게 없으면 컨테이너 안에서 없는 경로를 가리키게 된다 |
| `>> ~/.bashrc` | 파일 **끝에 추가** (`>`는 덮어쓰기이니 주의) |

### CLI 설치
```bash
k="/usr/share/keyrings/nvidia-isaac-ros.gpg"
curl -fsSL https://isaac.download.nvidia.com/isaac-ros/repos.key | sudo gpg --batch --yes --dearmor -o $k
f="/etc/apt/sources.list.d/nvidia-isaac-ros.list"
s="deb [signed-by=$k] https://isaac.download.nvidia.com/isaac-ros/release-4.0 noble main"
sudo touch $f && (grep -qxF "$s" $f || echo "$s" | sudo tee -a $f)
sudo apt-get update
pip install termcolor --break-system-packages
sudo apt-get install -y isaac-ros-cli
sudo isaac-ros init docker
```
| 줄 | 뜻 |
|---|---|
| `k=...`, `f=...`, `s=...` | 긴 경로·문장을 짧은 **변수**에 담아 두기 (`$k`로 꺼내 씀) |
| `curl ... repos.key \| sudo gpg --dearmor -o $k` | Isaac ROS 저장소의 **서명 키**를 받아 apt가 읽는 형식으로 저장 |
| `s="deb [signed-by=$k] .../release-4.0 noble main"` | apt 저장소 한 줄: **4.0** 버전, Ubuntu 24.04(**noble**)용 |
| `grep -qxF "$s" $f \|\| echo "$s" \| sudo tee -a $f` | 그 줄이 **이미 있으면 건너뛰고, 없으면 추가** (여러 번 실행해도 중복 안 됨) |
| `pip install termcolor --break-system-packages` | CLI가 쓰는 색깔 출력 라이브러리. Ubuntu 24.04의 PEP 668 제한을 풀고 설치 → [[04_Building-Images]] |
| `apt-get install -y isaac-ros-cli` | `isaac-ros` 명령 설치 |
| `sudo isaac-ros init docker` | CLI가 **Docker 방식**으로 개발 환경을 쓰도록 초기 설정 |

## ③ 컨테이너로 들어가기
```bash
isaac-ros activate
```
- 처음에는 **이미지(약 24.2 GB)**를 받는다. 오래 걸린다 (디스크 여유 확인: `df -h ~`).
- 프롬프트가 `admin@...:/workspaces/isaac_ros-dev$`로 바뀌면 **컨테이너 안**이다.
- `cp: cannot create ...`, `udev: unrecognized service` 줄은 무시해도 된다.
- **이 터미널을 닫으면 컨테이너가 지워진다** (`--rm`). 열어 둔다.

### 터미널을 더 열 때
새 터미널에서 또 `isaac-ros activate` → "Attaching to running container" → **같은 컨테이너**에 붙는다.

### 컨테이너와 호스트의 관계 (꼭 이해하기)
| 컨테이너 안 | 호스트 | 남나? |
|---|---|---|
| `/workspaces/isaac_ros-dev` | `~/nvidia_dli/isaac_ros-dev` | ✅ **같은 폴더** (볼륨). 모델·rosbag·내 코드는 여기에 둔다 |
| `apt`로 설치한 패키지 | — | ❌ 첫 터미널을 닫으면 사라짐 → 다시 들어오면 ⑤를 다시 |
| 네트워크 | `--network host` | 호스트의 Isaac Sim 토픽이 컨테이너에서 그대로 보인다 |
| `ROS_DOMAIN_ID` | 호스트 값을 넘겨받음 | Isaac Sim과 같은 번호 |

## ④ 실습 파일 받기
**컨테이너 밖** (새 터미널): 강사 배포 파일을 작업 폴더로 복사
```bash
cp ~/nvidia_dli/day06/labs/download_unet_assets.sh ~/nvidia_dli/day06/labs/mask_counter.py ~/nvidia_dli/isaac_ros-dev/
```
```bash
ls ~/nvidia_dli/isaac_ros-dev
```
**컨테이너 안**: 퀵스타트 자료(rosbag 등) 받기
```bash
bash download_unet_assets.sh
```
```bash
ls isaac_ros_assets/isaac_ros_unet
```
→ `quickstart.bag`(거리를 걷는 사람들 녹화, 3.5 MB), `quickstart_interface_specs.json`(입력 크기 안내) 등. 호스트 폴더에 저장되므로 컨테이너를 닫아도 남는다.
> 이 노트 저장소의 `code/mask_counter.py`는 학습자료의 같은 이름 파일을 **확장한 버전**(SLOW/GO 발행 포함)이다 → [[06_Mask-Counter-and-sim-time]]

## ⑤ 패키지 설치 (컨테이너 안, **들어올 때마다**)
```bash
sudo apt-get update
```
```bash
sudo apt-get install -y ros-jazzy-isaac-ros-unet ros-jazzy-isaac-ros-peoplesemseg-models-install ros-jazzy-isaac-ros-examples ros-jazzy-rqt-image-view
```
| 패키지 | 역할 |
|---|---|
| `ros-jazzy-isaac-ros-unet` | U-Net 분할 노드(디코더)와 launch 파일 |
| `ros-jazzy-isaac-ros-peoplesemseg-models-install` | PeopleSemSegNet을 받고 엔진을 만드는 스크립트 |
| `ros-jazzy-isaac-ros-examples` | 여러 예제를 조합하는 공용 launch (`launch_fragments`) |
| `ros-jazzy-rqt-image-view` | 이미지 토픽 보기 창 |
- 컨테이너 안에서는 비밀번호 없이 `sudo`가 된다. 강의 PC에서 46초.

## ⑥ 모델 받기·TensorRT 엔진 만들기 (컨테이너 안, **처음 한 번**)
```bash
ros2 run isaac_ros_peoplesemseg_models_install install_peoplesemsegnet_vanilla.sh --eula
```
```bash
ros2 run isaac_ros_peoplesemseg_models_install install_peoplesemsegnet_shuffleseg.sh --eula
```
- `Do you accept? [y/n]` → 약관을 읽고 `y` (모델 사용 약관 동의)
- 하는 일: ① NGC에서 **ONNX 모델**(119 MB) 받기 → ② **`trtexec`**로 이 GPU용 **엔진 `model.plan`** 만들기
- `&&&& PASSED`가 나오면 성공. 엔진은 호스트 폴더에 저장되어 **다음부터는 다시 만들지 않는다.**
- 이번 실습은 **vanilla**를 쓰고, **shuffleseg**는 6-5에서 비교한다.

## ⑦ 확인
```bash
ls isaac_ros_assets/models/peoplesemsegnet/
```
기대 출력:
```
deployable_quantized_vanilla_unet_onnx_v2.0   optimized_deployable_shuffleseg_unet_amr_v1.0
```
→ 준비 끝. 다음: [[04_Lab-rosbag]]

## 다음에 다시 들어올 때 (요약)
```bash
isaac-ros activate                                  # 호스트에서
```
```bash
sudo apt-get update && sudo apt-get install -y ros-jazzy-isaac-ros-unet ros-jazzy-isaac-ros-peoplesemseg-models-install ros-jazzy-isaac-ros-examples ros-jazzy-rqt-image-view
```
→ 모델·엔진·rosbag은 남아 있으므로 ⑥은 건너뛴다.

## 참고 자료
- Isaac ROS Getting Started: https://nvidia-isaac-ros.github.io/getting_started
- Isaac ROS U-Net 패키지 문서: https://nvidia-isaac-ros.github.io/repositories_and_packages/isaac_ros_image_segmentation/index.html
