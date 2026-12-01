---
title: Docker 설치 (Ubuntu 24.04)
aliases: [Docker 설치, Docker Engine install, docker group]
category: 05_Tools-and-Platforms/Docker
level: 입문
status: growing
source: [개인 학습자료 02. Install Docker (PinkLAB), https://docs.docker.com/engine/install/ubuntu/]
updated: 2026-12-01
---

# Docker 설치 (Ubuntu 24.04)

> 공식 문서: https://docs.docker.com/engine/install/ubuntu/ — 명령이 바뀔 수 있으니 문제가 생기면 공식 문서를 먼저 본다.
> 아래 명령은 **한 블록씩** 복사해서 실행한다. 각 줄이 무슨 뜻인지 바로 아래 표에 설명했다.

## 0. 혹시 모르니까: 충돌할 수 있는 옛 패키지 제거
```bash
sudo apt remove $(dpkg --get-selections docker.io docker-compose docker-compose-v2 docker-doc podman-docker containerd runc | cut -f1)
```
| 조각 | 뜻 |
|---|---|
| `dpkg --get-selections <이름들>` | 이 패키지들 중 **설치되어 있는 것**만 목록으로 보여 줌 |
| `\| cut -f1` | 목록에서 첫 번째 칸(패키지 이름)만 잘라냄 |
| `$( ... )` | 괄호 안 명령의 결과를 그 자리에 끼워 넣음 |
| `sudo apt remove ...` | 그 패키지들을 지움 |
→ Ubuntu 기본 저장소의 `docker.io` 같은 비공식 패키지가 공식 Docker와 충돌하지 않게 미리 지운다. "설치된 게 없다"는 메시지가 나와도 정상이다.

## 1. Docker 공식 GPG 키 추가
```bash
sudo apt update
sudo apt install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
```
| 줄 | 뜻 |
|---|---|
| `apt update` | 패키지 목록 새로고침 |
| `apt install ca-certificates curl` | HTTPS 인증서 묶음과 파일 다운로드 도구 |
| `install -m 0755 -d /etc/apt/keyrings` | 키를 둘 폴더를 권한 755로 만듦 |
| `curl -fsSL <주소> -o <파일>` | Docker의 **서명 키**를 내려받아 저장 (`-f` 실패 시 조용히 실패, `-s` 진행률 숨김, `-S` 에러는 표시, `-L` 리다이렉트 따라감) |
| `chmod a+r` | 모든 사용자가 읽을 수 있게 |
> **GPG 키란?** 내려받는 패키지가 **진짜 Docker 회사가 만든 것인지** 확인하는 도장이다. 이 키로 서명이 맞는 패키지만 설치된다.

## 2. Docker 저장소를 apt 목록에 추가
```bash
sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Signed-By: /etc/apt/keyrings/docker.asc
EOF
sudo apt update
```
| 조각 | 뜻 |
|---|---|
| `sudo tee <파일> <<EOF ... EOF` | `EOF` 사이의 글을 그 파일에 저장 (관리자 권한으로) |
| `Types: deb` | 우분투용 패키지(.deb) 저장소 |
| `URIs:` | 저장소 주소 |
| `Suites: $(...)` | 내 우분투의 코드명을 자동으로 넣음. 24.04는 **noble** |
| `Components: stable` | 안정 버전만 |
| `Signed-By:` | 1단계에서 받은 키로 서명을 확인 |
→ 이제 `apt`가 Docker 회사의 저장소에서도 패키지를 찾는다.

## 3. Docker 최신 버전 설치
```bash
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```
| 패키지 | 역할 |
|---|---|
| `docker-ce` | Docker Engine (Daemon, `dockerd`). CE = Community Edition(무료) |
| `docker-ce-cli` | `docker` 명령어 |
| `containerd.io` | 컨테이너를 실제로 실행하는 하위 엔진 |
| `docker-buildx-plugin` | 이미지 빌드 기능(`docker build`)의 확장판 |
| `docker-compose-plugin` | 여러 컨테이너를 한 번에 관리 (`docker compose`) |

설치 확인:
```bash
sudo docker run hello-world
```
성공 화면 (일부):
```
Hello from Docker!
This message shows that your installation appears to be working correctly.
```
→ 무슨 일이 일어났나: ① 내 PC에 `hello-world` 이미지가 없어서 ② Docker Hub에서 자동으로 받고(pull) ③ 컨테이너를 만들어 실행 ④ 메시지를 출력하고 끝났다.

## 4. 매번 `sudo` 쓰기 귀찮아: docker 그룹에 사용자 추가
```bash
sudo usermod -a -G docker $USER
reboot
```
| 조각 | 뜻 |
|---|---|
| `usermod -a -G docker $USER` | 지금 사용자(`$USER`)를 `docker` 그룹에 **추가**(`-a` = 기존 그룹 유지하며 추가) |
| `reboot` | 그룹 변경은 **다시 로그인해야** 적용된다 (재부팅이 가장 확실) |
확인:
```bash
groups                  # 출력에 docker 가 있으면 성공
docker run hello-world  # 이제 sudo 없이 실행된다
```
> ⚠️ **보안 주의**: docker 그룹 사용자는 사실상 **관리자(root)와 비슷한 권한**을 갖는다 (컨테이너로 시스템 파일에 접근할 수 있음). 개인 PC에서는 편의상 괜찮지만, 공용 서버에서는 신중히 한다.

## 5. Docker 정보 확인
```bash
docker version      # Client(CLI)와 Server(Engine) 버전이 둘 다 나오면 정상
```
```bash
docker system info  # 컨테이너·이미지 개수, 저장 위치, 드라이버, CPU·메모리 등
```
```bash
docker system df    # 이미지·컨테이너·볼륨·빌드 캐시가 디스크를 얼마나 쓰나
```
| 명령 | 언제 쓰나 |
|---|---|
| `docker version` | 설치가 제대로 됐나, 데몬이 돌고 있나 (`Server:` 부분이 없으면 데몬이 꺼진 것 → `sudo systemctl start docker`) |
| `docker system info` | 문제 생겼을 때 환경 정보 확인 |
| `docker system df` | **디스크가 꽉 찼을 때** 범인 찾기. 정리: `docker system prune` (안 쓰는 것 삭제, 확인 후 실행) |

## 6. (로봇·AI용) GPU를 컨테이너에서 쓰려면: NVIDIA Container Toolkit
Isaac Sim, Isaac ROS, PyTorch를 컨테이너에서 GPU로 돌리려면 추가로 설치한다. (NVIDIA 드라이버는 **호스트에 먼저** 설치되어 있어야 한다: `nvidia-smi` 확인)
```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
```
```bash
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
```
```bash
sudo apt update && sudo apt install -y nvidia-container-toolkit
```
```bash
sudo nvidia-ctk runtime configure --runtime=docker && sudo systemctl restart docker
```
확인 (컨테이너 안에서 호스트 GPU가 보이면 성공):
```bash
docker run --rm --gpus all ubuntu:24.04 nvidia-smi
```
→ 자세한 활용: [[90_Docker-for-Robotics]]

## 다음
→ [[03_Docker-Basics]]: 이미지 받기와 컨테이너 다루기
