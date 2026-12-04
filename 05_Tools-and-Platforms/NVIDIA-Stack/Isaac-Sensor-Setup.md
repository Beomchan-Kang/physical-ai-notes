---
title: Isaac Sim / Isaac Lab 센서 설정 (Ubuntu 24.04)
aliases: [Isaac 센서 설정, Isaac Lab sensors, CameraCfg, RayCasterCfg]
category: 05_Tools-and-Platforms/NVIDIA-Stack
level: 중급
status: growing
source:
  - Isaac Lab release/3.0.0 소스·문서 (installation.rst, quickstart.rst, scripts/tutorials/04_sensors)
updated: 2026-11-29
---

# Isaac Sim / Isaac Lab 센서 설정

> **기준 버전**: Isaac Lab **3.0** (`release/3.0.0` 브랜치) ↔ Isaac Sim **6.2**, Python 3.12
> Isaac Lab 2.x(Isaac Sim 4.5~5.1)와는 실행 방법과 API가 많이 다르다. 2.x 예제를 볼 때는 버전을 먼저 확인한다. → [[08_Tag]]

## 0. 준비: Ubuntu 24.04 설치 체크리스트

| 항목 | 요구 사항 (Isaac Lab 3.0 문서 기준) | 확인 명령 |
|---|---|---|
| OS | Ubuntu 22.04 이상 (24.04 OK) | `lsb_release -a` |
| GPU | NVIDIA, CUDA Compute 7.5(Turing) 이상. Isaac Sim 사용 시 **RTX GPU, VRAM 16 GB+** 권장 | `nvidia-smi` |
| 드라이버 | **580.65.06 이상** | `nvidia-smi` 첫 줄 |
| RAM | Isaac Sim 사용 시 32 GB 이상 권장 | `free -h` |
| Python | 3.12 (uv가 알아서 관리) | — |

```bash
# 1. 드라이버 확인 (580 미만이면 업데이트)
nvidia-smi
ubuntu-drivers devices            # 추천 드라이버 확인
sudo ubuntu-drivers install       # 추천 드라이버 설치 → 재부팅

# 2. uv 설치 (Isaac Lab 3.0은 uv로 환경을 관리한다)
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc
uv --version

# 3. Isaac Lab 받기 (버전 고정)
cd ~
git clone -b release/3.0.0 https://github.com/isaac-sim/IsaacLab.git
cd IsaacLab

# 4. 동작 확인 (Newton 물리 + 가벼운 뷰어, Isaac Sim 없이도 동작)
uv run isaaclab train --task Isaac-Cartpole --num_envs 16 --viz newton_gl physics=newton_mjwarp
```
- 처음 실행할 때 uv가 필요한 패키지를 자동으로 내려받는다. 시간이 꽤 걸린다.
- **Isaac Sim(RTX 렌더링, PhysX)**이 필요한 작업은 `--extra isaacsim`을 붙인다. 카메라 렌더링이 여기에 해당한다.
  ```bash
  uv run --extra isaacsim isaaclab --editor     # Isaac Sim 에디터(GUI) 열기
  ```

## 1. 방법 ① Isaac Sim GUI에서 센서 달기 (눈으로 확인할 때)

1. 에디터 실행: `uv run --extra isaacsim isaaclab --editor`
2. 로봇 불러오기: Content 브라우저에서 로봇 USD를 끌어다 놓거나 **File → Import**(URDF/MJCF) → [[90_Using-Robot-Repos]]
3. Stage 패널에서 센서를 붙일 **링크(prim)**를 선택한다. 예: `torso_link`, `head_link`
4. 상단 메뉴 **Create → Sensors**에서 센서를 고른다.
   - **Camera and Depth Sensors**: 일반 카메라, 제조사별 깊이 카메라 모델 (RealSense 등)
   - **RTX Lidar**: 제조사별 LiDAR 프리셋
   - **IMU Sensor**, **Contact Sensor**
   - 메뉴 이름과 위치는 Isaac Sim 버전에 따라 조금씩 다르다.
5. 만든 센서 prim을 링크 **아래(자식)**로 옮겨야 로봇과 함께 움직인다. Property 패널에서 위치·회전을 조정한다.
6. Viewport 왼쪽 위 카메라 메뉴에서 방금 만든 카메라로 시점을 바꿔 확인한다.
7. **File → Save As**로 USD를 저장하면 센서가 포함된 로봇 모델이 된다.

> GUI는 확인용으로 좋지만, **학습(수천 개 환경 병렬)**에는 아래 방법 ②(코드 설정)를 쓴다.

## 2. 방법 ② Isaac Lab 코드로 센서 달기 (학습·재현용)

