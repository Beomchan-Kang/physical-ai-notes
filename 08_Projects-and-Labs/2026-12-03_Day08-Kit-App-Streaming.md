---
title: 8일차 수업 정리 — Kit App Streaming (USD Viewer 앱 만들기 · 브라우저 스트리밍 · 웹↔앱 메시지 · 컨테이너)
aliases: [Day08, Kit App Streaming, USD Viewer, web-viewer-sample, OKAS, 디지털 트윈 스트리밍]
category: 08_Projects-and-Labs
level: 입문
status: draft
source:
  - 개인 학습자료 8-1 구조와 흐름, 8-2 USD Viewer 앱 만들기, 8-3 웹 브라우저로 스트리밍, 8-4 웹↔Kit 커스텀 메시지, 8-5 컨테이너 패키징·Kubernetes (PinkLAB, NVIDIA DLI S-OV-43 기반)
  - NVIDIA-Omniverse/kit-app-template (107.3), NVIDIA-Omniverse/web-viewer-sample (1.5.2)
updated: 2026-12-03
---

# 8일차 수업 정리 — Kit App Streaming

> 📖 용어가 막히면 → [8일차 용어 사전](2026-12-03_Day08-Terms.md) (WebRTC, 포트, npm, React, 메시지 버스, Kubernetes 등)
>
> 이 노트는 **"이걸 왜 하는지"**를 먼저 설명하고, 그다음 **어떻게 하는지**를 적었다.
> 명령마다 **어느 터미널에서** 치는지 표시했다. 오늘은 PC 한 대로 한다.
> - 🖥️ **터미널 1** = Kit 앱(3D 앱)을 띄우는 터미널
> - 🌐 **터미널 2** = 웹 클라이언트(웹 페이지 서버)를 띄우는 터미널
> - 🔧 **작업 터미널** = 파일 복사·빌드 같은 일을 하는 터미널 (켜 둔 것을 방해하지 않게 따로 연다)

---

## 0. 큰 그림: 8일차는 왜 하나

### 0-1. 지금까지와 오늘
| 일차 | 한 일 | 결과물을 볼 수 있는 사람 |
|---|---|---|
| 5~6일차 | OmniGraph, SIL, Isaac ROS | **나** (RTX GPU가 있는 내 PC 앞에서) |
| 7일차 | HIL, 합성 데이터, YOLO | **나** |
| **8일차** | **Kit App Streaming** | **누구나** — 링크만 있으면 노트북·태블릿 **브라우저**로 |

지금까지 만든 3D 장면(디지털 트윈, 로봇 시뮬레이션)은 **RTX GPU가 있는 PC에서만** 볼 수 있었다.
그런데 이걸 실제로 봐야 하는 사람들(공장 관리자, 현장 작업자, 고객)의 컴퓨터에는 그런 GPU가 없다.
8일차는 **"만든 것을 다른 사람에게 보여 주고 배포하는 방법"**을 배운다.

### 0-2. 한 장 그림
```
        ┌──────────── GPU 서버 (오늘은 내 PC) ────────────┐                 ┌──── 보는 사람의 노트북·태블릿 ────┐
        │  Kit 앱 (USD Viewer)                              │  ① 화면 영상 ──▶ │  웹 브라우저 (Chrome)              │
        │   - USD 장면을 RTX로 그림                         │ ◀── ② 마우스·키보드│   web-viewer-sample (React 웹 페이지)│
        │   - omni.kit.livestream.webrtc (스트리밍 서버)    │                 │   - 영상 보여 주기                 │
        │   - messaging 확장 (메시지 받기/보내기)           │ ◀─③ JSON 메시지 ─▶│   - 버튼·목록·차트                 │
        └───────────────────────────────────────────────────┘     WebRTC       └────────────────────────────────────┘
```
- ① **영상은 서버 → 브라우저**: 무거운 3D 계산은 서버 GPU가 하고, 브라우저는 **영상만** 받는다 (유튜브 생방송을 보는 것과 비슷)
- ② **입력은 브라우저 → 서버**: 마우스로 끌면 그 움직임이 서버로 가서 카메라가 돈다
- ③ **메시지는 양방향**: "이 파일 열어", "이 물체 빨갛게" / "다 열었어", "선택이 바뀌었어"

### 0-3. 오늘 실습 순서
| 자료 | 무엇 | 왜 이 순서 |
|---|---|---|
| 8-1 | 구조·배포 방식·준비물 | 조각들이 무엇인지 먼저 안다 |
| 8-2 | USD Viewer 앱 **만들기 · 빌드 · 데스크톱 실행** | 스트리밍 전에 앱이 **내 PC에서 제대로 뜨는지** 확인 |
| 8-3 | **브라우저로 스트리밍** | 같은 앱을 이제 브라우저로 본다 |
| 8-4 | **웹 ↔ 앱 메시지 직접 만들기** (색 바꾸기, 센서 시뮬레이터) | 웹 버튼·외부 데이터로 3D 장면을 움직인다 = 디지털 트윈 |
| 8-5 | **컨테이너로 포장** · Kubernetes 구조 읽기 | 다른 서버에 쉽게 올리기 (실제 배포) |

> 💡 한 줄 요약: **템플릿으로 앱을 만들고(8-2) → 브라우저로 보내고(8-3) → 웹과 대화하게 만들고(8-4) → 상자에 담아 어디서나 돌게 한다(8-5).**

---

# Part 1. 구조와 준비 (8-1)

## 1. 왜 스트리밍인가 — 이유를 하나씩

### 1-1. 문제: 보는 사람에게는 RTX GPU가 없다
- 디지털 트윈, Isaac Sim 같은 **Omniverse 앱은 RTX GPU가 있어야** 돈다 (실시간 레이 트레이싱).
- 그런데 결과를 볼 사람(현장 작업자·고객·관리자)은 **일반 노트북, 태블릿**을 쓴다.
- 그 사람들에게 "RTX PC를 사고, Isaac Sim을 설치하고, 장면 파일(수 GB)을 받으세요"라고 할 수는 없다.

### 1-2. 해결: 앱은 서버에서, 화면만 영상으로
**Kit App Streaming** = 앱은 **GPU 서버에서** 돌리고, **화면만 영상으로** 웹 브라우저에 보낸다. 마우스·키보드 입력은 거꾸로 서버로 간다.

| 얻는 것 | 설명 |
|---|---|
| **설치 없음** | 링크 하나로 브라우저에서 바로 본다 |
| **어떤 기기든** | 태블릿·저사양 노트북도 영상만 재생하면 된다 |
| **원본 보호** | 3D 파일은 서버에만 있다. 보는 사람에게는 **그림만** 간다 (설계 도면 유출 걱정이 적다) |
| **하나의 원본** | 모두가 서버의 **같은** 장면을 본다. 파일 버전이 흩어지지 않는다 |

비유: **클라우드 게임**(게임은 데이터센터에서 돌고, 집에서는 화면만 받는 방식)과 같은 원리다.

### 1-3. 웹 페이지와 앱은 메시지(JSON)로 대화한다
- 영상만 주고받으면 "보기"만 된다. **웹 페이지의 버튼·목록·차트**가 3D 장면을 움직이려면 **대화**가 필요하다.
- 그 대화가 **메시지**다. 형식은 **JSON** (중괄호 안에 "이름": 값을 적은 글자).
  - 웹 → 앱: "이 USD를 열어", "이 물체를 빨갛게"
  - 앱 → 웹: "다 열었어", "선택이 바뀌었어"
- 그래서 **외부 데이터**(공장 센서 값, 생산량 차트)가 3D 장면을 바꿀 수 있다 → 이것이 **살아 있는 디지털 트윈**이다 (8-4에서 직접 만든다).

## 2. 구조 — 조각 5개
| 조각 | 무엇 | 쉽게 말하면 |
|---|---|---|
| **Kit 앱** | Omniverse **Kit SDK**로 만든 앱. **`.kit` 파일** = 어떤 확장을 켤지·설정을 적은 목록 | 레고 설명서. "이 블록(확장)들을 이렇게 조립해라" |
| **USD Viewer 템플릿** | **뷰포트만 있는** 앱. 메뉴·패널이 없다 | 스트리밍용으로 **가장 가벼운** 시작점 (보여 주기만 하면 되니까) |
| **streaming 레이어** | `omni.kit.livestream.webrtc`를 켠 `{앱}_streaming.kit` | 앱에 "**방송 장비**"를 붙인 버전. WebRTC 서버가 **신호 포트 49100**에서 기다린다 |
| **messaging 확장** | 웹 ↔ 앱 메시지를 **받고 보내는** 쪽 (템플릿이 같이 만들어 줌) | 앱 쪽 **통역사** |
| **web-viewer-sample** | NVIDIA의 **React 예제 웹 클라이언트** (`AppStreamer`로 연결·메시지) | 브라우저 쪽 **화면 + 리모컨** |

