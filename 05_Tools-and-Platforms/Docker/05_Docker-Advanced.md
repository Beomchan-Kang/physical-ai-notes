---
title: Docker 더 알아보기 (GUI, 포트·통신, 볼륨, VSCode, Docker Hub 배포, Compose)
aliases: [xhost, X11, docker -p, docker -v, Dev Containers, docker push, docker compose]
category: 05_Tools-and-Platforms/Docker
level: 입문~중급
status: growing
source: [개인 학습자료 05. Docker를 좀 더 알아보자 (PinkLAB)]
updated: 2026-12-01
---

# Docker 더 알아보기

## 1. 컨테이너에서 GUI 프로그램 띄우기 (X11)
### 1) 그냥 실행하면 에러
[[04_Building-Images]]에서 만든 `ubuntu24.04:pyqt` 컨테이너(`test2`)에서 Qt Designer를 실행해 본다.
```bash
docker start test2 && docker attach test2
```
```bash
designer
```
```
qt.qpa.xcb: could not connect to display
qt.qpa.plugin: Could not load the Qt platform plugin "xcb" ...
Aborted (core dumped)
```
**왜?** 컨테이너는 화면(디스플레이)이 없는 독립된 상자다. 창을 **어디에 그려야 할지 모른다.**

### 2) 원리: X11 (리눅스의 화면 그리기 방식)
```
 컨테이너 안 GUI 앱 ──(X11 소켓 /tmp/.X11-unix)──▶ 호스트의 X 서버(화면) ──▶ 내 모니터
       "DISPLAY=:0 에 그려 줘"                           "허락된 손님만 그려도 됨" (xhost)
```
| 필요한 것 | 방법 |
|---|---|
| ① 호스트 화면이 컨테이너의 그리기 요청을 **허락** | `xhost +local:docker` |
| ② 컨테이너가 호스트의 **X11 소켓**(통로)에 접근 | `-v /tmp/.X11-unix:/tmp/.X11-unix` |
| ③ 컨테이너가 **어느 화면**에 그릴지 알기 | `-e DISPLAY=unix$DISPLAY` |

### 3) 실행
**① 호스트에서 권한 부여:**
```bash
xhost +local:docker
```
→ `non-network local connections being added to access control list`가 나오면 성공. "이 PC 안에서 실행되는 docker 사용자도 내 화면에 그릴 수 있다"는 허락이다.

**② GUI가 가능한 컨테이너 만들기:**
```bash
docker run -it -v /tmp/.X11-unix:/tmp/.X11-unix -e DISPLAY=unix$DISPLAY --name pyqt ubuntu24.04:pyqt /bin/bash
```
| 옵션 | 뜻 |
|---|---|
| `-v /tmp/.X11-unix:/tmp/.X11-unix` | **볼륨 마운트**: 호스트 폴더를 컨테이너 같은 경로에 연결 (X11 소켓 공유) |
| `-e DISPLAY=unix$DISPLAY` | **환경 변수 전달**: 호스트의 `DISPLAY` 값(보통 `:0`)을 컨테이너에 알려 줌 (서버 디스플레이 포워딩) |

**③ 다시 실행:**
```bash
designer
```
→ **호스트 화면에 Qt Designer 창이 뜬다.** (`XDG_RUNTIME_DIR not set` 경고는 무시해도 된다)

> ⚠️ 보안: `xhost +local:docker`는 재부팅하면 풀린다. 다 쓴 뒤 바로 닫으려면 `xhost -local:docker`. 절대 `xhost +`(모두 허용)는 쓰지 않는다.
> 💡 로봇 개발에서 **RViz2, rqt, Gazebo** 같은 GUI를 컨테이너에서 띄울 때 똑같이 한다 → [[90_Docker-for-Robotics]]

## 2. 다른 프로그램과 통신하기: 포트 연결 (MySQL 예)
### 1) 이미지 받기
```bash
docker pull mysql
```
```bash
docker images        # mysql:latest
```
→ 태그를 안 쓰면 `latest`를 받는다 (`Using default tag: latest`).