### 핵심 개념
| 항목 | 의미 |
|---|---|
| `prim_path` | 센서를 붙일 위치. `{ENV_REGEX_NS}`는 병렬 환경마다 자동으로 바뀐다 (`/World/envs/env_0`, `env_1`, …) |
| `update_period` | 측정 주기[초]. `0.0` = 매 물리 스텝. 카메라 `1/30` = 30 Hz |
| `offset` | 부모 링크 기준 위치(`pos`)와 회전(`rot`, 쿼터니언) |
| `convention` (카메라) | 좌표 규약. `"ros"`(광축 = +Z, ROS 카메라 규약), `"opengl"`, `"world"` |
| `data_types` (카메라) | 받을 데이터 종류 (아래 표) |
| `mesh_prim_paths` (RayCaster) | 광선이 맞을 **정적 메시** 목록. 여기 없는 물체(다른 로봇, 움직이는 상자)는 **안 보인다** → 움직이는 물체까지 보려면 `MultiMeshRayCasterCfg` |
| `ray_alignment` (RayCaster) | `"base"`(몸 회전을 따라감, LiDAR), `"yaw"`(수평 유지, 높이 스캐너), `"world"` |
| `debug_vis` | 광선·접촉점을 화면에 표시 |

### 카메라 `data_types`
| 값 | 출력 |
|---|---|
| `"rgb"`, `"rgba"` | 컬러 영상 |
| `"distance_to_image_plane"` (= `"depth"`) | 깊이 (카메라 평면까지 거리) |
| `"distance_to_camera"` | 카메라 중심까지 거리 |
| `"normals"`, `"motion_vectors"` | 표면 법선, 움직임 벡터 |
| `"semantic_segmentation"`, `"instance_segmentation"`, `"instance_id_segmentation_fast"` | 분할 라벨 |
| `"bounding_box_2d_tight"`, `"bounding_box_2d_loose"`, `"bounding_box_3d"` (+`_fast`) | 바운딩 박스 |

### 센서 클래스 한눈에
| 클래스 | 용도 |
|---|---|
| `CameraCfg` | 일반 RTX 카메라 (환경 수가 적을 때) |
| `TiledCameraCfg` | **수천 개 환경의 카메라를 한 번에** 렌더링 (비전 RL 학습용) |
| `RayCasterCfg` + `patterns.LidarPatternCfg` / `GridPatternCfg` / `BpearlPatternCfg` | LiDAR, 높이 스캐너 |
| `RayCasterCameraCfg` | 렌더링 없이 빠른 깊이 카메라 |
| `MultiMeshRayCasterCfg` | 움직이는 여러 메시까지 맞는 레이캐스터 |
| `ImuCfg` | IMU |
| `ContactSensorCfg` | 접촉력 (로봇 spawn에 `activate_contact_sensors=True` 필요) |
| `FrameTransformerCfg` | 링크 간 상대 위치 추적 |
| `JointWrenchSensorCfg` | 관절 힘·토크 |

### 예제: G1 휴머노이드에 센서 5종 달기
📄 코드: [examples/humanoid_sensors.py](examples/humanoid_sensors.py) · 실행: `./run_isaaclab.sh humanoid_sensors.py` (범용 실행기 [examples/run_isaaclab.sh](examples/run_isaaclab.sh), 단축 스크립트 `run_humanoid_sensors.sh`도 동작)
> 같은 폴더의 다른 예제: `amr_sensors.py`(물류 AMR, [[AMR-Sensors]]), `pd_gain_sweep.py`·`cartpole_lqr.py`(제어, [[90_Isaac-Control]]), `fk_check.py`·`ik_circle.py`(기구학, [[90_Isaac-Kinematics]]), `robot_anatomy_inspect.py`(로봇 구성, [[90_Isaac-Robot-Anatomy]])
Isaac Lab 공식 튜토리얼 `scripts/tutorials/04_sensors/add_sensors_on_robot.py`(ANYmal-C 사족보행)를 **Unitree G1 휴머노이드**용으로 바꾼 것이다.

| 센서 | 설정 | 실제 G1 대응 |
|---|---|---|
| `head_camera` | `CameraCfg`, 640×480, 30 Hz, RGB + 깊이, 수평 화각 약 87°, 0.1~10 m | 머리 깊이 카메라 |
| `head_lidar` | `RayCasterCfg` + `LidarPatternCfg(32채널, 수직 -7°~52°, 수평 360°, 1°)`, 10 Hz | 머리 3D LiDAR (MID-360 계열 화각) |
| `height_scanner` | `GridPatternCfg(0.1 m 간격, 1.6×1.0 m)` | 보행 정책용 지형 높이 |
| `imu` | `ImuCfg` on `torso_link` | 몸통 IMU |
| `foot_contact` | `ContactSensorCfg` on `.*_ankle_roll_link` | 발 접촉 |