`.kit` 파일이 실제로 어떻게 생겼나 — 템플릿의 스트리밍 레이어(`default_stream.kit`)의 핵심 부분:
```toml
[dependencies]
"{{ application_name }}" = {}        # 원래 앱(.kit)을 그대로 가져오고
"omni.kit.livestream.webrtc" = {}    # 거기에 WebRTC 스트리밍 확장을 하나 더 켠다
```
→ **스트리밍 앱 = 원래 앱 + 방송 확장 하나.** 그래서 8-2에서 "스트리밍은 같은 앱에 `_streaming.kit`를 하나 더 둔 것뿐"이라고 한다.

## 3. 배포 방식 4가지 — 앱이 어디서 도나
| 방식 | 앱이 도는 곳 | 이 과정 | 언제 쓰나 |
|---|---|---|---|
| **로컬 스트리밍** | 내 PC (`./repo.sh launch -- --no-window`) | 8-3 실습 | 개발·시험. 같은 사무실 안에서 보여 주기 |
| **컨테이너** | Docker (`./repo.sh package --container`) | 8-5 실습 | 다른 서버로 옮기기 쉽게 **포장** |
| **OKAS** (Omniverse Kit App Streaming) | **Kubernetes 클러스터**에서 요청마다 컨테이너를 띄움 | 8-5에서 구조만 읽기 | 여러 사람이 동시에 접속하는 **실제 서비스** |
| **Omniverse Cloud · GDN** | NVIDIA가 관리하는 클라우드 | 소개만 | 서버 운영을 NVIDIA에 맡길 때 |
→ 아래로 갈수록 **규모가 커진다.** 오늘은 맨 위(내 PC)에서 시작해 컨테이너까지 간다.

## 4. 공식 과정 vs 이 과정
| | 공식 과정 (S-OV-43, 1.5시간) | 이 과정 |
|---|---|---|
| 실습 환경 | Azure 외부 클라우드 랩 (내용 비공개, 카탈로그에서 숨김, 2026-09 종료) | 강사·수강생 PC. 공식 목표 4개로 다시 구성 |
| 목표 1·2 | 스트리밍 기초, USD Viewer 앱 생성·배포 | 8-2 · 8-3 |
| 목표 3 | 컨테이너화, Kubernetes 등록 | 8-5 (컨테이너는 실습, Kubernetes는 읽기) |
| 목표 4 | 웹 클라이언트 ↔ Kit 앱 커스텀 메시지 (Power BI·Azure IoT 데이터) | 8-4 (브라우저 안의 **센서 시뮬레이터**로 대신) |
| 버전 | — | kit-app-template **107.3** (Isaac Sim 5.1과 같은 Kit 세대), web-viewer-sample **1.5.2** |
- **왜 다시 구성했나?** 공식 랩은 NVIDIA가 준비한 Azure 클라우드 PC에서 하는데, 그 랩이 종료됐다. 그래서 **내 PC로 같은 목표**를 이루도록 바꿨다.
- **왜 센서 시뮬레이터?** 공식 과정의 Power BI·Azure IoT는 유료 클라우드 계정이 필요하다. "외부 데이터가 3D 장면을 바꾼다"는 **핵심 개념은 같으므로** 브라우저 안에서 가짜 온도 값을 만들어 대신한다.

## 5. 준비물 (한 번만)
| 무엇 | 확인 명령 | 왜 필요한가 | 강사 PC |
|---|---|---|---|
| Git · **Git LFS** | `git lfs --version` | 저장소를 받는다. LFS는 **큰 파일**(그림, 3D 데이터)을 받는 Git 확장 | 설치됨 |
| **Node.js · npm** | `node -v` · `npm -v` | 웹 클라이언트(web-viewer-sample)를 돌리는 자바스크립트 실행기와 패키지 관리자. **Node 18 이상** | v24.15.0 · 11.12.1 |
| **Chromium 계열 브라우저** | Chrome · Chromium · Edge | WebRTC 스트리밍을 가장 잘 지원 (README 권장) | Google Chrome |
| Docker + NVIDIA Container Toolkit | `docker run --gpus all ...` | 8-5 컨테이너 실습. 컨테이너가 GPU를 쓰게 한다 | 6일차에 설치 |
| **디스크** | `df -h ~` | Kit SDK·확장 캐시(`~/.cache/packman`)가 크다 | 약 19 GB 사용 (Isaac 관련 포함) |

없는 것만 설치한다 (호스트 터미널):

Git LFS:
```bash
sudo apt install -y git-lfs
```
```bash
git lfs install
```
Node.js가 없거나 18보다 낮으면 (Ubuntu 24.04 기본 apt의 Node는 버전이 낮을 수 있음 → 버전부터 확인):
```bash
node -v
```
- 낮으면 Node.js 공식 안내(nodejs.org의 Linux 설치 방법, 예: nvm)로 LTS 버전을 설치한다.

**두 저장소 받기** — 🔧 작업 터미널 (한 줄씩):
```bash
cd ~/nvidia_dli
```
```bash
git clone -b 107.3 https://github.com/NVIDIA-Omniverse/kit-app-template.git
```
```bash
git clone -b 1.5.2 https://github.com/NVIDIA-Omniverse/web-viewer-sample.git
```
| 저장소 | 무엇 |
|---|---|
| `kit-app-template` | Kit 앱을 **만들고 빌드하고 실행하고 포장하는** 도구(`repo.sh`)와 템플릿 모음 |
| `web-viewer-sample` | 브라우저에서 스트림을 보여 주는 **예제 웹 페이지** (React) |
- **`-b 107.3`, `-b 1.5.2`는 왜?** `-b`는 받을 **브랜치(버전)**를 고정한다. 최신(`main`)은 내 Kit 버전과 **안 맞을 수 있다.** web-viewer-sample README: "Kit 107.3.1 이상은 1.5.2 브랜치 (`main`은 호환이 안 될 수 있음)". 두 저장소의 버전을 **짝 맞춰** 받는 것이 중요하다.

---

# Part 2. USD Viewer 앱 만들기 · 빌드 · 실행 (8-2)

> **왜 스트리밍 전에 데스크톱 실행부터?** 스트리밍이 안 될 때 "앱 문제인지, 스트리밍 문제인지" 나누려면, 먼저 **앱 자체가 내 PC 화면에서 잘 뜨는지** 확인해야 한다. (7일차에 ROS보다 ping을 먼저 한 것과 같은 생각)

## 6. 템플릿으로 앱 만들기
🔧 작업 터미널:
```bash
cd ~/nvidia_dli/kit-app-template
```
```bash
./repo.sh template new
```
- **`repo.sh`** = kit-app-template의 **도구 모음**. 템플릿·빌드·실행·포장을 모두 이것으로 한다. 처음 실행하면 필요한 도구를 받느라 조금 걸린다.
- `./`는 "**지금 폴더에 있는** 파일을 실행하라"는 뜻이다.
- **조작법**: 고르는 질문은 **화살표 ↑↓ → Enter**, 글자를 쓰는 질문은 **입력 → Enter**. 그만두려면 Ctrl+C.

질문과 답 (화면에 나오는 순서):
| # | 화면 질문 | 고르거나 입력할 것 | 뜻과 이유 |
|---|---|---|---|
| 1 | `Do you accept the governing terms?` | **Yes** | NVIDIA 소프트웨어 라이선스 동의. 처음 한 번만 |
| 2 | `Select what you want to create` | **Application** | 앱을 만든다 (Extension은 확장 하나만 만들 때) |
| 3 | `Select desired template` | **[omni_usd_viewer]: USD Viewer** | 아래 표 참고. 스트리밍용으로 가장 가벼움 |
| 4 | `Enter name of application .kit file` | `xyz.dt_viewer` | `.kit` 파일 이름. **소문자, 점으로 구분**(`회사.앱이름`). xyz = 가상의 회사, dt = digital twin |
| 5 | `Enter application_display_name` | `XYZ Digital Twin Viewer` | **창 제목**에 나오는 이름 (사람이 읽는 이름) |
| 6 | `Enter version` | `0.1.0` (Enter) | 앱 버전 |
| 7~9 | messaging 확장 이름·표시 이름·버전 | 모두 **Enter** (기본값) | `my_company.my_usd_viewer_messaging_extension` — 웹 ↔ 앱 **메시지** 처리 |
| 10~12 | setup 확장 이름·표시 이름·버전 | 모두 **Enter** (기본값) | `my_company.my_usd_viewer_setup_extension` — 시작 **설정·레이아웃** |
| 13 | `Do you want to add application layers?` | **Yes** | 레이어 = 원래 앱 위에 덧붙이는 설정 묶음 |
| 14 | `Browse layers` | **[X] Omniverse Kit App Streaming (Default)** 그대로 → Enter | 스페이스로 선택/해제. 기본으로 이미 체크되어 있다 |