### 2) 컨테이너 실행
```bash
docker run -e MYSQL_ROOT_PASSWORD=<비밀번호> -d -p 3305:3306 --name mysql mysql:latest
```
| 옵션 | 뜻 |
|---|---|
| `-e MYSQL_ROOT_PASSWORD=...` | 환경 변수로 MySQL root 비밀번호 지정 (이미지가 처음 시작할 때 읽음) |
| `-d` | **Detach**: 컨테이너를 **백그라운드**로 실행 (터미널을 차지하지 않음). 화면에는 컨테이너 ID만 출력 |
| `-p 3305:3306` | **포트 연결** `호스트포트:컨테이너포트`. 호스트의 3305번으로 들어온 연결을 컨테이너의 3306번(MySQL 기본 포트)으로 보낸다 |

```
 VSCode / 프로그램 ──▶ 127.0.0.1:3305 (호스트) ──(Docker가 연결)──▶ 컨테이너 :3306 (MySQL)
```
> **포트(port)란?** 한 컴퓨터 안에서 여러 프로그램을 구분하는 **방 번호**. IP 주소가 건물 주소라면 포트는 호수다. 호스트 쪽을 3305로 바꾼 이유는, 호스트에 이미 MySQL(3306)이 있으면 번호가 겹치기 때문이다.
> ⚠️ 비밀번호를 명령어에 직접 쓰면 터미널 기록(`history`)에 남는다. 연습용에서만 쓰고, 실무에서는 `--env-file`이나 Docker secret을 쓴다.

### 3) 접속
```bash
docker ps                          # PORTS 열: 0.0.0.0:3305->3306/tcp
```
```bash
docker exec -it mysql /bin/bash   # 컨테이너 안으로
```
```bash
mysql -u root -p                  # 비밀번호 입력 → mysql> 프롬프트
```
**VSCode에서 접속** (MySQL Shell for VS Code 확장): 새 연결 → Host `127.0.0.1`, Port `3305`, User `root` → `show databases;` 실행 확인

## 3. 볼륨 (Volume): 컨테이너가 지워져도 데이터 남기기
| 방식 | 예 | 용도 |
|---|---|---|
| **바인드 마운트** (호스트 폴더 연결) | `-v ~/physical-ai-notes:/work` | **내 코드를 컨테이너에서 실행·수정** (가장 많이 씀) |
| **이름 있는 볼륨** (Docker가 관리) | `-v mysql_data:/var/lib/mysql` | DB 데이터 보존 |
```bash
# 내 노트 저장소를 컨테이너의 /work 에 연결 → 컨테이너에서 고친 파일이 호스트에 그대로 남는다
docker run -it --rm -v ~/physical-ai-notes:/work -w /work ubuntu:24.04 bash
```
- `-w /work`: 시작 폴더(작업 디렉터리)
- 컨테이너 안에서 만든 파일의 주인이 `root`가 될 수 있다 → 필요하면 `--user $(id -u):$(id -g)`

## 4. VSCode에서 컨테이너 안 코딩하기 (Dev Containers)
1. VSCode 확장에서 **Remote Development** 설치 (Dev Containers, Remote-SSH 등 묶음)
2. 왼쪽에 **Remote Explorer** 아이콘이 생긴다 → 드롭다운에서 **Dev Containers**
3. 목록에서 컨테이너(예: `ubuntu:24.04 python3`) 옆 **Attach in New Window** 클릭
   - 멈춘 컨테이너는 먼저 `docker start python3`
4. 새 VSCode 창 왼쪽 아래에 **Connected to remote** → 이 창은 **컨테이너 안에서** 동작한다
5. Terminal → New Terminal → `cd / && mkdir dev_ws`
6. **Open Folder** → `/dev_ws`
7. `hello.py` 만들고 실행:
   ```python
   print("Hello, Docker!")
   ```
   → 터미널에 `Hello, Docker!`
| 장점 | 설명 |
|---|---|
| 내 PC는 깨끗하게 | 라이브러리는 모두 컨테이너 안에 |
| 자동 완성·디버거 | 컨테이너 안의 파이썬·패키지 기준으로 동작 |
| 팀과 같은 환경 | `.devcontainer/devcontainer.json`을 저장소에 넣으면 모두 같은 컨테이너로 개발 |

