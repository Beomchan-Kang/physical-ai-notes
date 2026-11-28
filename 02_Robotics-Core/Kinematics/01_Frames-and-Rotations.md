---
title: 좌표계와 회전 표현 (Frames & Rotations)
aliases: [Coordinate Frame, 좌표 변환, 회전 행렬, 쿼터니언, Euler, Homogeneous Transform, SE(3)]
category: 02_Robotics-Core/Kinematics
level: 입문
status: growing
updated: 2026-11-29
---

# 좌표계와 회전 표현

## 한 줄 요약
로봇의 모든 위치·자세는 **"어느 좌표계에서 본 값인지"**가 함께 있어야 의미가 있다. 좌표계 사이의 관계는 **동차 변환 행렬 T(회전 R + 이동 p)**로 표현하고, 곱해서 이어 붙인다.

## 1. 로봇에서 자주 쓰는 좌표계
| 기호 | 이름 | 예 |
|---|---|---|
| {W} | World (세계) | 시뮬레이션 원점, 창고 지도 원점 |
| {B} | Base (로봇 베이스) | 로봇 팔 바닥, AMR 차체 중심, 휴머노이드 골반 |
| {E} | End-effector (손끝) | 그리퍼 중심(TCP) |
| {C} | Camera | 카메라 광학 중심 |
| {O} | Object | 집을 물체 |

> 표기 규칙: $^{A}T_{B}$ = **"A에서 본 B"**의 위치와 자세. 코드에서는 `T_AB` 또는 `T_A_B`로 쓴다.

## 2. 동차 변환 행렬 (Homogeneous Transform)
$$^{A}T_{B} = \begin{bmatrix} R & p \\ 0 & 1 \end{bmatrix} \in SE(3), \qquad ^{A}p = {}^{A}T_{B}\ {}^{B}p$$
- R (3×3): 회전, p (3×1): 이동. 이 둘을 묶어 **포즈(pose)**라고 한다.
- **이어 붙이기**: $^{W}T_{E} = {}^{W}T_{B}\ {}^{B}T_{E}$ — 아래첨자와 위첨자가 "맞물리게" 곱한다.
- **역변환**: $(^{A}T_{B})^{-1} = {}^{B}T_{A} = \begin{bmatrix} R^T & -R^T p \\ 0 & 1\end{bmatrix}$

### 예제 1: 평면에서 손으로 계산하기

![frames](images/kin_01_frames.png)

- 베이스 {B}가 세계에서 (1.0, 0.5)에 30° 돌아 있다.
- 손끝 {E}는 베이스에서 (0.6, 0.2)에 45° 돌아 있다.
- 세계에서 본 손끝 위치:
$$\begin{bmatrix}1.0\\0.5\end{bmatrix} + \begin{bmatrix}\cos30° & -\sin30°\\ \sin30° & \cos30°\end{bmatrix}\begin{bmatrix}0.6\\0.2\end{bmatrix} = \begin{bmatrix}1.0 + 0.520 - 0.100\\ 0.5 + 0.300 + 0.173\end{bmatrix} = \begin{bmatrix}1.420\\0.973\end{bmatrix}$$
- 자세는 30° + 45° = **75°**

### 예제 2: 카메라로 본 물체를 로봇 좌표로 (Hand-eye)
카메라가 물체를 $^{C}p_{O}$ = (0.1, 0.0, 0.5)에서 봤다. 로봇이 집으려면 베이스 좌표가 필요하다.
$$^{B}p_{O} = {}^{B}T_{C}\ {}^{C}p_{O}$$
- $^{B}T_{C}$(카메라가 베이스의 어디에 달렸나)를 구하는 일이 **카메라 외부 캘리브레이션(Hand-eye calibration)**이다 → [[Camera-Model]]

## 3. 회전을 표현하는 4가지 방법
| 방법 | 숫자 개수 | 장점 | 단점 | 주로 쓰는 곳 |
|---|---|---|---|---|
| **회전 행렬 R** | 9 | 곱하기만 하면 됨, 계산에 편함 | 숫자가 많고 직관적이지 않음 | 내부 계산 |
| **오일러 각 (roll, pitch, yaw)** | 3 | 사람이 이해하기 쉬움 | **짐벌 락**, 회전 순서(XYZ/ZYX)마다 값이 다름 | UI, 설정 파일, 드론 자세 표시 |
| **축-각 (Axis-angle) / 회전 벡터** | 3~4 | 물리적 의미가 명확(이 축으로 이만큼) | 보간이 불편 | 자세 오차 계산, IK |
| **쿼터니언 (Quaternion)** | 4 | 짐벌 락 없음, 부드러운 보간(slerp), 효율적 | 직관적이지 않음, **순서 규약 주의** | 시뮬레이터, ROS, 게임 엔진 |