템플릿 종류 (3번 질문):
| 템플릿 | 무엇 |
|---|---|
| Kit Base Editor | 최소한의 편집기 |
| USD Composer | 장면을 **만드는** 풀 기능 편집 앱 |
| USD Explorer | 큰 장면을 **둘러보고 검토**하는 앱 |
| **USD Viewer** | **뷰포트만** 있는 가장 가벼운 앱 — **스트리밍용** ✅ |
| Kit Service | 화면 없는 **서비스**(서버 프로그램)용 |

레이어 종류 (14번 질문):
| 레이어 | 언제 |
|---|---|
| **Omniverse Kit App Streaming (Default)** ✅ | 로컬·**직접 운영**하는 스트리밍 (오늘) |
| Omniverse Cloud Streaming / (Legacy) | NVIDIA 관리형 Omniverse Cloud용 |
| GDN Streaming | NVIDIA Graphics Delivery Network용 |

- **왜 USD Viewer는 확장 2개를 꼭 같이 만드나?** USD Viewer는 "**웹이 시키는 대로 하는**" 앱이다. 혼자서는 할 줄 아는 게 거의 없다. 웹과 대화할 **messaging**, 화면 배치를 정할 **setup**이 있어야 제 역할을 한다.

### 만들어진 것
🔧 작업 터미널 — 확인:
```bash
ls source/apps source/extensions
```
```
source/
├── apps/
│   ├── xyz.dt_viewer.kit              ← 앱 본체 (데스크톱용)
│   └── xyz.dt_viewer_streaming.kit    ← 본체 + omni.kit.livestream.webrtc (스트리밍용)
└── extensions/
    ├── my_company.my_usd_viewer_messaging_extension   ← 웹 메시지 처리 (8-4에서 고침)
    └── my_company.my_usd_viewer_setup_extension       ← 시작 설정·레이아웃
```
- `.kit` 파일 **두 개**가 생긴 것이 핵심이다. 데스크톱으로 볼 때는 본체를, 브라우저로 볼 때는 `_streaming`을 띄운다.

## 7. 빌드
🔧 작업 터미널:
```bash
time ./repo.sh build
```
- **빌드(build)란?** 내가 만든 앱 설명서(`.kit`)와 확장들을 바탕으로, **실제로 실행할 수 있는 형태**를 만드는 것.
  - 필요한 **Kit SDK**와 **확장들을 내려받고**(강사 PC: 287개 파일)
  - 실행 폴더 `_build/linux-x86_64/release/`를 만들고
  - 앱마다 **실행 스크립트** `xyz.dt_viewer.kit.sh`를 만든다
- **`time`은 왜?** 명령 앞에 붙이면 끝난 뒤 **걸린 시간**을 알려 준다 (`real 3m30s`). 기록용.
- 강사 PC: 처음 **3분 31초** (`BUILD (RELEASE) SUCCEEDED`). 다음부터는 받을 게 없어 **몇 초** (8-4에서 다시 빌드할 때 3초).
- 받은 파일은 `~/.cache/packman`에 캐시로 남는다 → 디스크를 쓰는 이유.
- `release`는 "실제 쓰는 용도로 최적화한 빌드"라는 뜻이다 (반대말 `debug` = 문제 찾기용).

## 8. 데스크톱으로 실행
🖥️ 터미널 1 (한 줄 명령):
```bash
./repo.sh launch -- --/app/auto_load_usd='${omni.usd_viewer.samples}/samples_data/stage01.usd'
```
- 어떤 앱을 띄울지 묻는다 → **`xyz.dt_viewer.kit`** (데스크톱용) 선택

명령을 조각내서 보면:
| 조각 | 뜻 |
|---|---|
| `./repo.sh launch` | 빌드한 앱을 실행 |
| `--` | "여기부터는 repo.sh가 아니라 **Kit 앱에 그대로 넘기는** 옵션" |
| `--/app/auto_load_usd=...` | Kit 설정 `/app/auto_load_usd`를 바꾼다 = **시작하면서 열 USD 파일** |
| `${omni.usd_viewer.samples}` | Kit이 바꿔 주는 **토큰**: `omni.usd_viewer.samples` 확장이 설치된 폴더 경로 |
| `/samples_data/stage01.usd` | 템플릿에 들어 있는 **샘플 장면** (상자·공·원뿔) |
| `'...'` 작은따옴표 | 터미널(bash)이 `${...}`를 **자기 변수로 착각해 지워 버리지 않게** 감싼다. 그래야 글자 그대로 Kit에 전달된다 |

- 결과: 흰 상자(Cube), 공(Sphere), 원뿔(Cone)이 있는 장면이 보인다.
- **그냥 `./repo.sh launch`로 띄우면 빈 화면**인데, 이게 **정상**이다. USD Viewer는 원래 **웹 클라이언트가 "이 파일 열어"라고 보내 주기를 기다리는** 앱이기 때문이다. 그래서 데스크톱으로 볼 때는 열 파일을 직접 알려 준다.

> ⏳ **첫 실행은 오래 걸린다**
> - 강사 PC: 창이 뜨기까지 **약 7분** (`app ready` 449초). README 기준 5~8분.
> - **왜?** 처음에는 RTX **셰이더**(GPU가 빛·재질을 그리는 작은 프로그램)를 **내 GPU에 맞게 컴파일**하기 때문이다. 결과는 캐시에 저장된다.
> - 같은 앱을 다시 띄우면 **10초 안팎**. 스트리밍 앱(`_streaming.kit`)도 처음 한 번은 124초 걸렸다.
> - 멈춘 것 같아도 기다린다. 터미널에 로그가 계속 나오면 일하는 중이다.

**끝내기**: 창을 닫거나, 터미널 1에서 **Ctrl+C**

## 9. 8-2 정리
```
./repo.sh template new  →  ./repo.sh build  →  ./repo.sh launch
   (앱 설계도 만들기)        (실행할 수 있게 조립)     (실행)
```
- 이 세 명령이 kit-app-template의 **기본 흐름**이다.
- 스트리밍은 **같은 앱에 `_streaming.kit`를 하나 더 둔 것뿐**이다.

---

# Part 3. 웹 브라우저로 스트리밍 (8-3)

## 10. 전체 그림 — 터미널 두 개 + 브라우저
```
 🖥️ 터미널 1: Kit 스트리밍 앱 (창 없음)        🌐 터미널 2: 웹 페이지 서버 (Vite)          브라우저
   xyz.dt_viewer_streaming.kit                   npm run dev                                 http://localhost:5173
   WebRTC 신호 서버 :49100  ◀──────────── 브라우저가 web-viewer-sample 페이지를 받아서 ──────── 실행 ──┘
            ▲                                                                                   │
            └──────────────────── 영상·입력·메시지 (WebRTC) ─────────────────────────────────────┘
```
- 터미널 2의 웹 서버는 **웹 페이지 파일만** 브라우저에 준다.
- 그 페이지가 브라우저 안에서 실행되면서 **Kit 앱(49100 포트)에 직접 연결**한다.

## 11. 🖥️ 터미널 1 — 스트리밍 앱을 창 없이
```bash
cd ~/nvidia_dli/kit-app-template
```
```bash
./repo.sh launch -- --no-window
```
- 목록에서 **`xyz.dt_viewer_streaming.kit`**를 고른다 (8-2의 데스크톱 실행은 `xyz.dt_viewer.kit`였다).
- **`--no-window`**: 데스크톱 창 없이 **GPU에서만 렌더링**한다.
  - **왜?** 창이 있으면 창과 스트리밍 클라이언트가 **같은 화면을 두고 충돌**할 수 있다 (README 경고).
  - 서버에는 원래 모니터가 없으므로 실제 운영 방식과도 같다 (7일차 "headless"와 같은 생각).
