---
title: GitHub 기초
aliases: [깃허브]
category: 05_Tools-and-Platforms
level: 입문
status: growing
source: [docs.github.com, 개인 학습자료 02. GitHub 사용, 03. 2단계 인증 설정, 05. Git Repository]
updated: 2026-11-28
---

# GitHub 기초

## 한 줄 정의
GitHub는 Git 저장소를 호스팅하고 협업 기능을 제공하는 웹 서비스다. 로봇·AI 오픈소스의 대부분이 여기에 있다.

## GitHub vs GitLab

| | GitHub (https://github.com) | GitLab (https://gitlab.com) |
|---|---|---|
| 형태 | 클라우드 웹 서비스 | **설치형**(회사 서버에 직접 설치) + 클라우드형 |
| 주 사용처 | 오픈소스, 개인, 일반 기업 | 소스 보안이 중요한 기업 (설치형) |
| 기능 | 저장소 호스팅, Issue, PR, Actions 등 | Issue tracker, Remote 저장소, API, Team·Group 등 (GitHub와 비슷) |
| 참고 | 소스 보안이 아주 중요한 회사는 사용을 꺼리기도 함 | 클라우드형은 소규모 팀 무료 요금제가 있음 |

> Git이라는 같은 도구를 쓰므로 명령어(clone, push, pull)는 둘 다 똑같다. 서버 주소만 다르다.

## 가입과 계정 보안

### 가입
1. https://github.com 접속 → **Sign up**
2. 이메일, 비밀번호, 사용자 이름 입력 → 계정 생성
3. 이메일로 온 인증 코드 입력
4. 요금제는 **Free**로 충분하다 (Public·Private 저장소 모두 무료).

### 2단계 인증 (2FA) 설정
GitHub는 코드를 올리는 계정에 2FA를 사실상 필수로 요구한다.
1. 오른쪽 위 **프로필 아이콘** → **Settings**
2. 왼쪽 메뉴 **Password and authentication** → **Enable two-factor authentication**
3. 방법 선택
   - **Authenticator App** (Google Authenticator 등): QR 코드를 스캔한다. 더 안전해서 권장된다.
   - **SMS**: 휴대폰 번호를 등록하고 문자로 받은 코드를 입력한다. 학습자료에서는 간단하게 이 방법을 사용한다.
4. **Recovery codes (복구 코드)를 반드시 저장**한다. 휴대폰을 잃어버리면 이 코드로만 로그인할 수 있다.
5. 확인: Sign out → 다시 Sign in → 인증 코드를 요구하면 설정 완료.

### Personal Access Token (PAT)
터미널에서 GitHub에 push하거나 Private 저장소를 clone할 때는 **비밀번호 대신 토큰**을 쓴다.

**발급 방법 (classic)**
1. 프로필 아이콘 → **Settings** → 왼쪽 맨 아래 **Developer settings**
2. **Personal access tokens → Tokens (classic)** → **Generate new token (classic)**
3. Note(용도 메모), **Expiration(만료 기간)**, Scope(권한)를 정한다. 저장소 작업만 할 거면 `repo`만 체크한다.
4. **Generate token** → 생성된 토큰(`ghp_...`)을 **바로 복사해서 안전한 곳에 저장**한다. 페이지를 벗어나면 다시 볼 수 없다.

**사용 방법**
- 권장: `git clone https://github.com/<owner>/<repo>.git` 후 로그인 창이나 비밀번호 칸에 토큰을 입력한다. Windows의 Git Credential Manager가 토큰을 기억해 준다.
- 학습자료 방식: 주소에 토큰을 직접 넣는다.
  ```bash
  git clone https://<username>:<token>@github.com/<owner>/<repo>.git
  ```

> ⚠️ **보안 주의**
> - 주소에 토큰을 넣으면 `.git/config`와 터미널 기록(history)에 토큰이 **평문으로 남는다**. 연습용에서만 쓰고, 평소에는 Credential Manager나 [GitHub CLI](https://cli.github.com)(`gh auth login`)를 쓰는 편이 안전하다.
> - 학습자료처럼 **만료 없는 토큰**은 편하지만, 유출되면 계속 악용될 수 있다. 가능하면 만료 기간을 두자 (예: 90일).
> - 토큰을 코드, 노트, 스크린샷에 남기지 않는다. 노출됐다면 Settings에서 **즉시 삭제(Revoke)**한다.
> - 더 세밀한 권한이 필요하면 **Fine-grained token**(저장소별 권한 지정)을 쓴다.

## 저장소 페이지 읽는 법 (처음 보는 repo에서 가장 먼저 볼 것)

| 위치 | 무엇을 확인하나 |
|---|---|
| **README.md** | 무엇을 하는 프로젝트인지, 설치·실행 방법. **항상 제일 먼저 읽는다.** |
| **LICENSE** | 써도 되는지(MIT/Apache-2.0/BSD = 자유롭게 사용 가능, GPL = 공개 의무, 없음 = 원칙적으로 사용 불가). 교육·책에 쓸 때 특히 중요. |
| **Releases / Tags** | 안정 버전. Isaac Lab처럼 Isaac Sim 버전과 맞춰야 하는 경우 여기서 버전을 고른다. |
| **Branch 선택 메뉴** | `main`(최신·불안정할 수 있음), `develop`, `release/x.y` 등. |
| **Issues** | 다른 사람들이 겪은 에러와 해결법. 에러가 나면 먼저 검색. |
| **Pull requests** | 진행 중인 변경 제안. |
| **Stars / 최근 commit 날짜** | 얼마나 쓰이고, 아직 관리되는지 판단. |
| `requirements.txt`, `pyproject.toml`, `environment.yml` | 어떤 패키지·버전이 필요한지. |

## 받아오는 3가지 방법

| 방법 | 언제 | 특징 |
|---|---|---|
| **Download ZIP** (`Code` 버튼) | 파일만 잠깐 보고 싶을 때 | 이력 없음, 업데이트 받기 어려움. 큰 파일(LFS)이 빠질 수 있음. |
| **Clone** | 받아서 실행·수정할 때 (대부분) | `git pull`로 업데이트 가능. |
| **Fork → Clone** | 수정해서 **내 GitHub에 올려두고** 싶을 때, 기여(PR)할 때 | 내 계정에 사본이 생긴다. |

## 내 저장소 만들고 올리기
1. GitHub 우상단 `+` → **New repository** → 이름 입력 → Public/Private 선택 → Create
2. 로컬 폴더를 연결해 올리기:
   ```bash
   cd 내폴더
   git init
   git add .
   git commit -m "first commit"
   git branch -M main
   git remote add origin https://github.com/<내아이디>/<저장소>.git
   git push -u origin main
   ```
3. 처음 push할 때 로그인 창이 뜨면 브라우저로 인증하거나 **Personal Access Token**을 입력한다 (위 "Personal Access Token" 참고).

## 협업 흐름: Pull Request (PR)
```
fork 또는 branch 만들기 → 수정·commit → push → GitHub에서 "Compare & pull request"
→ 리뷰·토론 → Merge
```
혼자 쓸 때도 "실험 브랜치 → PR → merge" 습관을 들이면 변경 기록이 깔끔하게 남는다.

## 로봇 저장소에서 자주 만나는 것

### Git LFS (Large File Storage)
- 메시(.stl/.obj/.dae), USD, 체크포인트 같은 **큰 파일**을 별도로 저장하는 확장.
- clone했는데 메시 파일이 몇 줄짜리 텍스트(`version https://git-lfs...`)라면 LFS 파일이 안 받아진 것.
  ```bash
  git lfs install    # 한 번만
  git lfs pull       # 저장소 안에서 실제 파일 받기
  ```

### Submodule
- 저장소 안에 다른 저장소가 들어 있는 구조. 폴더가 비어 있으면:
  ```bash
  git clone --recurse-submodules <url>
  # 이미 받았으면
  git submodule update --init --recursive
  ```

### 특정 버전 쓰기
```bash
git clone --branch v2.3.0 https://github.com/isaac-sim/IsaacLab.git
```
Isaac Lab ↔ Isaac Sim처럼 **버전 짝**이 중요한 경우 README의 호환 표를 확인하고 태그를 고정한다.

## 헷갈리기 쉬운 점
- **Fork vs Clone**: fork는 GitHub 위에서 내 계정으로 복사, clone은 내 컴퓨터로 복사.
- **Public 저장소에 비밀번호·API 키를 올리지 말 것.** 한 번 올라가면 지워도 이력에 남는다.

## 연결된 개념
- 선수 지식: [[01_Git-Basics]]
- 다음에 볼 것: [[03_Using-Robot-Repos]]

## 참고 자료
- GitHub Docs (한국어): https://docs.github.com/ko
- Git LFS: https://git-lfs.com
- GitHub Desktop: https://desktop.github.com
