---
title: 물류 AMR의 센서 구성
aliases: [AMR, AGV, 물류 로봇 센서, Safety LiDAR, 안전 필드]
category: 02_Robotics-Core/Perception
level: 입문~중급
status: growing
source:
  - 산업 표준·제품 일반 자료 (ISO 3691-4, IEC 61496-3, ISO 13849)
  - NVIDIA Isaac Sim 문서 (Nova Carter 센서 구성)
  - 예시 이미지: scripts/render_amr_sensors.py 로 직접 생성한 2D 시뮬레이션
updated: 2026-11-29
---

# 물류 AMR의 센서 구성

## 한 줄 요약
물류 AMR(Autonomous Mobile Robot)은 **① 사람을 다치게 하지 않는 안전 센서**, **② 내 위치를 아는 위치 추정 센서**, **③ 장애물과 화물을 보는 인지 센서**를 조합한다. 휴머노이드와 가장 큰 차이는 **"인증된 안전 센서"가 필수**라는 점이다.
→ 센서 원리: [[Vision-Sensors]] · 휴머노이드와 비교: [[Humanoid-Sensors]]

## 1. AGV vs AMR, 그리고 물류 로봇의 종류
| 구분 | AGV (Automated Guided Vehicle) | AMR (Autonomous Mobile Robot) |
|---|---|---|
| 길 찾기 | **정해진 길**(바닥 자기 테이프, QR 격자, 반사판)을 따라감 | **지도를 만들고 스스로 경로 계획**, 장애물을 돌아감 |
| 장애물을 만나면 | 멈추고 기다림 | 우회 경로를 찾음 |
| 변경 | 레이아웃이 바뀌면 테이프·마커 재시공 | 지도만 수정 |
| 주 센서 | 자기 센서, 바닥 카메라, 반사판용 레이저 | **2D/3D LiDAR SLAM**, 3D 카메라 |

| 물류 로봇 형태 | 하는 일 | 특징적인 센서 |
|---|---|---|
| 선반 운반형 (Goods-to-Person) | 선반 밑으로 들어가 들어 올려 작업자에게 운반 | 바닥 QR/피듀셜 카메라, 선반 인식 카메라(위쪽) |
| 토트/박스 운반형 | 상자·토트를 싣고 이동 | 2D 안전 LiDAR, 3D 카메라 |
| 피킹 보조 협업형 | 작업자를 따라다니며 피킹을 도움 | 사람 인식 카메라, 터치스크린 |
| AMR 지게차 (Autonomous Forklift) | 팔레트를 들어 옮김 | **포크 높이의 3D 카메라(팔레트 구멍 인식)**, 3D LiDAR, 하중 센서 |
| 견인형 (Tugger) | 카트 여러 대를 끌고 감 | 후방 LiDAR, 연결 감지 센서 |
| 분류(Sorter) 로봇 | 소포를 목적지 슈트에 떨어뜨림 | 바닥 마커 카메라, 바코드 스캐너 |

## 2. 몸의 어디에 무엇이 달리나

![AMR layout](images/amr_01_layout_scan.png)

```
            ┌──────── 상단: 3D 카메라(높이 장애물), 경광등, (3D LiDAR) ────────┐
     [LiDAR]●────────────────────────────────────────────┐
            │  ← 앞                                       │      ● 대각선 모서리 2D 안전 LiDAR 2개 = 360° 감시
            │      바퀴 엔코더 + IMU (주행 거리계)          │      ■ 범퍼(접촉 스위치), 비상정지 버튼
            │      바닥 카메라(QR/마커), 클리프 센서         │
            └────────────────────────────────────────────●[LiDAR]
```