- 터미널에 **`app ready`**가 나오면 준비 끝 (강사 PC 처음 124초).
- 이때 **WebRTC 신호 서버**가 **TCP 49100 포트**에서 손님(브라우저)을 기다린다.

정말 기다리고 있는지 확인 — 🔧 작업 터미널 (새로 열기):
```bash
ss -ltnp | grep 49100
```
| 조각 | 뜻 |
|---|---|
| `ss` | 네트워크 연결 상태를 보는 명령 (socket statistics) |
| `-l` | **LISTEN**(손님을 기다리는) 중인 것만 |
| `-t` | TCP만 |
| `-n` | 이름 대신 **숫자**로 (포트 번호 그대로) |
| `-p` | 어떤 **프로그램**이 열었는지 |
| `\| grep 49100` | 그중 49100이 들어간 줄만 |
- 기대 출력: `kit` 프로세스가 `0.0.0.0:49100`에서 **LISTEN**
- `0.0.0.0` = "이 PC의 **모든** 네트워크 주소에서 받겠다" → 같은 네트워크의 다른 PC도 접속할 수 있다.
- 아무것도 안 나오면 아직 `app ready` 전이거나, `_streaming.kit`가 아닌 앱을 고른 것이다.

## 12. 🌐 터미널 2 — 웹 클라이언트
```bash
cd ~/nvidia_dli/web-viewer-sample
```
```bash
npm install
```
```bash
npm run dev
```
| 명령 | 하는 일 | 왜 |
|---|---|---|
| `npm install` | `package.json`에 적힌 **필요한 부품(라이브러리)**을 받아 `node_modules/` 폴더에 넣는다. 예: React, NVIDIA의 `omniverse-webrtc-streaming-library` | **처음 한 번만.** 파이썬의 `pip install`과 같은 역할 |
| `npm run dev` | **Vite 개발 서버**를 켠다 → `http://localhost:5173/` | 웹 페이지를 브라우저에 주는 작은 서버. 강사 PC 107 ms에 준비. **이 터미널은 켜 둔다** |

**어디에 연결할지는 `stream.config.json`이 정한다** (web-viewer-sample 폴더 안):
```json
{
    "source": "local",
    "local": {
        "server": "127.0.0.1",
        "signalingPort": 49100,
        "mediaPort": null
    }
}
```
| 값 | 뜻 |
|---|---|
| `"source": "local"` | 로컬 Kit 앱에 바로 붙는다 (8-5의 OKAS는 `"stream"`) |
| `"server": "127.0.0.1"` | **이 PC 자신**(localhost)의 주소 |
| `"signalingPort": 49100` | 터미널 1의 신호 서버 포트 |
- **다른 PC의 Kit 앱을 보려면**: `server`를 그 PC의 IP로 바꾼다 (예: 7일차처럼 `192.168.50.11`). 영상이 네트워크를 건너므로 유선 연결이 좋다.

## 13. 브라우저에서 연결
1. Chrome에서 **`http://localhost:5173`** 을 연다.
2. **UI Option** 화면에서 **"UI for default streaming USD Viewer app"** 선택 → Next
   - 파일 고르기, 장면 목록 같은 **메시지 UI가 포함**된 화면이다.
   - (두 번째 옵션 "any streaming app"은 다른 Kit 앱의 **영상만** 볼 때)
3. 스트리밍 화면이 나온다.

**연결되는 순간 무슨 일이 일어나나 (메시지 흐름)**
```
 브라우저 (web-viewer-sample)                         Kit 앱 (messaging 확장)
   │ ── openStageRequest {url: ".../stage01.usd"} ──▶ │  "Sample 1을 열어"
   │                                                  │   (장면 여는 중... 진행률 메시지)
   │ ◀── openedStageResult {result: "success"} ────── │  "다 열었어"
   │ ── getChildrenRequest ─────────────────────────▶ │  "장면 안에 뭐가 있어?"
   │ ◀── getChildrenResponse [Cone, Cube, Sphere] ─── │  → 오른쪽 USD Stage 목록에 표시
   │ ── selectPrimsRequest ["/World/Cube"] ─────────▶ │  (목록에서 이름 클릭 → 뷰포트에서 선택)
   │ ◀── stageSelectionChanged ["/World/Sphere"] ──── │  (뷰포트에서 클릭 → 목록이 따라 바뀜)
```
- 8-2에서 "USD Viewer는 웹이 '열어'라고 보내 주기를 기다린다"고 한 것이 바로 첫 메시지 `openStageRequest`다.
- 화면 왼쪽 아래의 색 패널은 8-4에서 추가하는 것이다 (자료 그림은 8-4를 마친 뒤 찍었다).

**뷰포트 조작**
| 동작 | 결과 |
|---|---|
| 클릭 | 뷰포트에 포커스 · 물체 선택 (오른쪽 목록도 같이 선택됨) |
| Alt + 왼쪽 버튼 끌기 | 카메라 돌기 |
| Alt + 오른쪽 버튼 끌기 | 확대·축소 |
| 가운데 버튼 끌기 | 이동 |
| 오른쪽 버튼 누른 채 W A S D Q E | 날아다니기 (앞·왼쪽·뒤·오른쪽·아래·위) |
- 이 마우스 움직임이 **서버로 가서** 서버의 카메라를 돌리고, 바뀐 화면이 **영상으로** 다시 온다. 내 브라우저는 3D 계산을 하나도 하지 않는다.

## 14. 끝내기 · 연결이 안 될 때
**끝내기 순서**: 브라우저 탭 닫기 → 🌐 터미널 2 **Ctrl+C** → 🖥️ 터미널 1 **Ctrl+C**

| 증상 | 원인 → 해결 |
|---|---|
| "Waiting for stream to begin"만 보임 | Kit 쪽 `app ready` 전. 처음엔 셰이더 컴파일로 **2분 가까이** 걸릴 수 있다 → 기다린다 |
| Kit 앱을 껐다 켰더니 안 나옴 | 브라우저 **새로고침** 후 Next를 다시 누른다 (연결은 한 번 끊기면 새로 맺어야 함) |
| `ss`에 49100이 안 보임 | `_streaming.kit`가 아닌 앱을 띄움 / 아직 준비 전 |
| `npm: command not found` | Node.js 미설치 (5절) |
| 다른 PC에서 접속이 안 됨 | `stream.config.json`의 `server` IP, 방화벽(`sudo ufw status`), 같은 네트워크인지 (7일차 3절과 같음) |
| 화면이 이상하거나 연결이 끊김 | Firefox 등이 아닌 **Chrome·Edge**로 |

---

# Part 4. 웹 ↔ Kit 커스텀 메시지 — 색 바꾸기 · 센서 시뮬레이터 (8-4)

## 15. 목표 — 왜 메시지를 직접 만드나
1. **웹 버튼으로 3D 물체 색 바꾸기** = 웹 → Kit 메시지 **하나를 새로 만들기**
   - 템플릿에는 "열기", "선택" 같은 기본 메시지만 있다. 내 서비스에 필요한 기능(색 바꾸기, 경고 표시, 기계 상태 보이기)은 **직접 만들어야** 한다.
2. **브라우저 안의 "온도 센서 시뮬레이터"**가 1초마다 값을 만들어 **공의 색**으로 보여 준다.
   - 공식 과정의 **Power BI·Azure IoT 데이터 연결**을 대신하는 연습이다.
   - 핵심 개념: **외부 데이터 → 디지털 트윈** (현실의 센서 값이 3D 장면에 실시간으로 나타난다)
   - 예: 실제 공장이라면 "모터 온도가 높으면 3D 모터가 빨갛게" 보이는 대시보드

## 16. 메시지 형식
```json
{"event_type": "setPrimColor", "payload": {"prim_path": "/World/Sphere", "color": [0.9, 0.1, 0.1]}}
```
| 부분 | 뜻 |
|---|---|
| `event_type` | 메시지 **이름**. 받는 쪽이 이 이름을 보고 누가 처리할지 정한다 |
| `payload` | 메시지 **내용물** (택배 상자 속 물건) |
| `prim_path` | 바꿀 물체의 **USD 경로** (`/World/Sphere` = World 아래의 Sphere) |
| `color` | 색 **[빨강, 초록, 파랑]**, 각각 0~1. `[0.9, 0.1, 0.1]` = 진한 빨강 |