핵심 부분:
```python
from isaaclab.sensors import CameraCfg, ContactSensorCfg, ImuCfg, RayCasterCfg, patterns
from isaaclab_assets.robots.unitree import G1_MINIMAL_CFG

HEAD_LINK = "{ENV_REGEX_NS}/Robot/torso_link"   # G1은 머리가 torso_link에 고정되어 있다

head_camera = CameraCfg(
    prim_path=f"{HEAD_LINK}/head_cam",
    update_period=1.0 / 30.0,
    height=480, width=640,
    data_types=["rgb", "distance_to_image_plane"],
    spawn=sim_utils.PinholeCameraCfg(focal_length=1.93, horizontal_aperture=3.68, clipping_range=(0.1, 10.0)),
    offset=CameraCfg.OffsetCfg(pos=(0.08, 0.0, 0.43), rot=(0.5, -0.5, 0.5, -0.5), convention="ros"),
)
head_lidar = RayCasterCfg(
    prim_path=HEAD_LINK,
    update_period=0.1,
    offset=RayCasterCfg.OffsetCfg(pos=(0.0, 0.0, 0.50)),
    ray_alignment="base",
    pattern_cfg=patterns.LidarPatternCfg(
        channels=32, vertical_fov_range=(-7.0, 52.0), horizontal_fov_range=(-180.0, 180.0), horizontal_res=1.0),
    max_distance=40.0,
    mesh_prim_paths=["/World/defaultGroundPlane"],
)
imu = ImuCfg(prim_path="{ENV_REGEX_NS}/Robot/torso_link")
foot_contact = ContactSensorCfg(prim_path="{ENV_REGEX_NS}/Robot/.*_ankle_roll_link",
                                history_length=3, track_air_time=True)
```
- 화각 계산: $\text{HFOV} = 2\arctan\left(\frac{\text{aperture}/2}{f}\right) = 2\arctan\left(\frac{3.68/2}{1.93}\right) \approx 87°$
- 데이터 읽기: `scene["head_camera"].data.output["rgb"]`, `scene["imu"].data.ang_vel_b.torch`, `scene["head_lidar"].data.ray_hits_w.torch`, `scene["foot_contact"].data.net_normal_forces_w.torch`
- ⚠️ 머리 위치 `pos`는 **대략값**이다. Isaac Sim Stage 패널에서 링크 위치를 보고 조정한다.
- ⚠️ 이 예제에는 보행 정책이 없어서, 기본 자세를 유지하다가 **결국 넘어진다.** 센서 데이터 확인용이다.

### 실행 (Ubuntu 24.04 터미널)
```bash
# 이 노트 저장소 받기 (처음 한 번)
cd ~
git clone https://github.com/Beomchan-Kang/physical-ai-notes.git
cd physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/examples
chmod +x run_humanoid_sensors.sh      # 실행 권한 (처음 한 번)

./run_humanoid_sensors.sh                    # GUI로 보기
./run_humanoid_sensors.sh --save_images      # 머리 카메라 RGB/깊이 이미지를 ./outputs 에 저장
./run_humanoid_sensors.sh --headless         # 창 없이 (SSH 원격 접속 등)
ISAACLAB_DIR=/data/IsaacLab ./run_humanoid_sensors.sh   # Isaac Lab 위치가 다를 때
```
스크립트가 하는 일: uv와 Isaac Lab 폴더, `nvidia-smi`를 확인한 뒤 Isaac Lab 폴더에서 다음을 실행한다.
`uv run --extra isaacsim python <예제경로>/humanoid_sensors.py --viz kit`

### 자주 만나는 문제
| 증상 | 해결 |
|---|---|
| `nvidia-smi` 없음 / 드라이버 낮음 | `sudo ubuntu-drivers install` 후 재부팅 (580.65.06 이상) |
| GPU 메모리 부족 (CUDA OOM) | `--num_envs` 줄이기, 카메라 해상도 낮추기, 다른 GPU 프로그램 종료 |
| 카메라 이미지가 검다 | 조명 확인(`DomeLightCfg`), 첫 몇 스텝은 렌더링이 준비 중일 수 있음 |
| LiDAR에 상자가 안 찍힌다 | `RayCasterCfg`는 `mesh_prim_paths`의 정적 메시만 맞는다 → `MultiMeshRayCasterCfg` 사용 |
| 예전 예제의 `./isaaclab.sh -p ...`가 안 된다 | 2.x 방식이다. 3.0은 `uv run ...` |
| SSH에서 창이 안 뜬다 | `--headless`로 실행하고 `--save_images`로 결과를 파일로 확인 |

## 3. Isaac Lab 2.x를 써야 할 때 (참고)
Isaac Sim 5.x 환경이 이미 있거나 2.x 기반 예제를 따라 할 때:
```bash
git clone -b v2.3.2 https://github.com/isaac-sim/IsaacLab.git IsaacLab-2.3   # 태그는 git tag 로 확인
cd IsaacLab-2.3
./isaaclab.sh --install
./isaaclab.sh -p scripts/tutorials/04_sensors/add_sensors_on_robot.py --enable_cameras
```
- 2.x와 3.0의 주요 차이: 실행 방식(`isaaclab.sh` → `uv run`), 시뮬레이터 시작(`AppLauncher` → `launch_simulation`), 데이터 접근(`.data.xxx` → `.data.xxx.torch`)
- 2.x 설치 세부 사항은 해당 태그의 문서를 따른다.

## 연결된 개념
- [[Humanoid-Sensors]]: 실제 휴머노이드 센서 구성
- [[Vision-Sensors]]: 센서 원리와 출력 이미지
- [[90_Using-Robot-Repos]]: 로봇 모델 가져오기
- [[Isaac-Lab]], [[Isaac-Sim]]
