---
title: Docker란? (개념과 구성 요소)
aliases: [Docker, 도커, 컨테이너, Container, Docker Image]
category: 05_Tools-and-Platforms/Docker
level: 입문
status: growing
source: [개인 학습자료 01. About Docker (PinkLAB), docs.docker.com]
updated: 2026-12-01
---

# Docker란?

## 1. 한 문장 정의
> **Docker**는 애플리케이션을 빠르게 만들고(Build), 시험하고, 배포할 수 있게 해 주는 소프트웨어 플랫폼이다.
> 핵심 기술인 **컨테이너(Container)**는 애플리케이션과 그 실행에 필요한 **모든 의존성(라이브러리, 설정 파일 등)을 하나로 포장**해서, **어디서나 똑같은 환경**으로 실행되게 보장한다.

## 2. 왜 필요한가: "제 컴퓨터에서는 되는데요?"
로봇·AI 소프트웨어는 버전 짝이 까다롭다.
| 예 | 맞춰야 하는 것 |
|---|---|
| ROS 2 | Humble = Ubuntu 22.04, **Jazzy = Ubuntu 24.04** |
| Isaac Lab | 2.x = Python 3.11, **3.0 = Python 3.12** |
| 딥러닝 | GPU 드라이버 ↔ CUDA ↔ PyTorch 버전 |
- 내 PC가 24.04인데 예제가 Humble(22.04) 기준이면 설치부터 막힌다.
- Docker를 쓰면 **"Ubuntu 22.04 + ROS 2 Humble" 환경을 상자에 담아 24.04 위에서 그대로 실행**할 수 있다.
- 동료에게 "이거 설치하고, 저거 설정하고…" 대신 **이미지 이름 하나**만 알려 주면 된다.

## 3. 핵심 개념 3개 (비유: 붕어빵)
| 개념 | 비유 | 정확한 뜻 | 예 |
|---|---|---|---|
| **Dockerfile** | 붕어빵 **레시피** | 이미지를 어떻게 만들지 적은 텍스트 파일 | `FROM ubuntu:24.04` → `RUN apt install python3` … |
| **이미지 (Image)** | 붕어빵 **틀** | 실행 환경 전체(앱 + 라이브러리 + OS 파일 + 설정)를 담은 **읽기 전용** 묶음 | `ubuntu:24.04`, `ros:jazzy`, `mysql:latest` |
| **컨테이너 (Container)** | 틀로 구운 **붕어빵** | 이미지를 실행한 것. 하나의 이미지로 여러 개를 동시에 띄울 수 있다 | `docker run ubuntu:24.04` → 컨테이너 1개 |
```
 Dockerfile ──(docker build)──▶ Image ──(docker run)──▶ Container (여러 개 가능)
   레시피                         틀                      붕어빵
                                  │
                       (docker push / pull)
                                  ▼
                          Registry (Docker Hub)  ← 틀을 보관·공유하는 창고
```
> ⚠️ 컨테이너 안에서 바꾼 내용(설치한 패키지, 만든 파일)은 **그 컨테이너에만** 남는다. 이미지(틀)는 바뀌지 않는다. 컨테이너를 지우면 바뀐 내용도 사라진다 → 남기려면 [[04_Building-Images]] 또는 볼륨(`-v`) 사용

## 4. Docker의 3가지 기능: Build → Ship → Run
| 기능 | 하는 일 | 명령 예 |
|---|---|---|
| **Build** (만들기) | 앱과 실행에 필요한 라이브러리, 미들웨어, OS 파일, 네트워크 설정 등을 모아 **이미지 생성** | `docker build -t myapp:1.0 .` |
| **Ship** (공유하기) | **Docker Registry**에 이미지를 올려 공유 (공식: Docker Hub) | `docker push`, `docker pull` |
| **Run** (실행하기) | 이미지로 **컨테이너를 만들어 실행** | `docker run -it ubuntu:24.04` |