| 방향 | event_type | 처리하는 곳 |
|---|---|---|
| 웹 → Kit | `setPrimColor` | Kit의 messaging 확장 (`color_control.py`, **새로 만듦**) |
| Kit → 웹 | `setPrimColorResult` | 웹의 `Window.tsx` → `_handleCustomEvent` |
- 모든 메시지는 **`event_type` + `payload`**를 가진 JSON 문자열이다 (web-viewer-sample README 규칙).
- **Kit 안에서는** 이 메시지가 **메시지 버스 이벤트**로 바뀌어, **같은 이름을 구독한 확장**이 받는다.

**메시지가 지나가는 길**
```
 [웹] 버튼 클릭
   → AppStream.sendMessage('{"event_type":"setPrimColor",...}')
   → (WebRTC로 서버에 도착)
   → [Kit] livestream 확장이 받아서 메시지 버스에 "setPrimColor" 이벤트로 올림
   → "setPrimColor"를 구독한 ColorManager._on_set_color() 실행 → 물체 색 변경
   → "setPrimColorResult" 이벤트를 버스에 dispatch
   → (WebRTC로 브라우저에 도착)
   → [웹] _handleCustomEvent()가 받아 상태 글에 표시
```
> 💡 **메시지 버스**(message bus)란? Kit 안의 **사내 방송 시스템**. 누군가 "setPrimColor!"라고 방송(dispatch)하면, 그 이름을 **구독(subscribe)**해 둔 확장만 듣고 반응한다. 보내는 쪽은 누가 받는지 몰라도 된다.

## 17. Kit 쪽 — messaging 확장에 색 바꾸기 기능 넣기

### 17-1. `color_control.py`를 확장 폴더에 복사
🔧 작업 터미널 — 긴 폴더 경로를 `E`라는 이름에 담아 두기:
```bash
E=~/nvidia_dli/kit-app-template/source/extensions/my_company.my_usd_viewer_messaging_extension/my_company/my_usd_viewer_messaging_extension
```
🔧 같은 터미널 — 복사:
```bash
cp ~/nvidia_dli/day08/labs/color_control.py $E/
```
- **`E=...`는 왜?** 경로가 너무 길어서 **변수**에 담아 두고 `$E`로 꺼내 쓴다. ⚠️ 이 변수는 **그 터미널에서만** 살아 있다 (새 터미널이면 다시 `E=...`).
- `~/nvidia_dli/day08/labs/` = 수업 실습 zip을 푼 폴더 (`color_control.py`, `extension.py`, `test_color.py`, `Window_color_panel.diff`)
- 확장 폴더 안에 **같은 이름이 두 번**(`my_company/my_usd_viewer_messaging_extension`) 나오는 것은 파이썬 모듈 경로 규칙 때문이다. 실제 파이썬 코드는 가장 안쪽 폴더에 있다.

### 17-2. `color_control.py`가 하는 일 (핵심 부분)
```python
class ColorManager:
    def __init__(self):
        messaging.register_event_type_to_send("setPrimColorResult")
        bus = omni.kit.app.get_app().get_message_bus_event_stream()
        self._subscriptions.append(
            bus.create_subscription_to_pop_by_type(
                carb.events.type_from_string("setPrimColor"),
                self._on_set_color
            )
        )
```
| 줄 | 뜻 | 왜 |
|---|---|---|
| `register_event_type_to_send("setPrimColorResult")` | "이 이름의 이벤트는 **웹으로도 보내라**"고 등록 | 등록하지 않은 이벤트는 Kit 안에서만 돌고 **웹까지 안 간다** |
| `get_message_bus_event_stream()` | Kit의 **메시지 버스**를 가져온다 | 방송을 듣고 보낼 통로 |
| `type_from_string("setPrimColor")` | 글자 이름을 Kit 내부용 **숫자 ID**로 바꾼다 | 버스는 숫자로 이벤트를 구분한다 |
| `create_subscription_to_pop_by_type(..., self._on_set_color)` | "setPrimColor가 오면 `_on_set_color`를 실행해라"고 **구독** | 웹 메시지를 받을 귀를 단다 |
| `self._subscriptions.append(...)` | 구독을 목록에 보관 | 보관하지 않으면 구독이 **곧바로 사라진다**. 끌 때 정리하기 위해서도 필요 |
- 템플릿의 `stage_loading.py`가 `openStageRequest`를 받는 방식과 **똑같다**: 받을 이름은 버스에서 **구독**, 보낼 이름은 **등록 후 dispatch**. → 새 메시지를 만들 때마다 이 틀을 따라 하면 된다.

### 17-3. 색을 실제로 어디에 쓰나 — 재질(material)
```python
mat, _ = UsdShade.MaterialBindingAPI(p).ComputeBoundMaterial()      # 이 물체에 묶인 재질 찾기
inp = sh.GetInput("diffuse_color_constant") or sh.GetInput("diffuseColor")   # 단색 재질의 기본 색 입력 찾기 → Set
sh.CreateInput("diffuse_tint", Sdf.ValueTypeNames.Color3f).Set(c)  # 텍스처 재질이면 텍스처에 곱해지는 색
```
- 3D 물체의 색은 물체 자체가 아니라 **물체에 입힌 재질**(OmniPBR 같은 **MDL 셰이더**)이 정한다. 그래서 재질을 찾아 **기본 색(diffuse)**을 바꾼다.
- 재질이 없으면 메시의 **`displayColor`**(USD 기본 표시 색)를 바꾼다.

> ⚠️ **강사 PC에서 겪은 일 — "success ≠ 눈에 보이는 결과"**
> - 처음에는 `diffuse_color_constant`만 바꿨다. 응답은 세 물체 **모두 success**였는데, 실제로는 **공만** 빨개졌다.
>   - **상자**: 콘크리트 **텍스처**(`Concrete_Rough.mdl`의 `diffuse_texture`)가 기본 색을 **덮었다** (그림이 색 위에 깔림)
>   - **원뿔**: **스테인리스**(`Steel_Stainless.mdl`) 금속 재질이라 그 입력이 **아예 없었다**
> - 텍스처에 **곱해지는** `diffuse_tint`까지 바꾸자 셋 다 바뀌었다.
> - **교훈**: 코드가 "성공"이라고 답해도 **눈에 보이는 결과는 보장하지 않는다.** 물체의 **재질 종류**를 확인해야 한다. (7일차 "상자를 많이 찾았다 ≠ 좋다"와 같은 교훈 — 숫자/응답만 믿지 말고 결과를 본다)

### 17-4. `extension.py`를 바꿔 ColorManager를 켜기
🔧 작업 터미널 — 수업 zip의 수정된 `extension.py`로 덮어쓰기 (`E`가 이미 정해진 터미널에서):
```bash
cp ~/nvidia_dli/day08/labs/extension.py $E/
```
🔧 같은 터미널 — 잘 들어갔는지 확인:
```bash
grep -rn "ColorManager" $E/extension.py
```
- `from .color_control import ColorManager`와 `self._color_manager ... = ColorManager()` 줄이 보이면 된다.

수정된 `extension.py`의 핵심:
```python
from .color_control import ColorManager   # 8-4: setPrimColor 메시지
...
        self._color_manager: ColorManager = ColorManager()
```
- **왜 extension.py를 고치나?** 확장이 켜질 때(`on_startup`) Kit이 부르는 곳이 `extension.py`다. 원래는 `LoadingManager`(열기)와 `StageManager`(선택)만 만든다. 여기에 **ColorManager도 만들어야** 구독이 시작된다.
- 끌 때(`on_shutdown`)도 ColorManager를 **정리**한다 (구독 해제). 정리하지 않으면 다시 켤 때 같은 메시지를 두 번 받는 등 문제가 생긴다.

### 17-5. 다시 빌드
🔧 작업 터미널:
```bash
cd ~/nvidia_dli/kit-app-template
```
```bash
./repo.sh build
```
- 바뀐 파이썬 코드를 **빌드 폴더에 반영**한다 (강사 PC 3초).

