---
title: 막혔던 것과 해결 — 사람 인식 감속 실습
aliases: [ros2 command not found, rqt_plot not found, force-discover, can't open file, heredoc 깨짐, person_ratio not published]
category: 08_Projects-and-Labs
level: 입문
status: growing
updated: 2026-12-01
---

# 막혔던 것과 해결

> 2026-12-01 실습 중 **실제로 나온 오류 메시지**와 해결 방법입니다. 같은 메시지가 보이면 여기서 찾아보세요.
> 그래도 모르겠으면: 화면을 그대로 복사해서 **터미널 1(Claude)** 에 붙여 넣고 "이거 왜 그래?"

## 한눈에 보기

| 증상 / 메시지 | 원인 | 해결 |
|---|---|---|
| `ros2: command not found` | 🖥️ 호스트 터미널에서 침 | `isaac-ros activate` 로 컨테이너에 들어가서 (1) |
| `Package 'rqt_plot' not found` | 컨테이너에 rqt_plot 없음 | apt 로 설치 (2) |
| `qt_gui_main() found no plugin matching "rqt_plot.plot.Plot"` | rqt 가 예전 플러그인 목록을 기억 | `--force-discover` (2) |
| `can't open file '/workspaces/isaac_ros-dev/speed_controller.py'` | 파일이 아직 없음 | 파일 만들기 (3) |
| 붙여 넣었더니 줄이 뒤섞임 / `>` 만 남음 | 긴 heredoc 붙여 넣기 깨짐 | VS Code 로 (4) |
| `topic [/person_ratio] does not appear to be published yet` | 새 mask_counter 가 안 돌고 있음 | (5) |
| mask_counter 가 켜졌는데 `person=` 줄이 안 나옴 | 마스크가 안 옴 | (6) |
| 힌트는 바뀌는데 로봇이 안 움직임 | `/cmd_vel` 연결 문제 | (7) |
| `ros2 node list` 에 같은 이름이 둘씩 | 강제로 끈 launch 가 남아 있음 | (8) |
| 로봇이 사람 바로 앞에서 다시 출발 | 너무 가까워서 비율이 떨어짐 | (9) |
| `warning: unable to access '/home/leo/.gitconfig': Is a directory` | 파일 대신 폴더가 생겨 있음 | 무시해도 됨 (10) |

---

## (1) `ros2: command not found`
```
leo@LEO-PC:~$ ros2 run rqt_plot rqt_plot /person_ratio/data
ros2: command not found
```
- 프롬프트가 `leo@` → **호스트**. ROS 2 는 컨테이너 안에만 있습니다.
```bash
isaac-ros activate
```
- 프롬프트가 `admin@LEO-PC:/workspaces/isaac_ros-dev$` 로 바뀐 뒤 다시.

## (2) rqt_plot 이 없다 / 플러그인을 못 찾는다
```
admin@LEO-PC:/workspaces/isaac_ros-dev$ ros2 run rqt_plot rqt_plot /person_ratio/data
Package 'rqt_plot' not found
```
🐳 설치:
```bash
sudo apt update && sudo apt install -y ros-${ROS_DISTRO}-rqt-plot
```
설치 후 다시 실행했더니:
```
qt_gui_main() found no plugin matching "rqt_plot.plot.Plot"
try passing the option "--force-discover"
```
- rqt 는 처음 찾은 플러그인 목록을 저장해 두고 씁니다. 그 목록이 설치 **전**에 만들어져서 못 찾는 것.
```bash
ros2 run rqt_plot rqt_plot --force-discover /person_ratio/data
```
- 같이 나오는 `Unable to import Axes3D`, `XDG_RUNTIME_DIR not set`, `class_loader ... SEVERE WARNING` 은 그래프와 상관없는 경고 → 무시.
- 그래프가 꼭 필요 없으면 `ros2 topic echo /person_ratio` 로 숫자만 봐도 됩니다.

## (3) `can't open file ... speed_controller.py`
```
python3: can't open file '/workspaces/isaac_ros-dev/speed_controller.py': [Errno 2] No such file or directory
```
- 파일이 그 폴더에 없습니다. 다른 곳(클라우드, 다운로드 폴더)에 있는 파일은 컨테이너에서 안 보입니다.
- 확인 🐳:
```bash
ls -l /workspaces/isaac_ros-dev/*.py
```
- 만들기: [02](02_Step-by-Step.md) 1단계 (저장소에서 복사 / VS Code / Claude)

## (4) 터미널에 긴 코드를 붙여 넣었더니 깨짐
```
    def update(self, r):
        t = self._target(r)
EOF main()_ == "__main__":():  throttle_duration_sec=0.5) rate={rate:.1f} Hz", "k).tolist()} "on * 100:.1f}%)")
```
- `docker exec` 로 들어간 컨테이너 터미널은 100 줄 넘는 붙여 넣기를 제대로 못 받는 경우가 있습니다. **코드는 맞는데 전달이 깨진 것.**
- 터미널이 `>` 로 기다리면 **Ctrl+C** 로 빠져나옵니다.
- 그 파일은 깨졌으니 쓰지 말고, **🖥️ 호스트에서 VS Code** 로 다시 만듭니다 → [01](01_Terminal-Basics.md) 5절
- 만든 뒤 확인 🐳:
```bash
cd /workspaces/isaac_ros-dev && python3 -m py_compile mask_counter.py speed_controller.py && echo OK
```

## (5) `/person_ratio` 가 안 나온다
```
admin@LEO-PC:/workspaces/isaac_ros-dev$ ros2 topic echo /person_ratio
WARNING: topic [/person_ratio] does not appear to be published yet
Could not determine the type for the passed topic
```
`/person_ratio` 는 **이 실습의 새 mask_counter.py 가 돌고 있을 때만** 나옵니다.

🐳 확인:
```bash
ros2 node list
```
```bash
grep -c person_ratio /workspaces/isaac_ros-dev/mask_counter.py
```
| 결과 | 뜻 | 할 일 |
|---|---|---|
| 노드 목록에 `/mask_counter` 없음 | 아직 안 켬 | 🐳 터미널 3 에서 실행 |
| `grep` 결과가 `0` | 예전 버전 파일 (SLOW/GO 만 있는 것) | 새 파일로 바꾸기 |
| 둘 다 괜찮은데 안 나옴 | 마스크가 안 와서 아직 한 번도 계산 안 함 | (6) |

## (6) mask_counter 는 켜졌는데 `person=` 줄이 안 나옴
첫 줄 `listening on ...` 만 나오고 멈춰 있으면 마스크가 안 오는 것.
🐳:
```bash
ros2 topic hz /unet/raw_segmentation_mask
```
- 숫자가 안 나오면: 🎮 Isaac Sim 이 **Play** 인지, 🐳 터미널 2 의 UNet launch 가 켜져 있는지, 빨간 ERROR 가 없는지
- 엔진 로딩 중이면 수십 초 기다리기

## (7) 힌트는 바뀌는데 로봇이 안 움직임
🐳:
```bash
ros2 topic info /cmd_vel
```
| 결과 | 원인 |
|---|---|
| `Subscription count: 0` | 장면에 5일차 Action Graph(ROS2 Subscribe Twist)가 없거나 토픽 이름이 다름 |
| `Publisher count: 0` | speed_controller 가 `enabled:=false` 로 켜져 있음 |
| `Publisher count: 2` 이상 | teleop 등 다른 프로그램도 `/cmd_vel` 을 보냄 → 꺼야 함 |
| 다 정상인데 안 움직임 | `ROS_DOMAIN_ID` 가 Isaac Sim 쪽과 다름 → `echo $ROS_DOMAIN_ID` 를 양쪽에서 비교 ([5-3 노트](../2026-11-30_Nova-Carter-OmniGraph-ROS2.md)) |

토픽 이름이 다르면 (예: `/carter/cmd_vel`):
```bash
python3 /workspaces/isaac_ros-dev/speed_controller.py --ros-args -p use_sim_time:=true -p cmd_vel_topic:=/carter/cmd_vel
```

## (8) 노드 이름이 둘씩 보임
- 컨테이너를 강제로 끄거나 창을 닫으면 `component_container_mt` 가 남아서, 다음 launch 의 노드 이름이 겹칩니다 (6-5 강사 메모).
🐳:
```bash
ps -ef | grep component_container
```
```bash
pkill -f component_container
```
- 또는 모든 컨테이너 터미널을 닫고 `isaac-ros activate` 로 새로 시작.

## (9) 사람 바로 앞에서 다시 출발함
- 너무 가까우면 사람이 화면 밖으로 잘리거나 모델이 못 알아봐서 비율이 떨어집니다 → GO.
- 해결: `stop_ratio` 를 **낮춰서** 더 멀리서 멈추게, `down_frames` 를 늘려서 쉽게 안 풀리게:
```bash
python3 /workspaces/isaac_ros-dev/mask_counter.py --ros-args -p use_sim_time:=true -p stop_ratio:=0.10 -p down_frames:=30
```

## (10) `.gitconfig: Is a directory` 경고
- 컨테이너를 처음 띄울 때 `~/.gitconfig` 파일이 없어서 Docker 가 빈 **폴더**로 만든 것으로 보입니다. 실습에는 지장 없음.
- 고치려면 🖥️ 호스트에서 (폴더가 비어 있을 때만 지워짐):
```bash
rmdir ~/.gitconfig && touch ~/.gitconfig
```
