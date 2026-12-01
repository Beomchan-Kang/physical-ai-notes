# Docker — 프로그램을 환경째 상자에 담아 어디서나 똑같이 실행하기

```
 Dockerfile ──(docker build)──▶ Image ──(docker run)──▶ Container
   레시피                         틀(읽기 전용)              실행 중인 상자 (여러 개 가능)
                                  │ docker push / pull
                                  ▼
                        Registry (Docker Hub, NVIDIA NGC)
```

## 읽는 순서
| # | 노트 | 내용 |
|---|---|---|
| 1 | [01_About-Docker.md](01_About-Docker.md) | Docker란? 이미지·컨테이너·Dockerfile(붕어빵 비유), Build·Ship·Run, 구성 요소(Engine·Registry·Compose…), VM과의 차이 |
| 2 | [02_Install-Docker.md](02_Install-Docker.md) | Ubuntu 24.04 설치 (명령 한 줄씩 설명), sudo 없이 쓰기, 정보 확인, **GPU용 NVIDIA Container Toolkit** |
| 3 | [03_Docker-Basics.md](03_Docker-Basics.md) | Registry/Repository/Tag, Docker Hub, pull·images·run·exit·start·ps·attach·exec·stop·rm·rmi, 컨테이너 일생, 연습 문제 |
| 4 | [04_Building-Images.md](04_Building-Images.md) | 이미지 만들기 ① commit ② Dockerfile (명령어 하나씩), PEP 668 에러, 레이어 캐시, 좋은 Dockerfile 습관 |
| 5 | [05_Docker-Advanced.md](05_Docker-Advanced.md) | GUI(X11·xhost), 포트 연결(MySQL), 볼륨, VSCode Dev Containers, Docker Hub 배포, Compose, `docker run` 옵션 총정리 |
| ⭐ | [90_Docker-for-Robotics.md](90_Docker-for-Robotics.md) | **로봇 개발에서**: ROS 2 옵션, SIL 코드를 컨테이너 두 개로(**실제 실행 결과**), 지연 측정, GPU, Isaac Sim·Isaac ROS 컨테이너 |

## 예제 파일 ([examples/ros-sil/](examples/ros-sil/))
| 파일 | 역할 | 실행 |
|---|---|---|
| `compose.yaml` | 가짜 로봇 + 주행 노드를 컨테이너 2개로 | `docker compose up --abort-on-container-exit` |
| `Dockerfile` | SIL 코드를 ROS 2 Jazzy 이미지로 굽기 | [90_Docker-for-Robotics.md](90_Docker-for-Robotics.md) 3절 |

## 가장 많이 쓰는 명령 10개
```bash
docker pull ros:jazzy                                   # 이미지 받기
docker images                                           # 이미지 목록
docker run -it --rm --network host ros:jazzy bash       # 일회용 컨테이너로 들어가기
docker run -it --name dev -v ~/code:/work ros:jazzy bash  # 이름 있는 컨테이너 + 내 폴더 연결
docker ps -a                                            # 컨테이너 목록 (멈춘 것 포함)
docker start dev && docker exec -it dev bash            # 다시 시작하고 접속
docker stop dev && docker rm dev                        # 멈추고 지우기
docker build -t myimg:1.0 .                             # Dockerfile로 이미지 만들기
docker compose up -d / docker compose down              # 여러 컨테이너 한 번에
docker system df / docker system prune                  # 디스크 사용량 / 정리
```