### 17-6. 웹 없이 먼저 시험 — Kit 안에서 같은 메시지 보내 보기
🖥️ 터미널 1 (한 줄 명령):
```bash
_build/linux-x86_64/release/xyz.dt_viewer.kit.sh --/app/auto_load_usd='${omni.usd_viewer.samples}/samples_data/stage01.usd' --exec ~/nvidia_dli/day08/labs/test_color.py
```
| 조각 | 뜻 |
|---|---|
| `_build/.../xyz.dt_viewer.kit.sh` | 빌드가 만든 **데스크톱 앱 실행 스크립트**를 직접 실행 (`repo.sh launch`의 목록 고르기 없이) |
| `--/app/auto_load_usd=...` | 8-2와 같이 샘플 장면 열기 |
| `--exec 파일.py` | 앱이 뜬 뒤 이 **파이썬 스크립트를 실행**하라 |
- `test_color.py`는 장면이 열리면 메시지 버스에 **`setPrimColor`를 세 번 dispatch**하고, 돌아온 **`setPrimColorResult`를 출력**한다. 웹 클라이언트가 보내는 것과 **같은 이벤트**다.
- 결과: 데스크톱 창에서 물체 색이 바뀌고, 터미널에 결과가 찍힌다.
- **왜 웹 없이 먼저?** 웹까지 엮은 뒤에 안 되면 원인이 **세 곳**(웹 코드, WebRTC 연결, Kit 코드) 중 어디인지 모른다. **Kit 쪽만 따로** 확인하면 문제를 반으로 줄인다. (나눠서 시험하기 = 7일차 ping → ROS 순서와 같은 원칙)

### 17-7. 스트리밍 앱으로 다시 띄우기
🖥️ 터미널 1 (위 앱을 Ctrl+C로 끈 뒤):
```bash
./repo.sh launch -- --no-window
```
- 목록에서 **`xyz.dt_viewer_streaming.kit`** 선택 → `app ready` 기다리기

## 18. 웹 쪽 — `Window.tsx`에 색 패널 추가

### 18-1. 패치(patch)로 한 번에 고치기
🌐 터미널 2 (이미 `npm run dev`가 켜져 있으면 🔧 작업 터미널에서):
```bash
cd ~/nvidia_dli/web-viewer-sample
```
```bash
patch -p0 src/Window.tsx < ~/nvidia_dli/day08/labs/Window_color_panel.diff
```
- **`.diff` 파일**: "원본에서 **어느 줄을 빼고 어느 줄을 넣는지**"만 적은 **변경 내역서**
- **`patch`**: 그 내역서대로 파일을 **자동으로 고치는** 명령. `<`는 "이 파일 내용을 입력으로 넣어라"
- `-p0`: diff 안의 파일 경로를 그대로 쓴다는 옵션
- **왜 손으로 안 고치고 patch?** 고칠 곳이 여러 군데라 손으로 하면 빠뜨리기 쉽다. 같은 수정을 **정확히** 적용한다.
- `npm run dev`가 이미 켜져 있으면 **저장만 해도 브라우저가 바로 바뀐다** (Vite의 자동 새로고침, HMR). 꺼져 있으면:
```bash
npm run dev
```

### 18-2. 무엇이 바뀌었나 — 색 보내기 함수
```tsx
private _sendColor (paths: string[], hex: string): void {
    const rgb = [1, 3, 5].map(i => parseInt(hex.substring(i, i + 2), 16) / 255);
    paths.forEach(path => {
        const message = { event_type: "setPrimColor", payload: { prim_path: path, color: rgb } };
        AppStream.sendMessage(JSON.stringify(message));
    });
}
```
| 줄 | 뜻 |
|---|---|
| `hex` | 색 고르기 칸이 주는 색 글자, 예: `"#e61a1a"` |
| `[1, 3, 5].map(i => hex.substring(i, i + 2))` | 1·3·5번째 글자부터 두 글자씩 → `"e6"`, `"1a"`, `"1a"` (빨·초·파) |
| `parseInt(..., 16)` | **16진수** 글자를 숫자로: `e6` → 230, `1a` → 26 |
| `/ 255` | 0~255를 Kit이 쓰는 **0~1**로: 230/255 = 0.90, 26/255 = 0.10 |
| `paths.forEach(...)` | 고른 물체마다 메시지 하나씩 |
| `JSON.stringify(message)` | 자바스크립트 객체를 **JSON 글자**로 바꾼다 (메시지는 글자로 보내야 하니까) |
| `AppStream.sendMessage(...)` | WebRTC로 Kit에 **보내기** |

**손으로 계산해 보기**: `#e61a1a` → [230, 26, 26] / 255 → **[0.90, 0.10, 0.10]** = 16절 예시의 진한 빨강

### 18-3. 랜덤 온도 생성 (센서 시뮬레이터)
```tsx
// 센서 시뮬레이터: 1초마다 20~40 °C → 파랑(낮음) ~ 빨강(높음)
const temp = 30 + 10 * Math.sin(t / 3) + (Math.random() - 0.5) * 2;
const k = Math.min(1, Math.max(0, (temp - 20) / 20));
const hex = "#" + [k, 0.2, 1 - k].map(v => Math.round(v * 255).toString(16).padStart(2, "0")).join("");
this._sendColor(["/World/Sphere"], hex);
```
| 줄 | 뜻 |
|---|---|
| `30 + 10 * Math.sin(t / 3)` | 30 °C를 가운데로 **20~40 °C 사이를 천천히 오르내리는** 값 (사인 곡선 = 하루 기온처럼 부드럽게 변함) |
| `+ (Math.random() - 0.5) * 2` | ±1 °C의 **잡음** (진짜 센서처럼 조금씩 흔들림) |
| `k = (temp - 20) / 20` | 20 °C → 0, 40 °C → 1로 **0~1 비율**로 바꿈 |
| `Math.min(1, Math.max(0, ...))` | 0보다 작거나 1보다 크면 **잘라서** 0~1 안에 둔다 (잡음 때문에 넘칠 수 있음) |
| `[k, 0.2, 1 - k]` | 빨강 = k, 초록 = 0.2, 파랑 = 1−k → **차가우면 파랑, 뜨거우면 빨강** |
| `.toString(16).padStart(2, "0")` | 다시 **16진수 두 글자**로 (예: 5 → `"05"`) |
| `_sendColor(["/World/Sphere"], hex)` | 공(Sphere)의 색으로 보낸다 |

**손으로 계산해 보기**
| 온도 | k | 색 [R, G, B] | 보이는 색 |
|---|---|---|---|
| 20 °C | 0.0 | [0.0, 0.2, 1.0] | 파랑 |
| 30 °C | 0.5 | [0.5, 0.2, 0.5] | 보라 |
| 40 °C | 1.0 | [1.0, 0.2, 0.0] | 빨강 |

### 18-4. 수정 요약 (`Window.tsx`)
| 고친 곳 | 내용 |
|---|---|
| `state` | `color`(고른 색), `colorStatus`(결과 글), `simulating`(시뮬레이터 켜짐 여부) — 화면에 보일 **상태 값** |
| `_sendColor` · `_selectedPaths` | 선택한 prim들에 메시지. 선택이 없으면 `/World/Sphere` |
| `_toggleSimulator` | **`setInterval`**로 1초마다 온도를 만들어 보냄 (한 번 더 누르면 멈춤) |
| `_handleCustomEvent` | Kit이 보낸 `setPrimColorResult`를 받아 **상태 글에 표시** |
| `render` | 왼쪽 아래 패널: 색 고르기 칸, 버튼 두 개, 상태 글 |
- `state`, `render`는 **React**의 기본 개념이다: `state`(상태 값)가 바뀌면 `render`가 다시 불려 **화면이 자동으로 갱신**된다.

## 19. 브라우저에서 해 보기
1. 브라우저를 새로고침 → Next → 장면이 열린다.
2. **상자(Cube)를 고르고** → 색을 고른 뒤 **"선택한 prim 색 바꾸기"** → 상자 색이 바뀌고, 상태 글에 결과(`setPrimColorResult`)가 뜬다.
3. **"센서 시뮬레이터 켜기"** → 1초마다 값이 바뀌며 **공 색이 파랑 ↔ 보라 ↔ 빨강**으로 따라 바뀐다.
- **실제 서비스라면**: `setInterval`로 만든 가짜 값 자리에 **MQTT · REST · WebSocket**으로 받은 **진짜 센서 값**이 들어간다 (공식 과정은 Azure IoT · Power BI).

