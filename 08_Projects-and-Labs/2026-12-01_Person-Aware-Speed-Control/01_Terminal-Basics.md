---
title: 터미널 기초 — 이 실습에서 헷갈리지 않기
aliases: [터미널, 호스트, 컨테이너, isaac-ros activate, 프롬프트, Ctrl+C, VS Code, heredoc]
category: 08_Projects-and-Labs
level: 입문
status: growing
updated: 2026-12-01
---

# 터미널 기초 — 이 실습에서 헷갈리지 않기

> 코딩·터미널 초보 기준입니다. 이 실습에서 실제로 겪은 실수(`ros2: command not found`, 붙여 넣기 깨짐 등)를 바탕으로 정리했습니다.

## 1. 터미널이란?

글자로 컴퓨터에 명령하는 창입니다. 한 줄 치고 **Enter**를 누르면 실행됩니다.

| 키 | 하는 일 |
|---|---|
| **Enter** | 명령 실행 |
| **Ctrl+C** | 지금 돌고 있는 프로그램 **끄기** (ROS 노드, launch 모두 이걸로 끔) |
| **↑ (위 화살표)** | 방금 쳤던 명령 다시 불러오기 |
| **Tab** | 파일 이름·명령 자동 완성 |
| **Ctrl+Shift+C / Ctrl+Shift+V** | 터미널에서 복사 / 붙여 넣기 (그냥 Ctrl+C 는 '끄기'라서 다름!) |
| 마우스 휠 / Shift+PageUp | 지나간 출력 보기 |

> ⚠️ 터미널에서 **Ctrl+C 는 복사가 아니라 "끄기"** 입니다. 복사는 Ctrl+**Shift**+C.

## 2. 가장 중요한 것: 호스트 vs 컨테이너

내 PC 안에는 사실상 **두 개의 방**이 있습니다.

| | 호스트 (Host) | 컨테이너 (Container) |
|---|---|---|
| 뜻 | 내 Ubuntu 그 자체 | 그 안에 만든 작은 방. Isaac ROS · ROS 2 가 설치돼 있음 |
| 프롬프트 모양 | `leo@LEO-PC:~$` | `admin@LEO-PC:/workspaces/isaac_ros-dev$` |
| 들어가는 법 | 터미널 열면 바로 | 호스트에서 `isaac-ros activate` |
| 나오는 법 | — | `exit` |
| 여기서 하는 일 | Isaac Sim 켜기, VS Code, `claude`, 파일 편집 | `ros2 ...`, `python3 mask_counter.py` 등 **ROS 명령 전부** |

**프롬프트 읽는 법**

```
admin@LEO-PC:/workspaces/isaac_ros-dev$
└─┬─┘ └──┬─┘ └─────────┬────────────┘ └ 여기부터 명령을 친다
 사용자  컴퓨터 이름     지금 있는 폴더
```
- 사용자가 **`leo`** → 호스트, **`admin`** → 컨테이너.
- `~` 는 내 홈 폴더(`/home/leo`)를 줄여 쓴 것.

**실제로 겪은 실수**
```
leo@LEO-PC:~$ ros2 run rqt_plot rqt_plot /person_ratio/data
ros2: command not found          ← 호스트에는 ROS 2 가 없다!
leo@LEO-PC:~$ isaac-ros activate
admin@LEO-PC:/workspaces/isaac_ros-dev$          ← 이제 컨테이너. 여기서 ros2 를 친다
```

### 두 방이 함께 쓰는 폴더

| 호스트에서 보면 | 컨테이너에서 보면 |
|---|---|
| `~/nvidia_dli/isaac_ros-dev` (= `/home/leo/nvidia_dli/isaac_ros-dev`) | `/workspaces/isaac_ros-dev` |

**같은 폴더입니다.** 호스트에서 VS Code로 파일을 저장하면 컨테이너에서도 바로 보입니다. 그래서 **파일은 호스트에서 편하게 만들고, 실행은 컨테이너에서** 합니다.

