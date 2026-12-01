---
title: Docker 이미지 만들기 (Commit, Dockerfile)
aliases: [docker commit, Dockerfile, docker build, FROM, RUN, COPY, WORKDIR, ENV, CMD]
category: 05_Tools-and-Platforms/Docker
level: 입문
status: growing
source: [개인 학습자료 04. Docker Image 만들기 (PinkLAB), docs.docker.com Dockerfile reference]
updated: 2026-12-01
---

# Docker 이미지 만들기

내 환경(파이썬, 라이브러리, 설정)을 이미지로 만드는 방법은 두 가지다.
| 방법 | 방식 | 비유 |
|---|---|---|
| **① Commit** | 컨테이너 안에서 손으로 설치한 뒤 **그 상태를 사진 찍듯** 저장 | 완성된 요리를 통째로 얼리기 |
| **② Dockerfile** | 설치 순서를 **글(레시피)로 적고** 자동으로 만든다 | 레시피를 적어 두고 언제든 다시 요리 |
→ 연습은 ①이 쉽지만, 실무는 **②를 쓴다** (무엇이 들어 있는지 기록이 남고, 다시 만들 수 있고, Git으로 관리 가능).

---

## 방법 ① 컨테이너에서 만들기 (`docker commit`)
목표: `ubuntu:24.04`에 Python3 + pip를 설치한 `ubuntu24.04:python3` 이미지 만들기

### 1) 컨테이너 생성 + 패키지 목록 업데이트
```bash
docker run -it --name python3 ubuntu:24.04 /bin/bash
```
```bash
apt update          # 컨테이너 안 (root라서 sudo 필요 없음)
```

### 2) Python3 설치 — 시간대(Time zone) 질문이 나온다
```bash
apt install python3
```
설치 중 `tzdata`(시간대 정보) 패키지가 질문을 한다.
```
Geographic area: 5        ← 5. Asia
Time zone: 68             ← 68. Seoul (번호는 목록에서 확인)
```
> 💡 Dockerfile로 만들 때는 이 질문에 답할 사람이 없어서 빌드가 멈춘다 → 아래 ② 방법의 `DEBIAN_FRONTEND=noninteractive`로 해결

### 3) 확인하고 pip 설치
```bash
python3 -V                    # Python 3.12.3
```
```bash
apt install python3-pip
```
```bash
pip3 --version                # pip 24.0 from /usr/lib/python3/dist-packages/pip (python 3.12)
```

### 4) pip로 패키지 설치 → 에러 (Ubuntu 24.04의 특징)
```bash
pip install numpy
```
```
error: externally-managed-environment
× This environment is externally managed
```
**왜?** Ubuntu 24.04부터는 **PEP 668** 규칙 때문에, 시스템 파이썬에 pip로 직접 설치하는 것을 막는다. `apt`로 설치한 파이썬 패키지와 섞여 시스템이 망가지는 것을 막기 위해서다. (이 노트 저장소가 `.venv`를 쓰는 이유와 같다 → [HOW-TO-USE](../../HOW-TO-USE.md) 5-1절)

### 5) 해결: 패키지 설치 제한 풀기
```bash
python3 -m pip config set global.break-system-packages true
```
```bash
pip install numpy             # Successfully installed numpy-2.x
```
| 해결 방법 | 장단점 |
|---|---|
| `break-system-packages true` (자료 방식) | 간단하다. **컨테이너는 이 앱 하나만을 위한 일회용 환경**이라 시스템이 망가질 걱정이 적어서 컨테이너 안에서는 흔히 쓴다 |
| 가상환경 `python3 -m venv /opt/venv` | 더 깔끔하다. 호스트 PC에서는 이 방법을 쓴다 |
| `apt install python3-numpy` | apt에 있는 패키지라면 가장 안전하다 |
> `WARNING: Running pip as the 'root' user...` 경고는 컨테이너 안에서는 보통 무시해도 된다.

### 6) 컨테이너 상태를 이미지로 저장 — `docker commit`
```bash
exit
```
```bash
docker commit python3 ubuntu24.04:python3
```
| 조각 | 뜻 |
|---|---|
| `python3` | 저장할 **컨테이너 이름** |
| `ubuntu24.04:python3` | 새로 만들 **이미지 이름:태그** |