## 20. 해 볼 것
| 과제 | 힌트 |
|---|---|
| **Kit → 웹 방향**: 물체를 고르면 그 물체의 **현재 색**을 웹으로 보내 색 고르기 칸에 맞추기 | `stageSelectionChanged`가 어떻게 웹으로 가는지 참고. 새 이벤트 이름을 `register_event_type_to_send`로 등록하고 dispatch |
| **파이썬이 만든 센서 값 쓰기**: 시뮬레이터 대신 파이썬 스크립트가 값을 **JSON 파일**로 쓰고, 웹이 1초마다 읽기 | `fetch('/sensor.json')`, Vite의 `public/` 폴더에 파일을 두면 그 주소로 읽힌다 |
| (응용) 7일차와 연결: 팔레트잭 탐지 개수나 6일차 사람 비율(SLOW/GO)을 공 색으로 | ROS 2 토픽 → 작은 파이썬 노드가 JSON으로 저장 → 웹이 읽어 색으로 |

---

# Part 5. 컨테이너로 포장 · Kubernetes 배포 구조 (8-5)

## 21. 왜 컨테이너인가
- 스트리밍 서버에 앱을 올릴 때마다 "이 PC에 Kit SDK와 확장을 다 깔고, 빌드하고…"를 **반복하지 않으려고**.
- **앱 + 필요한 모든 것**(Kit SDK, 확장, 설정)을 **이미지 하나로 묶는다.** 어느 GPU 서버에서든 같은 이미지를 실행하면 똑같이 돈다.
- **OKAS · Omniverse Cloud는 Linux 컨테이너 이미지를 받아 실행**한다 (kit-app-template 문서: 스트리밍 배포는 **반드시 Linux에서 컨테이너화**).
- Docker의 기본 개념(이미지, 컨테이너, `--gpus`, `--network host`)은 → [Docker 노트](../05_Tools-and-Platforms/Docker/README.md)

## 22. 패키징 — 이미지 만들기
🔧 작업 터미널:
```bash
cd ~/nvidia_dli/kit-app-template
```
```bash
time ./repo.sh package --container --name xyz-dt-viewer
```
| 조각 | 뜻 |
|---|---|
| `package` | 빌드한 앱을 **배포용 묶음**으로 만든다 |
| `--container` | 묶음을 **Docker 이미지**로 만든다 |
| `--name xyz-dt-viewer` | 이미지 이름 (Docker 이미지 이름은 소문자·하이픈을 쓴다) |
- **어떤 앱을 넣을지 물으면 → `xyz.dt_viewer_streaming.kit`**
  - 컨테이너의 **시작 스크립트(entrypoint)**가 실행할 `.kit`이다.
  - 스트리밍용이므로 **반드시 `_streaming.kit`** (README 경고). 본체를 고르면 방송 확장이 없어 브라우저로 볼 수 없다.

**결과 (강사 PC)**
| 항목 | 값 |
|---|---|
| 걸린 시간 | 1분 45초 (빌드 후, 바탕 이미지를 받아 둔 상태) |
| 바탕 이미지 | `nvcr.io/nvidia/omniverse/ov-base-ubuntu-22:2025.2.0` (NVIDIA가 준비한 Omniverse용 Ubuntu 22.04 이미지) |
| 결과 이미지 | `xyz-dt-viewer:latest` — **5.67 GB** (압축하면 1.86 GB) |

이미지 안에서 하는 일 (`tools/containers/Dockerfile.j2`):
- 앱 패키지를 `/app`에 복사한다.
- 관리자(root)가 아닌 `ubuntu` 사용자로 실행한다 (보안).
- entrypoint = `/app/kit/kit /app/apps/xyz.dt_viewer_streaming.kit --no-window ...`

**왜 이렇게 되어 있나?**
- 컨테이너가 켜지면 **자동으로** 스트리밍 앱이 **창 없이** 뜬다.
- 사람이 들어가서 명령을 칠 필요가 없다. 서버에서는 이렇게 **알아서 시작**해야 한다.

만든 이미지 확인 — 🔧 작업 터미널:
```bash
docker images | grep xyz-dt-viewer
```

## 23. 컨테이너로 실행
🖥️ 터미널 1:
```bash
./repo.sh launch --container
```
- 이미지가 하나면 바로 실행된다.
- 내부적으로 실행되는 명령: `docker run --gpus all --network=host ...`
  - `--gpus all`: 컨테이너가 **GPU를 쓰게** 한다 (렌더링 + 영상 압축)
  - `--network=host`: 컨테이너가 **호스트 네트워크를 그대로** 쓴다 → 49100 포트가 호스트에 바로 열린다 (6~7일차 Isaac ROS 컨테이너와 같은 방식)
  - **셰이더 캐시를 docker 볼륨에** 둔다 → 컨테이너를 지웠다 켜도 셰이더를 다시 컴파일하지 않게 (컴파일에 몇 분 걸리니까)

확인 — 🔧 작업 터미널:
```bash
docker ps
```
```bash
ss -ltnp | grep 49100
```
- 강사 PC: 컨테이너 안 Kit이 **`app ready` (42초)**, 호스트의 **49100 포트가 열림** — 여기까지 확인했다.
- 끝내기: 터미널 1에서 Ctrl+C (또는 `docker ps`에서 이름 확인 후 `docker stop <이름>`)

> ⚠️ **강사 PC에서 컨테이너 스트리밍 화면은 아직 안 나옴 (미해결)** — 자료에 그대로 적힌 내용
> - 같은 PC에서 8-3의 일반 실행은 브라우저에 잘 나왔다.
> - 컨테이너로 띄운 앱은 브라우저가 연결된 지 **16초 만에 끊겼다**: `Stream server: connected stream → stopped → NVST_CCE_DISCONNECTED`
> - 컨테이너를 새로 띄우고 브라우저 프로필을 새로 열어도 **세 번 모두** 같았다.
> - 실행 명령, 앱 파일, 포트, GPU 인코더(`libnvidia-encode`)는 같다.
> - **영상(미디어) 연결 단계**에서 막히는 것으로 보이며 원인은 아직 못 찾았다.
> - 그래서 컨테이너는 **"이미지 만들기 · 실행 · 포트 확인"까지만** 실습한다. 강의 전 사전 점검 항목이다.
>
> 이해를 돕는 해설: WebRTC는 **신호**(49100, 처음 악수) 연결과 **미디어**(실제 영상, 보통 UDP) 연결이 따로다. "connected → 16초 뒤 끊김"은 **악수는 됐지만 영상 길이 안 뚫린** 모습과 맞아떨어진다. 다만 이 수업에서 원인이 확인된 것은 아니다.

## 24. 읽기 — OKAS(Kubernetes)에서는 어떻게 도나
### 24-1. Kubernetes를 아주 쉽게
- **Kubernetes(K8s)** = 컨테이너를 **여러 서버(노드)에 자동으로 배치·실행·정리**하는 관리 시스템. **컨테이너들의 지휘자**.
- 왜 필요한가? 사용자가 100명이면 컨테이너 100개를 GPU 서버 여러 대에 나눠 띄우고, 다 쓴 것은 치워야 한다. 사람이 손으로 할 수 없다.
- 용어 몇 개 (자세히는 용어 사전):
  - **클러스터**: Kubernetes가 관리하는 서버 묶음
  - **노드**: 그 안의 서버 한 대 (GPU 노드 = GPU가 달린 서버)
  - **Helm 차트**: Kubernetes에 프로그램을 설치하는 **설치 꾸러미**
  - **GPU Operator**: Kubernetes가 GPU를 쓸 수 있게 해 주는 NVIDIA 구성 요소

### 24-2. OKAS가 하는 일
**OKAS**(Omniverse Kit App Streaming)는 Kubernetes 클러스터에 설치되는 서비스다.
1. 브라우저가 요청할 때마다 → 위에서 만든 것 같은 **컨테이너를 GPU 노드에 띄워** 연결해 준다.
2. 사용자가 끝내면 → 컨테이너를 **정리**한다.

→ 8-5의 `./repo.sh launch --container`를 **사람 대신 자동으로, 사용자마다** 해 주는 것이다.

### 24-3. 웹 클라이언트 쪽 흐름
web-viewer-sample의 `stream.config.json`을 `"source": "stream"`으로 바꾸면 OKAS용 화면이 나온다 (README).
| 단계 | 클라이언트가 하는 일 | 쉽게 말하면 |
|---|---|---|
| ① | App Server(앱 목록 API)·Stream Server 주소 입력 | 접수 창구 주소 |
| ② | 앱 → 버전 → **프로필**(GPU·설정 묶음) 고르기 (목록은 OKAS API에서) | 메뉴에서 고르기 |
| ③ | 스트리밍 **세션** 요청 → 세션 id 받음 | 주문하고 번호표 받기 |
| ④ | 세션 상태를 **폴링**(계속 물어봄)해 준비될 때까지 기다림 | "제 거 나왔어요?" 반복 |
| ⑤ | 받은 연결 정보로 `AppStreamer` 연결 (8-3과 같은 화면) | 음식 받기 |
| ⑥ | End Stream → 세션 종료 요청 → 컨테이너 정리 | 다 먹고 반납 |