## 3. 이 실습의 화면 배치

창마다 이름을 붙여 두면 헷갈리지 않습니다. 이 노트들은 모두 아래 이름을 씁니다.

| 창 | 방 | 하는 일 | 계속 켜 둠? |
|---|---|---|---|
| **Isaac Sim** | 호스트 | 장면, Play/Stop, Worker 옮기기 | ✅ |
| **터미널 1 (Claude)** | 호스트 | `cd ~/nvidia_dli/isaac_ros-dev && claude` — 물어보기, 파일 만들기, 확인 맡기기 | ✅ |
| **터미널 2 (UNet)** | 컨테이너 | 분할 모델 launch | ✅ 로그가 계속 올라감 |
| **터미널 3 (mask_counter)** | 컨테이너 | `python3 .../mask_counter.py ...` | ✅ |
| **터미널 4 (speed_controller)** | 컨테이너 | `python3 .../speed_controller.py ...` | ✅ |
| (터미널 5, 필요할 때) | 컨테이너 | `ros2 topic echo ...`, `rqt_plot` 같은 확인용 | 확인 끝나면 Ctrl+C |

**새 컨테이너 터미널을 여는 순서** (터미널 2~5 모두 똑같이)
1. 새 터미널 창 열기: **Ctrl+Alt+T** (또는 터미널 창에서 **Ctrl+Shift+T** = 새 탭)
2. 아래를 친다:
```bash
isaac-ros activate
```
3. 프롬프트가 `admin@LEO-PC:/workspaces/isaac_ros-dev$` 로 바뀌었는지 확인

> 💡 `isaac-ros activate` 를 칠 때 `warning: unable to access '/home/leo/.gitconfig': Is a directory` 가 나와도 실습에는 지장 없습니다.
> 고치고 싶으면 **호스트**에서 `rmdir ~/.gitconfig && touch ~/.gitconfig` (폴더가 비어 있을 때만 지워짐).

## 4. 이 노트의 코드 상자 읽는 법

노트의 명령에는 항상 **어느 터미널인지** 머리말을 붙였습니다.

> **🖥️ 호스트 · 터미널 1** → 프롬프트 `leo@LEO-PC:~$` 에서
> **🐳 컨테이너 · 터미널 3** → `isaac-ros activate` 한 뒤 `admin@LEO-PC:...$` 에서
> **🎮 Isaac Sim** → 터미널이 아니라 Isaac Sim 화면에서 마우스 조작

그리고 **코드 상자 하나 = 명령 하나** 입니다. 상자 하나를 복사해서 붙여 넣고 Enter, 그다음 상자로.

## 5. 파일 만드는 법 — VS Code를 쓰자

### ❌ 이번에 실패한 방법: 긴 코드를 터미널에 붙여 넣기
```bash
cat > /workspaces/isaac_ros-dev/mask_counter.py <<'EOF'
...(100줄짜리 코드)...
EOF
```
- `cat > 파일 <<'EOF' ... EOF` 는 "EOF 라는 줄이 나올 때까지 받은 글자를 파일로 저장"하는 명령(heredoc)입니다.
- 짧으면 잘 되지만, **docker 컨테이너 터미널에 100줄을 한 번에 붙여 넣으면 줄이 뒤섞이는 일**이 실제로 생겼습니다:
```
    def update(self, r):
        t = self._target(r)
EOF main()_ == "__main__":():  throttle_duration_sec=0.5) ...   ← 뒤섞임. 이 파일은 못 씀
```
- 붙여 넣은 뒤 `>` 표시만 남고 멈춰 있으면, `EOF` 를 직접 치고 Enter 하거나 **Ctrl+C** 로 빠져나옵니다.

### ✅ 추천: 호스트에서 VS Code로 폴더 열기

**🖥️ 호스트 터미널**

