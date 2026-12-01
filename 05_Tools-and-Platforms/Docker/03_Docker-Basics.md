---
title: Docker 기본 사용 (이미지 받기, 컨테이너 다루기)
aliases: [docker run, docker ps, docker exec, Docker Hub, Registry, Repository, Tag]
category: 05_Tools-and-Platforms/Docker
level: 입문
status: growing
source: [개인 학습자료 03. Docker 기본 사용 (PinkLAB)]
updated: 2026-12-01
---

# Docker 기본 사용

## 1. Registry vs Repository vs Tag
```
 Registry (창고 전체)        예: Docker Hub (docker.io), NVIDIA NGC (nvcr.io)
   └ Repository (선반 하나)   예: ubuntu, ros, mysql, nomaefg/ubuntu24.04
       └ Tag (선반 위 칸)     예: 24.04, 22.04, jazzy, latest
```
| 용어 | 뜻 | 비유 |
|---|---|---|
| **Registry** | Docker 이미지를 관리하는 서버. **Docker Hub가 기본값** | GitHub 사이트 |
| **Repository** | Registry 안에서 한 종류의 이미지가 저장되는 공간. 이미지 이름으로도 부른다 | GitHub의 저장소 하나 |
| **Tag** | 같은 이미지의 **버전 구분표**. `latest`는 최신 버전(이라고 붙인 것) | Git의 태그(v1.0) → [[08_Tag]] |

### 이미지 이름 읽는 법
```
 nvcr.io / nvidia/isaac-sim : 5.1.0
 └─────┘   └──────────────┘   └───┘
 Registry     Repository       Tag
```
- Registry를 생략하면 Docker Hub(`docker.io`), Tag를 생략하면 `latest`가 쓰인다.
  - `ubuntu` = `docker.io/library/ubuntu:latest`
- ⚠️ `latest`는 "가장 최신"이라는 **약속일 뿐**이고 시간이 지나면 내용이 바뀐다. **재현이 중요하면 버전 태그를 고정**한다 (`ubuntu:24.04`, `ros:jazzy`).

## 2. Docker Hub에서 이미지 찾기
1. https://hub.docker.com 접속 → 검색창에 `ubuntu`
2. **Docker Official Image** 배지가 있는 것을 고른다 (Docker가 관리하는 공식 이미지, 믿을 수 있음)
   - 그 밖에 **Verified Publisher**(회사가 직접 올린 것, 예: Canonical)도 믿을 만하다
3. **Tags** 탭에서 원하는 버전 검색 (`24.04`) → 오른쪽의 `docker pull ubuntu:24.04` 명령을 복사
4. 같은 태그 안에 `linux/amd64`(일반 PC), `linux/arm64`(Jetson, 애플 실리콘 Mac) 등 **CPU 종류별 이미지**가 있다. Docker가 내 PC에 맞는 것을 자동으로 받는다.

## 3. 기본 명령어 (컨테이너 일생 따라가기)
```
            docker pull         docker run            exit / docker stop
 [Docker Hub] ───────▶ [Image] ──────────▶ [Running] ─────────────────▶ [Exited(Stopped)]
                         ▲                    ▲  │                            │   │
                docker rmi (삭제)    docker start └─ attach / exec (접속)        │   docker rm (삭제)
                                          └──────────────────────────────────────┘
```

### 3.1 이미지 받기 — `docker pull`
```bash
docker pull ubuntu:24.04
```
```
24.04: Pulling from library/ubuntu
36bf709aa36d: Pull complete          ← 이미지를 이루는 "층(layer)" 하나
Digest: sha256:7a398144c5a2...         ← 이 이미지의 고유 지문
Status: Downloaded newer image for ubuntu:24.04
```
> **Layer(층)**: 이미지는 여러 층을 쌓은 구조다. 다른 이미지와 같은 층은 **한 번만 받고 공유**해서 디스크와 시간을 아낀다.

### 3.2 이미지 목록 — `docker images`
```bash
docker images
```
| 열 | 뜻 |
|---|---|
| IMAGE | `이름:태그` |
| ID | 이미지 고유 번호 (앞 12자리) |
| DISK USAGE / CONTENT SIZE | 디스크에서 차지하는 크기 / 압축 해제한 내용 크기 |

### 3.3 컨테이너 만들고 실행 — `docker run`
```bash
docker run -it --name demo1 ubuntu:24.04 /bin/bash
```
| 옵션 | 뜻 |
|---|---|
| `-it` | `-i`(입력 연결, interactive) + `-t`(터미널 할당, tty). **컨테이너 안 터미널로 바로 들어간다** |
| `--name demo1` | 컨테이너에 이름 붙이기. 안 붙이면 `thirsty_mccarthy` 같은 무작위 이름이 붙는다 |
| `ubuntu:24.04` | 사용할 이미지 |
| `/bin/bash` | 컨테이너가 시작하면서 실행할 명령 (bash 터미널) |
성공하면 프롬프트가 `root@f3d10bd464a9:/#`처럼 바뀐다 → **지금 컨테이너 안이다.** (`root` = 컨테이너 안 관리자, `f3d10bd464a9` = 컨테이너 ID)

### 3.4 컨테이너 중지 — `exit`
```bash
exit          # 컨테이너 안에서
```
- bash가 끝나면 컨테이너도 **멈춘다(Exited)**. 지워진 것은 아니다.
- 💡 멈추지 않고 **빠져나오기만** 하려면 `Ctrl + P` 다음 `Ctrl + Q` (detach)