### 24-4. 운영자가 하는 일 (공식 목표 3 "Kubernetes 등록")
1. 우리가 만든 이미지를 **레지스트리**(예: NGC private registry)에 올린다.
2. OKAS에 **"앱 · 버전 · 프로필"**로 등록한다.
- 클러스터 구성(Helm 차트, GPU Operator)은 이 과정 범위 밖이다 → 강사 시연 또는 문서 읽기.
- 처음 접속은 **셰이더 캐시** 때문에 오래 걸려, 클라이언트의 **재연결 시도 횟수를 늘려야** 할 수 있다 (README).

## 25. 8-5 정리
| 명령 | 결과 |
|---|---|
| `./repo.sh package` | 데스크톱 배포용 묶음 (`_build/packages/`) |
| `./repo.sh package --container` | Docker 이미지 (스트리밍 배포용) |
| `./repo.sh launch --container` | 이미지를 GPU·호스트 네트워크로 실행 |

---

## 26. 오늘 하루 한 장 요약
| 질문 | 답 |
|---|---|
| 왜 스트리밍? | 보는 사람에게 RTX GPU가 없어서. 앱은 서버 GPU에서, 화면만 영상으로 브라우저에 |
| 스트리밍 앱은 뭐가 다른가? | 같은 앱 + `omni.kit.livestream.webrtc` 확장 하나 = `_streaming.kit` |
| 왜 USD Viewer 템플릿? | 뷰포트만 있어 가장 가볍고, 웹이 시키는 대로 하는 구조라 스트리밍에 맞다 |
| 첫 실행이 왜 이렇게 오래? | RTX 셰이더를 내 GPU에 맞게 컴파일 (한 번만, 이후 캐시) |
| `--no-window`는 왜? | 데스크톱 창과 스트리밍이 충돌하지 않게. 서버에는 원래 화면이 없음 |
| 웹과 앱은 어떻게 대화? | `event_type` + `payload` JSON 메시지. Kit 안에서는 메시지 버스 이벤트 |
| 새 메시지를 만들려면? | Kit: 받을 이름 **구독**, 보낼 이름 **등록 후 dispatch** / 웹: `AppStream.sendMessage` + `_handleCustomEvent` |
| 왜 웹 없이 먼저 시험? | 문제가 웹·연결·Kit 중 어디인지 나누려고 (`--exec test_color.py`) |
| 왜 컨테이너? | 앱과 필요한 모든 것을 이미지 하나로 → 어느 서버에서든 같게. OKAS·Cloud는 이미지를 받아 실행 |
| OKAS는? | Kubernetes 위에서 사용자마다 컨테이너를 자동으로 띄우고 정리하는 서비스 |

## 27. 명령 한눈에 보기 (치트시트)
| 단계 | 터미널 | 명령 |
|---|---|---|
| 앱 만들기 | 🔧 | `./repo.sh template new` |
| 빌드 | 🔧 | `./repo.sh build` |
| 데스크톱 실행 | 🖥️ 1 | `./repo.sh launch -- --/app/auto_load_usd='${omni.usd_viewer.samples}/samples_data/stage01.usd'` → `xyz.dt_viewer.kit` |
| 스트리밍 실행 | 🖥️ 1 | `./repo.sh launch -- --no-window` → `xyz.dt_viewer_streaming.kit` |
| 포트 확인 | 🔧 | `ss -ltnp \| grep 49100` |
| 웹 준비 (처음) | 🌐 2 | `npm install` |
| 웹 서버 | 🌐 2 | `npm run dev` → Chrome `http://localhost:5173` |
| 웹 패치 | 🔧 | `patch -p0 src/Window.tsx < ~/nvidia_dli/day08/labs/Window_color_panel.diff` |
| Kit만 시험 | 🖥️ 1 | `_build/linux-x86_64/release/xyz.dt_viewer.kit.sh --/app/auto_load_usd='...' --exec ~/nvidia_dli/day08/labs/test_color.py` |
| 이미지 만들기 | 🔧 | `./repo.sh package --container --name xyz-dt-viewer` → `_streaming.kit` |
| 컨테이너 실행 | 🖥️ 1 | `./repo.sh launch --container` |

## 28. 스스로 확인 (퀴즈)
1. Kit App Streaming에서 **서버 → 브라우저**, **브라우저 → 서버**로 각각 무엇이 가나?
2. `xyz.dt_viewer.kit`와 `xyz.dt_viewer_streaming.kit`의 차이는?
3. `./repo.sh launch`로만 띄웠더니 빈 화면이다. 고장인가?
4. 실행 명령에서 `${omni.usd_viewer.samples}`를 작은따옴표로 감싸는 이유는?
5. `ss -ltnp | grep 49100`에서 `0.0.0.0:49100 LISTEN`은 무슨 뜻인가?
6. 다른 PC에서 돌고 있는 Kit 앱을 내 브라우저로 보려면 무엇을 바꾸나?
7. Kit 쪽에서 새 메시지를 받으려면 무엇을, 웹으로 보내려면 무엇을 해야 하나?
8. 응답은 success인데 상자 색이 안 바뀌었다. 왜일 수 있나?
9. `#e61a1a`를 Kit에 보낼 색 [R, G, B] (0~1)로 바꾸면?
10. 컨테이너 이미지를 만들 때 왜 반드시 `_streaming.kit`를 골라야 하나?

<details><summary>정답 보기</summary>

1. 서버 → 브라우저: 화면 영상(+ 메시지) / 브라우저 → 서버: 마우스·키보드 입력(+ 메시지). 메시지(JSON)는 양방향
2. 스트리밍 쪽은 본체에 `omni.kit.livestream.webrtc`(WebRTC 스트리밍 확장)를 더한 것
3. 아니다. USD Viewer는 웹 클라이언트가 `openStageRequest`로 "이 파일 열어"라고 보내기를 기다리는 앱이다. 데스크톱에서는 `--/app/auto_load_usd`로 열 파일을 준다
4. bash가 `${...}`를 자기 변수로 해석해 빈 글자로 바꾸지 않고, 글자 그대로 Kit에 넘기려고 (Kit이 그 토큰을 확장 경로로 바꿈)
5. kit 프로그램이 이 PC의 모든 네트워크 주소의 49100번 포트에서 접속을 기다리고 있다 (WebRTC 신호 서버 준비 완료)
6. web-viewer-sample의 `stream.config.json`에서 `local.server`를 그 PC의 IP로
7. 받기: 메시지 버스에서 그 이름을 구독(`create_subscription_to_pop_by_type`) / 보내기: `register_event_type_to_send`로 등록한 뒤 버스에 `dispatch`
8. 상자 재질이 텍스처(콘크리트)라 기본 색을 덮음 → `diffuse_tint`도 바꿔야 함. (금속 재질은 그 입력 자체가 없을 수 있음)
9. e6 = 230, 1a = 26 → [230/255, 26/255, 26/255] ≈ [0.90, 0.10, 0.10]
10. 컨테이너의 entrypoint가 그 .kit을 창 없이 실행하는데, 스트리밍 확장이 없는 본체를 고르면 브라우저로 볼 수 없기 때문
</details>

## 29. 연결된 노트
- 7일차 정리 (17절 "8일차 미리 보기"): [2026-12-02_Day07-HIL-and-SDG.md](2026-12-02_Day07-HIL-and-SDG.md)
- Docker 개념·GPU·네트워크: [05_Tools-and-Platforms/Docker](../05_Tools-and-Platforms/Docker/README.md)
- 네트워크(IP, 방화벽, 포트)·SSH: [7일차 용어 사전](2026-12-02_Day07-Terms.md) B절

## 참고 자료
- kit-app-template (107.3): https://github.com/NVIDIA-Omniverse/kit-app-template/tree/107.3
- web-viewer-sample (1.5.2): https://github.com/NVIDIA-Omniverse/web-viewer-sample/tree/1.5.2
- NVIDIA GTC 세션 (8-1에서 인용): https://www.nvidia.com/en-us/on-demand/session/gtc26-dlit81798/