VS Code가 있는지 확인 (버전 번호가 나오면 있음):
```bash
code --version
```
없으면 설치:
```bash
sudo snap install code --classic
```
실습 폴더 열기:
```bash
code ~/nvidia_dli/isaac_ros-dev
```

**VS Code 안에서**
1. "Do you trust the authors?" → **Yes, I trust**
2. 새 파일: 왼쪽 탐색기 위의 **새 파일 아이콘** → 이름 입력(`speed_controller.py`) → Enter
3. 코드 붙여 넣기 (Ctrl+V) → **Ctrl+S** 저장
4. 기존 파일 바꾸기: 파일 클릭 → **Ctrl+A** (전부 선택) → Delete → 붙여 넣기 → Ctrl+S
5. 저장할 때 권한 오류(`EACCES`)가 나면 🖥️ 호스트 터미널에서:
```bash
sudo chown $USER ~/nvidia_dli/isaac_ros-dev/*.py
```

> 💡 VS Code 아래쪽 터미널(**Ctrl+`**)에서 `isaac-ros activate` 를 치면 편집기 바로 아래에서 컨테이너 명령을 쓸 수 있습니다. **+** 버튼으로 터미널 2·3·4를 나눠 열면 편합니다.

### ✅ 또는: 터미널 1의 Claude에게 맡기기
Claude는 파일을 직접 만들기 때문에 붙여 넣기 문제가 없습니다. 예:
> 이 저장소의 `08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/code/` 에 있는 mask_counter.py 와 speed_controller.py 를 ~/nvidia_dli/isaac_ros-dev 에 복사해줘

### 이 저장소에서 바로 복사하기 (git clone 해 둔 경우)

**🖥️ 호스트**
```bash
cp ~/physical-ai-notes/08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/code/mask_counter.py ~/nvidia_dli/isaac_ros-dev/
```
```bash
cp ~/physical-ai-notes/08_Projects-and-Labs/2026-12-01_Person-Aware-Speed-Control/code/speed_controller.py ~/nvidia_dli/isaac_ros-dev/
```
(저장소를 다른 곳에 받았다면 `~/physical-ai-notes` 부분을 그 경로로 바꿉니다. 처음 받는 법: `git clone https://github.com/Beomchan-Kang/physical-ai-notes ~/physical-ai-notes`)

### 파일이 제대로 됐는지 확인

**🐳 컨테이너 (아무 터미널)**
```bash
cd /workspaces/isaac_ros-dev && python3 -m py_compile mask_counter.py speed_controller.py && echo OK
```
- `OK` → 문법 이상 없음
- `SyntaxError` / `IndentationError` → 붙여 넣다 깨진 것. 메시지의 `line 몇` 을 보고 그 줄을 확인하거나, 파일을 다시 만든다

## 6. 자주 쓰는 확인 명령 (모두 🐳 컨테이너)

| 명령 | 하는 일 | 끄기 |
|---|---|---|
| `ros2 node list` | 지금 살아 있는 노드 목록 | 바로 끝남 |
| `ros2 topic list` | 지금 있는 토픽 목록 | 바로 끝남 |
| `ros2 topic hz /unet/raw_segmentation_mask` | 그 토픽이 1초에 몇 번 오는지 | Ctrl+C |
| `ros2 topic echo /speed_hint` | 그 토픽 내용을 계속 출력 | Ctrl+C |
| `ros2 topic info /cmd_vel` | 보내는 쪽·받는 쪽 개수 | 바로 끝남 |
| `ls -l /workspaces/isaac_ros-dev/*.py` | 파이썬 파일 목록 | 바로 끝남 |

`grep` 과 함께 쓰면 원하는 줄만 볼 수 있습니다 (`|` = 앞 명령의 출력을 뒤 명령으로 넘김):
```bash
ros2 topic list | grep -E "unet|person|speed|cmd_vel"
```