## 5. Docker Hub에 내 이미지 배포하기
```bash
docker login -u <Docker Hub 아이디>
```
→ 비밀번호 대신 **Personal Access Token**(app.docker.com → Settings에서 발급)을 쓰는 것이 권장된다. `Login Succeeded`.
> ⚠️ 로그인 정보가 `~/.docker/config.json`에 **암호화 없이** 저장된다는 경고가 나온다. 공용 PC에서는 다 쓴 뒤 `docker logout`. (Git 토큰 주의사항과 같다 → [[02_GitHub-Basics]])

**태그 붙이기** — Docker Hub에 올리려면 이름이 `<아이디>/<저장소>:<태그>` 꼴이어야 한다.
```bash
docker tag ubuntu24.04:python3 <아이디>/ubuntu24.04:python3
```
| 조각 | 뜻 |
|---|---|
| `ubuntu24.04:python3` | 원본 이미지 |
| `<아이디>/ubuntu24.04` | 배포할 Repository (내 계정 아래) |
| `:python3` | Tag |
→ `docker images`를 보면 **같은 IMAGE ID**에 이름이 하나 더 붙는다 (복사가 아니라 이름표 추가).

**올리기:**
```bash
docker push <아이디>/ubuntu24.04:python3
```
→ `Mounted from library/ubuntu`: Docker Hub에 이미 있는 ubuntu 층은 다시 올리지 않는다 (레이어 공유)

**확인:** hub.docker.com → My Hub → Repositories에 `ubuntu24.04`, Tags 탭에 `python3`. 다른 PC에서 `docker pull <아이디>/ubuntu24.04:python3`
> 무료 계정은 기본 **Public**(누구나 받기 가능)이다. 비밀번호·토큰·회사 코드가 든 이미지는 올리지 않는다.

## 6. (보충) Docker Compose: 여러 컨테이너를 파일 하나로
명령이 길어지고 컨테이너가 여러 개면 `compose.yaml`에 적어 두고 한 번에 실행한다.
```yaml
# compose.yaml — 위 MySQL 실행을 파일로
services:
  mysql:
    image: mysql:latest
    container_name: mysql
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD}   # 같은 폴더의 .env 파일에서 읽음 (Git에 올리지 않기)
    ports:
      - "3305:3306"
    volumes:
      - mysql_data:/var/lib/mysql                 # 데이터 보존
volumes:
  mysql_data:
```
```bash
docker compose up -d       # 백그라운드로 모두 실행
```
```bash
docker compose ps          # 상태
```
```bash
docker compose logs -f     # 로그
```
```bash
docker compose down        # 모두 중지·삭제 (볼륨은 남음)
```
→ 로봇 예: ROS 2 노드 두 개(가짜 로봇 + 주행 노드)를 compose로 → [[90_Docker-for-Robotics]]

## 7. `docker run` 옵션 총정리
| 옵션 | 뜻 | 예 |
|---|---|---|
| `-it` | 대화형 터미널 | `docker run -it ubuntu bash` |
| `-d` | 백그라운드 실행 | 서버, DB |
| `--name` | 이름 | `--name demo1` |
| `--rm` | 종료 시 자동 삭제 | 일회성 실험 |
| `-e KEY=VALUE` | 환경 변수 | `-e DISPLAY=$DISPLAY`, `-e ROS_DOMAIN_ID=7` |
| `-v 호스트:컨테이너` | 폴더·파일 연결 | `-v ~/code:/work` |
| `-p 호스트:컨테이너` | 포트 연결 | `-p 3305:3306` |
| `-w` | 작업 폴더 | `-w /work` |
| `--network host` | 호스트 네트워크를 그대로 사용 (포트 연결 불필요) | **ROS 2에서 자주** |
| `--gpus all` | GPU 사용 (NVIDIA Container Toolkit 필요) | Isaac Sim, PyTorch |
| `--ipc host` | 공유 메모리 공유 | ROS 2 대용량 메시지, PyTorch DataLoader |
| `--privileged` / `--device` | 장치 접근 (USB 카메라 등) | `--device /dev/video0` |

## 다음
→ ⭐ [[90_Docker-for-Robotics]]: ROS 2, GPU, Isaac Sim, Isaac ROS, SIL 코드를 컨테이너로
