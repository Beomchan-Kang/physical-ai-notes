---
title: 정기구학 (Forward Kinematics, FK)
aliases: [FK, 정기구학, DH 파라미터, Denavit-Hartenberg, Workspace]
category: 02_Robotics-Core/Kinematics
level: 입문
status: growing
updated: 2026-11-29
---

# 정기구학 (Forward Kinematics)

## 한 줄 정의
**관절 각도 q를 알 때 손끝(엔드 이펙터)의 위치·자세를 계산하는 것.** 링크마다 변환 행렬을 구해 차례로 곱한다.
$$^{B}T_{E}(q) = T_1(q_1)\,T_2(q_2)\cdots T_n(q_n)\,T_{tool}$$
> FK는 **답이 항상 하나**이고 계산이 쉽다. 반대 방향(IK)은 답이 여러 개거나 없을 수 있다 → [[04_Inverse-Kinematics]]

## 1. 가장 쉬운 예: 2링크 평면 팔
$$x = L_1\cos\theta_1 + L_2\cos(\theta_1+\theta_2), \qquad y = L_1\sin\theta_1 + L_2\sin(\theta_1+\theta_2), \qquad \phi = \theta_1+\theta_2$$

![FK 2-link](images/kin_02_fk_2link.png)

**손으로 계산**: L1 = 0.5, L2 = 0.4, θ1 = 30°, θ2 = 45°
- x = 0.5·cos30° + 0.4·cos75° = 0.433 + 0.104 = **0.537 m**
- y = 0.5·sin30° + 0.4·sin75° = 0.250 + 0.386 = **0.636 m**
- 손끝 방향 φ = **75°**

### 작업 공간 (Workspace)
- 오른쪽 그림: 관절을 모든 범위로 돌렸을 때 손끝이 갈 수 있는 영역
- 바깥 한계 = L1 + L2 = 0.9 m (팔을 쭉 폈을 때)
- 안쪽 한계: θ2를 180°까지 접을 수 있으면 |L1 − L2| = 0.1 m. **관절 한계(±150°)** 때문에 실제로는 0.252 m다. → 관절 한계가 작업 공간을 줄인다.

## 2. 3D 로봇 팔: DH 파라미터
관절마다 좌표계를 정해진 규칙으로 붙이면, 인접 좌표계 사이의 변환을 **숫자 4개**로 표현할 수 있다.

| 파라미터 | 의미 |
|---|---|
| a | 두 관절 축 사이의 거리 (링크 길이) |
| α | 두 관절 축 사이의 비틀림 각 |
| d | 관절 축 방향 오프셋 |
| θ | 관절 각 (회전 관절이면 **변수**) |

- **Standard DH**와 **Modified DH(Craig)** 두 규약이 있다. 행렬 곱 순서가 다르므로 **표가 어느 규약인지 반드시 확인**한다.
- Modified DH: $T_i = R_x(\alpha_{i-1})\,T_x(a_{i-1})\,R_z(\theta_i)\,T_z(d_i)$

### 예제: Franka Panda (7축, Modified DH, 공식 문서 값)
| i | a_{i−1} [m] | d_i [m] | α_{i−1} | θ_i |
|---|---|---|---|---|
| 1 | 0 | 0.333 | 0 | q1 |
| 2 | 0 | 0 | −π/2 | q2 |
| 3 | 0 | 0.316 | π/2 | q3 |
| 4 | 0.0825 | 0 | π/2 | q4 |
| 5 | −0.0825 | 0.384 | −π/2 | q5 |
| 6 | 0 | 0 | π/2 | q6 |
| 7 | 0.088 | 0 | π/2 | q7 |
| flange | 0 | 0.107 | 0 | 0 |

**확인 계산**: 모든 관절이 0일 때 플랜지 위치 = (0.088, 0, 0.333 + 0.316 + 0.384 − 0.107) = **(0.088, 0, 0.926) m**, 그리퍼는 아래(−z)를 본다.
```python
import math, numpy as np
DH = [(0,0.333,0),(0,0,-math.pi/2),(0,0.316,math.pi/2),(0.0825,0,math.pi/2),
      (-0.0825,0.384,-math.pi/2),(0,0,math.pi/2),(0.088,0,math.pi/2)]
def mdh(a, d, al, th):
    ca, sa, ct, st = math.cos(al), math.sin(al), math.cos(th), math.sin(th)
    return np.array([[ct,-st,0,a],[st*ca,ct*ca,-sa,-d*sa],[st*sa,ct*sa,ca,d*ca],[0,0,0,1]])
def fk(q):
    T = np.eye(4)
    for p, th in zip(DH, q): T = T @ mdh(*p, th)
    return T @ mdh(0, 0.107, 0, 0)              # flange
print(fk([0]*7)[:3, 3].round(3))               # [0.088 0.    0.926]
```

## 3. DH 대신 URDF로 기술하는 요즘 방식
요즘 로봇 모델 파일(URDF/USD)은 DH가 아니라 **관절마다 부모 링크 기준 원점(xyz, rpy)과 회전축**을 적는다.
```xml
<joint name="panda_joint4" type="revolute">
  <parent link="panda_link3"/> <child link="panda_link4"/>
  <origin xyz="0.0825 0 0" rpy="1.5708 0 0"/>
  <axis xyz="0 0 1"/>
  <limit lower="-3.0718" upper="-0.0698" effort="87" velocity="2.175"/>
</joint>
```
- FK = 이 변환들을 루트에서 손끝까지 곱하는 것. 시뮬레이터·ROS의 TF가 내부에서 매 순간 하는 일이다.
- 또 다른 표현으로 **Product of Exponentials (PoE, 지수 곱)**가 있다. 관절 나선축(twist)으로 표현하고 리 군(Lie group) 이론과 잘 맞는다 → [[Lie-Groups-for-Robotics]]

## 4. FK는 어디에 쓰이나
| 용도 | 예 |
|---|---|
| 손끝 위치 확인 | 그리퍼가 지금 어디 있나 (화면 표시, 로그) |
| 충돌 검사 | 모든 링크의 위치를 계산해 장애물과 비교 → [[Collision-Checking]] |
| 보행 로봇 | 발 위치 계산 → 발이 땅에 닿을 위치 계획 |
| RL 관측값 | "손끝과 물체 사이 거리"를 정책 입력으로 |
| 센서 위치 | 손목 카메라의 현재 자세 → 물체 좌표 변환 |

## 5. Isaac Sim/Lab에서 해 보기
- Isaac Lab은 매 스텝 FK를 계산해 둔다: `robot.data.body_pose_w` (모든 링크의 세계 좌표 포즈, 위치 3 + 쿼터니언 xyzw 4)
- 예제 **`fk_check.py`**: 위 DH 표로 직접 계산한 FK와 Isaac Lab이 알려 주는 `panda_hand` 포즈를 무작위 자세 5개에서 비교한다.
  ```bash
  cd ~/physical-ai-notes/05_Tools-and-Platforms/NVIDIA-Stack/examples
  ./run_isaaclab.sh fk_check.py --headless
  # 예상 출력: error: position 0.0xx mm, orientation 0.0xx deg  (1 mm 미만이면 성공)
  ```
- 자세한 설명: **[[90_Isaac-Kinematics]]**

## 연결된 개념
- 이전: [[01_Frames-and-Rotations]] · 다음: [[03_Jacobian]]
- [[Robot-Description-Formats]] (URDF/MJCF/USD), [[DH-Parameters]]