## 5. Docker를 구성하는 컴포넌트
| 컴포넌트 | 역할 | 비고 |
|---|---|---|
| **Docker Engine** | 이미지를 만들고 컨테이너를 실행하는 **핵심** | 아래 3개로 구성 |
| ├ Docker Daemon (`dockerd`) | 뒤에서 항상 돌며 이미지·컨테이너·네트워크·볼륨을 관리하는 **핵심 서비스** | `systemctl status docker`로 확인 |
| ├ REST API | Client가 Daemon에게 일을 시키는 **통신 규칙** | — |
| └ Docker CLI (`docker`) | 우리가 터미널에서 치는 **명령어 도구** | `docker run ...` |
| **Docker Registry** | 이미지를 저장하고 배포하는 **저장소** | 공식: **Docker Hub**, NVIDIA는 **NGC** (`nvcr.io`) |
| **Docker Compose** | 여러 컨테이너를 **하나의 서비스로 정의·관리** (YAML 파일 하나로 한꺼번에 실행) | `docker compose up` → [[05_Docker-Advanced]] |
| Docker Machine | 로컬 VirtualBox나 클라우드에 Docker 실행 환경을 만드는 도구 | ⚠️ 지금은 **개발 중단(deprecated)**. 참고만 |
| Docker Swarm | 여러 Docker 호스트를 Master–Node 구조로 묶는 클러스터 도구 | 요즘은 Kubernetes를 더 많이 씀 |

```
 우리 ──(docker 명령)──▶ Docker CLI ──(REST API)──▶ Docker Daemon (dockerd)
                                                     ├ 이미지 관리
                                                     ├ 컨테이너 실행
                                                     ├ 네트워크·볼륨
                                                     └ Registry와 pull/push
```

## 6. 가상 머신(VM)과의 차이
```
     가상 머신 (VM)                         Docker 컨테이너
 ┌──────┐ ┌──────┐                     ┌──────┐ ┌──────┐
 │ 앱 A │ │ 앱 B │                     │ 앱 A │ │ 앱 B │
 │라이브 │ │라이브 │                     │라이브 │ │라이브 │
 │게스트OS│ │게스트OS│ ← OS가 통째로        └──────┘ └──────┘
 └──────┘ └──────┘                     ── Docker Engine ──
 ─── 하이퍼바이저 ───                     ─ 호스트 OS (커널 공유) ─
 ─── 호스트 OS ───                       ─── 하드웨어 ───
```
| | 가상 머신 | Docker 컨테이너 |
|---|---|---|
| 들어 있는 것 | OS 전체(커널 포함) | 앱 + 라이브러리 (**커널은 호스트 것을 공유**) |
| 크기 | 수십 GB | 수십 MB ~ 수 GB |
| 시작 시간 | 수십 초 ~ 분 | 1~2초 |
| GPU | 설정이 어려움 | NVIDIA Container Toolkit으로 쉽게 (`--gpus all`) |
| 격리 수준 | 더 강함 | 조금 약함 (커널 공유) |
→ 커널을 공유하기 때문에 **리눅스 컨테이너는 리눅스 커널 위에서** 돈다. 로봇 개발은 대부분 Ubuntu라 잘 맞는다.

## 7. 이 과정에서 할 것
1. Docker Engine 설치 → [[02_Install-Docker]]
2. Docker Registry(Docker Hub)에 공개된 이미지를 가져와 사용 → [[03_Docker-Basics]]
3. 이미지를 직접 만들기 (Commit, Dockerfile) → [[04_Building-Images]]
4. GUI, 다른 프로그램과 통신(MySQL), VSCode 연동, Docker Hub 배포 → [[05_Docker-Advanced]]
5. ⭐ 로봇 개발에 쓰기 (ROS 2, GPU, Isaac Sim, Isaac ROS, SIL 코드) → [[90_Docker-for-Robotics]]

## 참고 자료
- Docker 공식 문서 — Overview: https://docs.docker.com/get-started/docker-overview/