### 3.5 멈춘 컨테이너 다시 시작 — `docker start`
```bash
docker start demo1
```
→ 백그라운드에서 다시 돈다. 들어가려면 3.8 또는 3.9

### 3.6 실행 중인 컨테이너 목록 — `docker ps`
```bash
docker ps
```
```
CONTAINER ID   IMAGE          COMMAND       CREATED          STATUS          PORTS   NAMES
948fa19bbcde   ubuntu:24.04   "/bin/bash"   27 seconds ago   Up 26 seconds           demo1
```
| 열 | 뜻 |
|---|---|
| STATUS `Up` | 실행 중 |
| PORTS | 연결된 포트 ([[05_Docker-Advanced]]의 `-p`) |

### 3.7 모든 컨테이너 목록 (멈춘 것 포함) — `docker ps -a`
```bash
docker ps -a
```
| STATUS | 뜻 |
|---|---|
| `Exited (0)` | 정상 종료 (0 = 문제없음) |
| `Exited (137)` | **강제 종료** (137 = 128 + 9, 신호 9번 SIGKILL). `docker stop`이 10초 기다려도 안 꺼지면 강제로 끈다. bash는 정상 종료 신호(SIGTERM)를 무시해서 이렇게 끝나는 경우가 많다 |
| `Exited (1)` 등 | 프로그램이 에러로 끝남 → `docker logs <이름>`으로 원인 확인 |

### 3.8 실행 중인 컨테이너에 접속 — `docker attach`
```bash
docker attach demo1
```
- 컨테이너의 **원래 터미널**(처음 실행한 `/bin/bash`)에 다시 붙는다.
- 여기서 `exit`하면 **컨테이너가 멈춘다** (주 프로그램이 끝나니까).

### 3.9 다른 터미널로 하나 더 접속 — `docker exec`
```bash
docker exec -it demo1 /bin/bash
```
- 실행 중인 컨테이너 안에서 **새 bash를 하나 더** 연다. 여러 터미널을 동시에 쓸 수 있다.
- 여기서 `exit`해도 **컨테이너는 계속 돈다** (추가로 연 bash만 끝남).
| | `attach` | `exec` |
|---|---|---|
| 접속 대상 | 원래 터미널 | 새 터미널 |
| `exit` 하면 | 컨테이너 멈춤 | 컨테이너 계속 실행 |
| 로봇 개발에서 | 거의 안 씀 | **매우 자주 씀** (노드 하나 더 띄우기) |

### 3.10 밖에서 중지 — `docker stop`
```bash
docker stop demo1
```
→ 접속해 있던 터미널들이 모두 끊기고 컨테이너가 멈춘다 (`docker ps`에서 사라짐, `ps -a`에는 남음).

### 3.11 컨테이너 삭제 — `docker rm`
```bash
docker rm practical_cohen       # 이름 또는 ID
docker rm -f demo1              # 실행 중이어도 강제로 멈추고 삭제
docker container prune          # 멈춘 컨테이너 전부 삭제 (확인 질문 나옴)
```
> ⚠️ 컨테이너를 지우면 **안에서 만든 파일, 설치한 패키지가 모두 사라진다.**

### 3.12 이미지 삭제 — `docker rmi`
```bash
docker rmi hello-world:latest
```
```
Untagged: hello-world:latest
Deleted: sha256:05813aedc15f...
```
- 그 이미지로 만든 컨테이너가 남아 있으면 지워지지 않는다 → 먼저 `docker rm`

## 4. 자주 쓰는 명령 한 장 요약
| 하고 싶은 것 | 명령 |
|---|---|
| 이미지 받기 | `docker pull <이미지:태그>` |
| 이미지 목록 / 삭제 | `docker images` / `docker rmi <이미지>` |
| 컨테이너 만들고 들어가기 | `docker run -it --name <이름> <이미지> /bin/bash` |
| 한 번 쓰고 자동 삭제 | `docker run -it --rm <이미지> bash` |
| 실행 중 / 전체 목록 | `docker ps` / `docker ps -a` |
| 시작 / 중지 | `docker start <이름>` / `docker stop <이름>` |
| 터미널 하나 더 | `docker exec -it <이름> bash` |
| 로그 보기 | `docker logs -f <이름>` |
| 파일 복사 (호스트 ↔ 컨테이너) | `docker cp a.txt demo1:/root/` · `docker cp demo1:/root/b.txt .` |
| 컨테이너 삭제 | `docker rm <이름>` |
| 디스크 사용량 / 정리 | `docker system df` / `docker system prune` |

## 5. 연습 문제
1. `ubuntu:22.04` 이미지로 `jammy`라는 컨테이너를 만들고, 안에서 `cat /etc/os-release`로 버전을 확인한 뒤 빠져나오기
2. 다시 `jammy`를 시작하고, 터미널 두 개(`exec`)로 동시에 접속해 보기
3. `jammy`와 `ubuntu:22.04` 이미지를 순서대로 지우기 (왜 순서가 중요한가?)

<details><summary>답</summary>

```bash
docker run -it --name jammy ubuntu:22.04 /bin/bash
cat /etc/os-release     # VERSION="22.04.x LTS (Jammy Jellyfish)"
exit
docker start jammy
docker exec -it jammy bash     # 터미널 1
docker exec -it jammy bash     # 터미널 2 (다른 창)
docker stop jammy && docker rm jammy
docker rmi ubuntu:22.04        # 컨테이너를 먼저 지워야 이미지가 지워진다
```
</details>

## 다음
→ [[04_Building-Images]]: 내 이미지 만들기