| 센서 | 위치 | 하는 일 | 대표 예 |
|---|---|---|---|
| **2D 안전 LiDAR (Safety Laser Scanner)** | 앞·뒤 대각선 모서리, 바닥 위 약 0.2 m | **보호 필드 침입 시 정지**, SLAM에도 사용 | SICK microScan3, Keyence SZ, Pilz |
| 2D/3D 내비게이션 LiDAR | 상단 또는 전면 | SLAM, 위치 추정 | Hesai XT32, Livox MID-360, RPLIDAR |
| **3D 카메라 (ToF/스테레오)** | 앞쪽 상단 | 2D LiDAR가 못 보는 **튀어나온 장애물**, 낮은 물체, 팔레트 | RealSense, Orbbec, ifm O3R |
| 바퀴 엔코더 | 구동 모터 | 이동 거리·속도 (오도메트리) | — |
| **IMU** | 차체 | 회전량 보정, 충돌·기울기 감지 | — |
| 범퍼 / 비상정지(E-stop) | 차체 둘레 | 마지막 물리적 안전장치 | — |
| 바닥 카메라 | 차체 아래 | QR·피듀셜 격자 위치, 라인 추종 | — |
| 클리프(낭떠러지) 센서 | 아래쪽 | 도크·계단 추락 방지 | 적외선 거리 센서 |
| 초음파 | 둘레 | 유리·투명 물체 근접 감지 | — |
| 하중·적재 센서 | 상판 | 짐이 실렸는지, 무게 | 로드셀, 광전 센서 |

## 3. 핵심 ①: 안전 (Safety) — 물류 AMR에서 가장 중요
### 보호 필드와 경고 필드
안전 LiDAR에는 **영역(필드)**을 미리 설정한다. 이 영역 안에 무엇이 들어오면 인증된 신호(OSSD)가 나가 로봇을 멈춘다.
| 필드 | 들어오면 |
|---|---|
| **보호 필드 (Protective field)** | **즉시 정지** (안전 기능, 인증 필요) |
| **경고 필드 (Warning field)** | 감속, 경고음 (일반 기능) |

### 속도에 따라 필드 크기를 바꾼다 (Field switching)
빨리 달릴수록 멈추는 데 필요한 거리가 길다.
$$d_{stop} = v \cdot t_{response} + \frac{v^2}{2 a_{brake}} + \text{margin}$$

![field switching](images/amr_02_safety_fields.png)

**계산 예** (응답 0.3 s, 제동 1.0 m/s², 여유 0.2 m):
| 속도 | 계산 | 보호 필드 길이 |
|---|---|---|
| 0.3 m/s | 0.09 + 0.045 + 0.2 | **0.34 m** |
| 1.0 m/s | 0.3 + 0.5 + 0.2 | **1.00 m** |
| 2.0 m/s | 0.6 + 2.0 + 0.2 | **2.80 m** |
→ 속도가 2배가 되면 제동 거리는 **4배**(v²)다. 그래서 사람이 많은 구역에서는 속도를 제한한다.

### 관련 표준 (키워드로 기억)
| 표준 | 내용 |
|---|---|
| **ISO 3691-4** | 무인 산업용 차량(AGV/AMR)의 안전 요구사항 |
| **IEC 61496-3** | 안전 레이저 스캐너 같은 능동 광전 보호 장치 |
| **ISO 13849-1** | 안전 관련 제어 시스템의 성능 수준 (PL d 등) |
| ANSI/RIA R15.08 | 미국의 산업용 이동 로봇 안전 표준 |
> 일반 카메라·딥러닝 인식은 아직 대부분 **안전 기능으로 인증받지 못한다.** 그래서 "인식은 AI로, 정지는 인증된 안전 LiDAR로" 나눠 맡긴다.

## 4. 핵심 ②: 위치 추정 (Localization)
| 방법 | 원리 | 장점 | 단점 |
|---|---|---|---|
| 바퀴 오도메트리 + IMU | 바퀴 회전과 회전 각속도를 적분 | 빠르고 항상 동작 | **오차가 계속 쌓인다 (드리프트)** |
| **LiDAR SLAM / AMCL** | 스캔을 지도와 맞춰 위치 보정 | 시설 변경 없음, cm 수준 | 넓고 특징 없는 공간·자주 바뀌는 선반 배치에 약함 |
| 반사판 (Reflector) 레이저 | 벽의 반사판 위치로 삼각측량 | 매우 정확(mm 수준) | 반사판 설치 필요 (AGV 지게차에 흔함) |
| 바닥 QR/피듀셜 격자 | 바닥 마커를 카메라로 읽음 | 단순·정확, 대규모 로봇군 | 바닥 시공, 정해진 격자로만 이동 |
| 자기 테이프 / RFID | 바닥 테이프·태그를 따라감 | 아주 단순 | 경로가 고정 |

![odometry drift](images/amr_03_odometry_drift.png)