### 7) 확인
```bash
docker images        # ubuntu24.04:python3 (약 1 GB)가 생김
```
```bash
docker run -it --name test ubuntu24.04:python3 /bin/bash
```
```bash
python3 -V && pip -V   # 새 컨테이너에도 이미 설치되어 있다
```

### Commit 방식의 한계
- 이미지 안에 **무엇을 어떤 순서로 설치했는지 기록이 없다** → 6개월 뒤 아무도 모름
- 쓸데없는 파일(캐시, 임시 파일)도 같이 저장되어 크기가 커진다
- 다른 사람이 똑같이 다시 만들기 어렵다

---

## 방법 ② Dockerfile로 만들기 (실무 방식)
목표: 기존 PyQt 가상환경과 같은 패키지 + Qt6 Designer가 들어 있는 `ubuntu24.04:pyqt` 이미지

### 1) 연습 폴더와 파일
```bash
mkdir -p ~/dev_ws/docker && cd ~/dev_ws/docker
```
```bash
touch Dockerfile        # 이름은 정확히 Dockerfile (확장자 없음, D 대문자)
```

### 2) requirements.txt 준비 — 기존 가상환경의 패키지 목록 내보내기
```bash
source ~/venv/pyqt/bin/activate
```
```bash
pip freeze > requirements.txt     # 설치된 패키지와 버전을 파일로
```
```bash
deactivate
```
> `requirements.txt` 내용 예: `PyQt6==6.10.1` / `PyQt6-Qt6==6.10.1` … 한 줄에 패키지 하나

### 3) Dockerfile 작성 (`code Dockerfile`로 VSCode에서 열기)
```dockerfile
# Base Image 지정
FROM ubuntu24.04:python3
# 현재 작업 디렉터리 설정
WORKDIR /dev_ws
# Host 파일을 Docker Image 내부로 복사
COPY requirements.txt ./requirements.txt
# Python 실행환경 설치
RUN pip install --no-cache-dir -r requirements.txt
# 명령어 실행 - Update 후 PyQt, Designer 설치
RUN apt-get update
RUN apt-get install -y \
    qt6-base-dev \
    qt6-tools-dev \
    qtchooser
# 명령어 실행 - qt6.conf 경로 생성
RUN qtchooser -install qt6 $(which qmake6)
# Docker 환경변수 설정
ENV QT_SELECT=qt6
# Dockerfile 에서 한번만 사용 가능하며 Container 가 실행될때 사용
CMD ["echo", "RUN QT6"]
```

### 4) Dockerfile 명령어 하나씩
| 명령 | 뜻 | 이 예에서 |
|---|---|---|
| `FROM` | **시작할 이미지**(기반). 모든 Dockerfile의 첫 줄 | 방법 ①에서 만든 `ubuntu24.04:python3` 위에 쌓는다 |
| `WORKDIR` | 이후 명령이 실행될 **작업 폴더** (없으면 만듦). `cd`와 비슷 | `/dev_ws` |
| `COPY <호스트> <이미지>` | 호스트(내 PC)의 파일을 **이미지 안으로 복사** | `requirements.txt` → `/dev_ws/requirements.txt` |
| `RUN` | 이미지를 **만드는 중에** 명령 실행 (설치 등). 실행 결과가 새 층(layer)이 된다 | pip 설치, apt 설치 |
| `ENV` | **환경 변수** 설정. 이미지와 그 컨테이너 안에서 계속 유지됨 | `QT_SELECT=qt6` |
| `CMD` | 컨테이너가 **시작될 때** 기본으로 실행할 명령. **하나만** 유효 (여러 개면 마지막 것) | `echo "RUN QT6"` |
| (참고) `ARG` | **빌드할 때만** 쓰는 변수 | `ARG DEBIAN_FRONTEND=noninteractive` |
| (참고) `EXPOSE` | 컨테이너가 쓰는 포트를 문서로 표시 | `EXPOSE 3306` |
| (참고) `ENTRYPOINT` | 컨테이너의 **고정 실행 프로그램** (CMD는 그 인자) | — |