### 짐벌 락 (Gimbal lock)
- ZYX 오일러 각에서 **pitch = ±90°**가 되면 roll과 yaw가 같은 축을 돌리게 된다. 그러면 자유도 하나가 사라진다.
- 예: 드론이 수직으로 서면 roll과 yaw를 구분할 수 없다. 그래서 내부 계산은 쿼터니언으로 한다.

### 쿼터니언 기초
$$q = (x, y, z, w) = \left(\mathbf{u}\sin\frac{\theta}{2},\ \cos\frac{\theta}{2}\right) \quad (\mathbf{u}: \text{단위 회전축},\ \theta: \text{회전각})$$
| 회전 | 쿼터니언 (x, y, z, w) |
|---|---|
| 회전 없음 | (0, 0, 0, **1**) |
| z축 90° | (0, 0, 0.707, 0.707) |
| x축 180° (그리퍼가 아래를 봄) | (1, 0, 0, 0) |
| y축 90° | (0, 0.707, 0, 0.707) |
- **q와 −q는 같은 회전**이다. 부호가 바뀌어도 놀라지 않는다.
- 두 회전 합성 = 쿼터니언 곱 $q_{AC} = q_{AB} \otimes q_{BC}$

> ⚠️ **순서 규약이 도구마다 다르다**
> | 도구 | 순서 |
> |---|---|
> | **Isaac Lab 3.0**, ROS(`geometry_msgs/Quaternion`), SciPy | **(x, y, z, w)** |
> | Isaac Lab 2.x, Isaac Sim(일부 API), MuJoCo, Eigen 생성자 | **(w, x, y, z)** |
> 예전 예제 코드를 3.0으로 옮길 때 가장 흔한 버그다. 항등 회전이 `(1,0,0,0)`이면 wxyz, `(0,0,0,1)`이면 xyzw다.

## 4. 코드 예제 (SciPy, Ubuntu `.venv`)
```python
import numpy as np
from scipy.spatial.transform import Rotation as R

r = R.from_euler("xyz", [0, 0, 90], degrees=True)   # z축 90°
print(r.as_quat())             # [0. 0. 0.7071 0.7071]  ← (x, y, z, w)
print(r.as_matrix().round(3))  # [[0,-1,0],[1,0,0],[0,0,1]]
print(r.apply([1, 0, 0]))      # [0, 1, 0]: x축 벡터가 y축으로

# 동차 변환 만들고 이어 붙이기
def T(rot, p):
    M = np.eye(4); M[:3, :3] = rot.as_matrix(); M[:3, 3] = p; return M
T_WB = T(R.from_euler("z", 30, degrees=True), [1.0, 0.5, 0])
T_BE = T(R.from_euler("z", 45, degrees=True), [0.6, 0.2, 0])
print((T_WB @ T_BE)[:3, 3].round(3))   # [1.42  0.973 0.   ]  ← 예제 1과 같은 결과
```

## 5. Isaac Sim/Lab에서 해 보기
- 좌표계 확인: Isaac Sim의 Stage에서 prim을 선택하면 Property 패널에 **로컬(부모 기준) Transform**이 보인다. Viewport에서 좌표축을 켜 두면 방향을 확인하기 쉽다.
- Isaac Lab 수학 함수 (`isaaclab.utils.math`, 모두 쿼터니언 **xyzw**):
| 함수 | 하는 일 |
|---|---|
| `quat_from_euler_xyz(roll, pitch, yaw)` / `euler_xyz_from_quat(q)` | 오일러 ↔ 쿼터니언 |
| `matrix_from_quat(q)` / `quat_from_matrix(R)` | 쿼터니언 ↔ 회전 행렬 |
| `quat_mul(q1, q2)`, `quat_inv(q)`, `quat_apply(q, v)` | 합성, 역회전, 벡터 회전 |
| `combine_frame_transforms(t01, q01, t12, q12)` | $T_{02} = T_{01} T_{12}$ |
| `subtract_frame_transforms(t01, q01, t02, q02)` | $T_{12} = T_{01}^{-1} T_{02}$ (예: 세계 좌표 → 베이스 좌표) |
- 예제 `fk_check.py`가 `subtract_frame_transforms`로 세계 좌표의 손 자세를 베이스 좌표로 바꾸고, `euler_xyz_from_quat`로 오일러 각을 출력한다 → [[90_Isaac-Kinematics]]

## 연결된 개념
- 다음: [[02_Forward-Kinematics]]
- [[Lie-Groups-for-Robotics]] (SE(3), SO(3)), [[Camera-Model]], [[ROS2-TF]]