- 약 100 m를 달리자 오도메트리만 쓴 위치(빨강 점선)는 **약 2 m** 틀어졌다. LiDAR로 보정한 위치(파랑)는 cm 수준을 유지한다.
- 실제 시스템은 둘을 **센서 퓨전**한다. 오도메트리+IMU를 EKF로 합쳐 부드러운 위치를 얻고, LiDAR(AMCL)로 드리프트를 주기적으로 잡는다. ROS 2에서는 `robot_localization`, Nav2 `AMCL`을 쓴다. → [[Kalman-Filter]], [[SLAM]]

### 지도 만들기 (Occupancy Grid Mapping)

![occupancy map](images/amr_04_occupancy_map.png)

- 같은 스캔 데이터로 만든 지도다. **틀린 위치로 그리면(왼쪽)** 선반이 번지고 벽이 겹친다. 위치를 보정하며 그리면(오른쪽, SLAM) 깨끗한 지도가 된다.
- 셀마다 "비어 있음/차 있음" 확률을 저장한다. LiDAR 광선이 지나간 셀은 비어 있음, 광선이 끝난 셀은 차 있음으로 갱신한다(log-odds).

## 5. 핵심 ③: 장애물·화물 인지
### 2D LiDAR만으로는 부족한 이유

![overhang](images/amr_05_overhang_side.png)

- 2D LiDAR는 **한 높이(약 0.2 m)의 평면**만 본다. 테이블 상판, 들어 올린 지게차 포크, 선반에서 튀어나온 상자를 놓친다.
- 짐을 높이 실은 AMR은 그 높이에서 부딪힌다 → **3D 카메라를 위쪽에 추가**한다.

| 인지 과제 | 센서 | 방법 |
|---|---|---|
| 튀어나온·낮은 장애물 | 3D ToF/스테레오 카메라 | 포인트 클라우드 → 높이별 장애물 맵 (Nav2 voxel layer) |
| 사람 인식 (감속·우회) | RGB 카메라 + AI | 사람 검출 → 경고 필드 확대 |
| 팔레트 구멍 찾기 (지게차) | 포크 높이의 3D 카메라 | 포인트 클라우드에서 팔레트 정면 패턴 찾기 |
| 선반·카트 도킹 | 카메라 + 마커(AprilTag), LiDAR | 마커나 다리 위치로 정밀 정렬 |
| 바닥의 물·검은 테이프 | 3D 카메라 (주의: ToF가 오인식) | 다중 센서 확인 |

## 6. 레퍼런스 플랫폼 예: NVIDIA Nova Carter
NVIDIA가 Isaac ROS 개발용으로 공개한 AMR 레퍼런스 로봇이다. Isaac Sim에 **센서가 다 붙은 USD 모델**로 들어 있다.
| 센서 | 구성 (Isaac Sim 문서 기준) |
|---|---|
| 3D LiDAR | Hesai XT32 ×1 (360°, 32채널) |
| 2D LiDAR | Slamtec RPLIDAR S2E ×2 (앞·뒤) |
| 스테레오 카메라 | Leopard Imaging Hawk ×4 |
| 어안 카메라 | Leopard Imaging Owl ×4 |
| 기타 | IMU, Jetson AGX Orin |

## 7. 기능별 센서 조합 요약
| 기능 | 주 센서 | 보조 | 소프트웨어 |
|---|---|---|---|
| 안전 정지 | 안전 LiDAR (인증) | 범퍼, E-stop | 안전 PLC / 스캐너 내부 로직 |
| 위치 추정 | LiDAR | 오도메트리, IMU, (QR) | AMCL, SLAM Toolbox, robot_localization |
| 경로 계획·회피 | LiDAR + 3D 카메라 | 초음파 | Nav2 (costmap, planner, MPPI controller) → [[05_MPC]] |
| 도킹·화물 | 3D 카메라, 마커 | 하중 센서 | 포인트 클라우드 처리, AprilTag |

---

## 8. Isaac Sim/Lab에서 해 보기