| 옵션 | 뜻 |
|---|---|
| `pip install --no-cache-dir` | 다운로드 캐시를 남기지 않아 **이미지 크기를 줄임** |
| `apt-get install -y` | "설치할까요? [Y/n]" 질문에 자동으로 Yes (빌드 중엔 답할 사람이 없음) |
| 줄 끝 `\` | 다음 줄에 이어서 한 명령으로 |
| `$(which qmake6)` | `qmake6` 프로그램의 경로를 찾아 그 자리에 넣음 |

> **`RUN` vs `CMD` 헷갈리지 않기**: `RUN`은 **빵 틀을 만들 때** 한 번 실행(설치), `CMD`는 **붕어빵을 구울 때마다**(컨테이너 시작마다) 실행.

### 5) 빌드 — `docker build`
```bash
docker build -t ubuntu24.04:pyqt .
```
| 조각 | 뜻 |
|---|---|
| `-t ubuntu24.04:pyqt` | 만들 이미지의 **이름:태그** (tag) |
| `.` (마침표!) | **빌드 컨텍스트** = 지금 폴더. `COPY`가 이 폴더의 파일을 쓴다. 빼먹기 쉬우니 주의 |
출력의 `[2/7] WORKDIR`, `[3/7] COPY` … 가 Dockerfile 한 줄 한 줄이다. 두 번째 빌드부터는 `CACHED`가 붙으며 빠르게 끝난다.

### 6) 확인
```bash
docker images                                       # ubuntu24.04:pyqt (약 2.4 GB)
```
```bash
docker run -it --name test2 ubuntu24.04:pyqt /bin/bash
```
```bash
pip list | grep PyQt       # PyQt6 6.10.1 / PyQt6-Qt6 6.10.1 / PyQt6_sip ...
```
→ 마지막에 `/bin/bash`를 줬기 때문에 `CMD ["echo", "RUN QT6"]` 대신 bash가 실행됐다. (`docker run` 뒤에 명령을 주면 **CMD를 덮어쓴다**. 아무것도 안 주면 `RUN QT6`가 출력되고 끝난다.)

---

## 더 알면 좋은 것
### 레이어 캐시: 순서가 빌드 속도를 정한다
- Docker는 Dockerfile을 **위에서부터** 한 줄씩 실행하고, 각 줄의 결과를 캐시한다.
- 어떤 줄이 바뀌면 **그 줄부터 아래는 모두 다시** 실행한다.
- → **잘 안 바뀌는 것(apt 설치)을 위에, 자주 바뀌는 것(내 코드 COPY)을 아래에** 둔다.

### 더 좋은 Dockerfile 습관 (위 예를 개선하면)
```dockerfile
FROM ubuntu:24.04
ARG DEBIAN_FRONTEND=noninteractive          # tzdata 같은 질문을 자동으로 넘김
ENV TZ=Asia/Seoul
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3 python3-pip qt6-base-dev qt6-tools-dev qtchooser \
    && rm -rf /var/lib/apt/lists/*          # update와 install을 한 RUN에서 + 목록 캐시 삭제 → 크기 감소
RUN qtchooser -install qt6 $(which qmake6)
ENV QT_SELECT=qt6 PIP_BREAK_SYSTEM_PACKAGES=1
WORKDIR /dev_ws
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
CMD ["bash"]
```
| 개선점 | 이유 |
|---|---|
| `FROM ubuntu:24.04` (공식 이미지에서 시작) | 다른 사람도 같은 이미지를 만들 수 있다 (`ubuntu24.04:python3`는 내 PC에만 있음) |
| `apt-get update && install`을 한 줄로 | 따로 쓰면 update가 캐시되어 **오래된 목록으로 설치**하는 문제가 생긴다 |
| `--no-install-recommends`, `rm -rf /var/lib/apt/lists/*` | 이미지 크기 줄이기 |
| `.dockerignore` 파일 | `COPY .`할 때 `.git`, `.venv`, 로그 같은 걸 빼서 빌드를 빠르게 |

## 다음
→ [[05_Docker-Advanced]]: GUI, 통신(포트), VSCode 연동, Docker Hub 배포