### 8-1. Isaac Sim GUI: 레퍼런스 AMR과 창고 불러오기
```bash
cd ~/IsaacLab
uv run --extra isaacsim isaaclab --editor          # Isaac Sim 에디터 실행
```
1. Content 브라우저에서 **Isaac Assets → Robots → Carter**(Nova Carter) USD를 Stage로 끌어다 놓는다.
2. 창고 환경: **Isaac Assets → Environments → Simple Warehouse** 같은 창고 USD를 불러온다. 이름은 버전마다 조금 다르다.
3. 센서 직접 추가: Stage에서 차체 링크 선택 → **Create → Sensors → RTX Lidar** → 제조사 프리셋(예: Slamtec RPLIDAR S2E, Hesai XT32)
4. ▶ Play를 누르고 Viewport의 센서 시각화(포인트 클라우드)를 켜서 확인한다.
5. ROS 2와 연결해 Nav2로 주행하는 것은 Isaac Sim 문서의 **ROS 2 Navigation 튜토리얼**을 따른다 → [[ROS2]], [[Isaac-ROS]]

### 8-2. Isaac Lab 코드: `amr_sensors.py`
상자 모양 AMR이 창고 통로(선반 4개, 팔레트, 벽)를 달리는 예제다.
| 센서 | 설정 | 실제 대응 |
|---|---|---|
| `front_lidar` | `MultiMeshRayCasterCfg` + `LidarPatternCfg(channels=1, 수평 -135°~135°, 0.5°)`, 25 Hz | 2D 안전 LiDAR (270°) |
| `depth_cam` | `MultiMeshRayCasterCameraCfg` 160×120, 최대 4 m | 3D ToF 카메라 |
| `imu` | `ImuCfg` | 차체 IMU |

이 노트 3절의 **안전 필드 로직**을 그대로 코드로 넣었다. 팔레트가 경고 필드에 들어오면 0.3 m/s로 감속하고, 보호 필드에 들어오면 정지한다.
```python
def safety_speed(ranges, angles, v_cmd):
    stop = v_cmd * 0.3 + v_cmd**2 / (2 * 1.0) + 0.2   # 3절의 정지 거리 공식
    warn = stop + 1.5
    x, y = ranges * torch.cos(angles), ranges * torch.sin(angles)
    in_lane = (x > 0) & (y.abs() < 0.5) & torch.isfinite(ranges)   # 차체 폭 1.0 m 앞 직사각형
    d = x[in_lane].min()
    if d < stop: return 0.0, "PROTECTIVE -> STOP"
    if d < warn: return 0.3, "WARNING -> slow"
    return v_cmd, "clear"
```
실행 (Ubuntu):
```bash
cd ~/physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/examples
./run_isaaclab.sh amr_sensors.py                       # GUI: 광선(debug_vis)이 보인다
./run_isaaclab.sh amr_sensors.py --speed 2.0           # 빠르게 → 보호 필드가 길어져 더 일찍 멈춤
./run_isaaclab.sh amr_sensors.py --headless            # 창 없이
# 결과: outputs/amr_scan_XXXXX.png (LiDAR 극좌표 스캔 + 깊이 영상), 터미널에 속도·필드 상태 출력
```
- 왜 `RayCasterCfg`가 아니라 `MultiMeshRayCasterCfg`인가: 기본 RayCaster는 **메시 하나**(주로 바닥)만 맞는다. 선반·팔레트처럼 여러 물체를 보려면 Multi-mesh 버전을 쓴다 → [[Isaac-Sensor-Setup]]
- 해 볼 것:
  1. `--speed`를 0.5, 1.0, 2.0으로 바꾸며 정지 위치를 비교한다 (2절의 계산 예와 같은지).
  2. 팔레트 높이를 0.15 m → 0.9 m로 올리고 LiDAR 높이(0.2 m)보다 위에 띄워 보면, LiDAR는 못 보고 깊이 카메라만 본다 (5절 그림).
  3. 속도 명령을 [[05_MPC]]의 MPC 코드로 바꿔, 필드 상태에 따라 속도 제약이 바뀌게 만든다.

## 연결된 개념
- [[Vision-Sensors]] · [[Humanoid-Sensors]] · [[Isaac-Sensor-Setup]]
- [[SLAM]] · [[Kalman-Filter]] · [[Motion-Planning]] · [[05_MPC]]

## 참고 자료
- NVIDIA Isaac Sim — Nova Carter: https://docs.isaacsim.omniverse.nvidia.com/5.1.0/assets/nova_carter_landing_page.html
- Nova Carter 하드웨어 (ROS Wiki): https://mirror.umd.edu/roswiki/Robots(2f)NovaCarter.html
- 예시 그림 생성: [scripts/render_amr_sensors.py](scripts/render_amr_sensors.py) — `.venv/bin/python 02_Robotics-Core/Perception/scripts/render_amr_sensors.py`
