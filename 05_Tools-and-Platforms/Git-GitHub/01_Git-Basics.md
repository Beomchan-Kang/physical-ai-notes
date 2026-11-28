---
title: Git 기초
aliases: [깃, Git 사용법]
category: 05_Tools-and-Platforms
level: 입문
status: growing
source: [Pro Git (git-scm.com/book), 개인 학습자료 04. Git 설치+설정, 05. Git Repository]
updated: 2026-11-28
---

# Git 기초

## 한 줄 정의
Git은 파일의 변경 이력을 **스냅샷(commit)** 단위로 저장·관리하는 분산 버전 관리 시스템이다.

## 왜 Physical AI 공부에 필요한가?
- Isaac Lab, Isaac Sim 예제, 로봇 모델(URDF/MJCF/USD), 논문 코드가 **거의 전부 GitHub**에 있다.
- 내 실험 코드·설정(보상 함수, 하이퍼파라미터)을 바꿀 때마다 **언제든 이전 상태로 되돌릴 수** 있다.
- 이 노트 저장소 자체도 Git으로 관리한다.

## 핵심 개념 (그림으로 이해하기)

```
 작업 폴더            스테이징 영역          로컬 저장소             원격 저장소
(Working Dir)   →    (Staging Area)   →    (Local Repo)    ⇄     (Remote, GitHub)
   파일 수정         git add              git commit           git push / git pull
```

| 개념 | 설명 | 비유 |
|---|---|---|
| Repository (repo) | Git이 이력을 관리하는 프로젝트 폴더. 숨김 폴더 `.git`에 이력이 저장된다. | 프로젝트 전체 앨범 |
| Commit | 특정 시점의 파일 상태 스냅샷 + 메시지. 고유 ID(해시)가 붙는다. | 앨범의 사진 한 장 |
| Staging (add) | 다음 commit에 넣을 변경을 골라 담는 단계. | 사진 찍기 전 구도 잡기 |
| Branch | 독립적으로 작업하는 갈래. 기본 브랜치는 보통 `main`. | 평행 세계 |
| Merge | 다른 브랜치의 변경을 합치는 것. | 평행 세계 합치기 |
| Conflict | 같은 줄을 서로 다르게 고쳐서 Git이 자동으로 못 합칠 때. 사람이 골라야 한다. | |
| Remote / origin | 원격 저장소(GitHub). 기본 이름은 `origin`. | 클라우드 백업 |
| Clone | 원격 저장소 전체를 내 컴퓨터로 복사. | |
| Push / Pull | 내 commit을 원격에 올리기 / 원격의 새 commit을 받아오기. | |
| HEAD | 지금 내가 보고 있는 commit 위치. | |
| `.gitignore` | Git이 무시할 파일 목록(로그, 체크포인트, 가상환경 등). | |

## 설치

| OS | 방법 |
|---|---|
| **Ubuntu** (ROS 2·Isaac 작업 환경) | `sudo apt update && sudo apt upgrade` → `sudo apt install git` |
| **Windows** | https://git-scm.com 에서 **Git for Windows** 설치. 기본 옵션으로 진행해도 되고, Git Bash가 함께 설치된다. |

설치 확인: `git --version`

> 명령어가 부담스러우면 **GitHub Desktop**(GUI)이나 **VS Code의 Source Control 탭**으로 시작해도 된다. 개념은 똑같다.

## 설정 (git config)

### 설정 범위 3가지
좁은 범위의 설정이 넓은 범위의 설정을 덮어쓴다 (local > global > system).

| 범위 | 옵션 | 적용 대상 | 저장 위치 (Linux 기준) |
|---|---|---|---|
| System | `--system` | 이 컴퓨터의 **모든 사용자, 모든 저장소** | `/etc/gitconfig` |
| Global | `--global` | **나(현재 사용자)**의 모든 저장소 | `~/.gitconfig` |
| Local | `--local` (기본값) | **특정 저장소 하나** | `<저장소>/.git/config` |

### 처음에 한 번 해 둘 설정
```bash
# 1. 이름·이메일 (commit에 기록됨 → GitHub 계정 이메일과 같게)
git config --global user.name "내 이름"
git config --global user.email "GitHub에 등록한 이메일"

# 2. 기본 브랜치 이름을 main으로
git config --global init.defaultBranch main

# 3. commit 메시지 등을 쓸 에디터 (VS Code)
git config --global core.editor "code --wait"

# 4. 줄바꿈(CRLF) 설정 — OS에 맞게 하나만
git config --global core.autocrlf true     # Windows
git config --global core.autocrlf input    # Ubuntu / Mac
```

> 💡 **CRLF가 뭔가?** 줄바꿈 문자는 OS마다 다르다. Windows는 `CR(\r) + LF(\n)`, Unix/Mac은 `LF(\n)`만 쓴다.
> 설정을 안 하면 Windows 사용자와 Mac/Linux 사용자가 같은 저장소에서 일할 때, **내용은 그대로인데 줄바꿈 차이만으로 변경이 생긴 것처럼** 보일 수 있다.
> - `true` (Windows): 받을 때 LF → CRLF, 올릴 때 CRLF → LF로 바꿈
> - `input` (Linux/Mac): 올릴 때만 CRLF → LF로 바꿈
>
> 학습자료는 `--system`으로 설정하지만, 개인 PC에서는 `--global`로도 충분하다. (`--system`은 Linux에서 `sudo`가 필요)

> 💡 에디터를 VS Code로 할 때 `--wait`을 붙이면, Git이 VS Code 창이 닫힐 때까지 기다린다. 이게 없으면 commit 메시지 입력이 바로 끝나 버릴 수 있다.

### 설정 확인
| 하고 싶은 것 | 명령어 |
|---|---|
| 전체 설정 보기 | `git config -l` (= `git config --list`) |
| 어느 파일(범위)에서 온 설정인지 함께 보기 | `git config --list --show-origin` |
| 설정 하나만 보기 | `git config user.name` |

```text
$ git config --list --show-origin
file:/home/<user>/.gitconfig   user.name=...
file:/home/<user>/.gitconfig   user.email=...
file:/etc/gitconfig            core.autocrlf=input
```

## 저장소(Repository) 만들기

**저장소** = 버전 관리를 하는 폴더. 파일과 하위 폴더를 담을 수 있고, 이력은 숨김 폴더 `.git`에 저장된다.
- **Local 저장소**: 내 컴퓨터에 있는 저장소
- **Remote 저장소**: GitHub 같은 서버에 있는 저장소

### 만드는 방법 2가지

| 방법 | 명령어 | 언제 |
|---|---|---|
| **git init** | `git init` | 아직 버전 관리를 안 하던 **내 폴더**를 Git 저장소로 만들 때 |
| **git clone** | `git clone https://github.com/<owner>/<repo>.git` | GitHub 등 **Remote 저장소를 내 컴퓨터로 복사**할 때 |

### 실습 1: git init
```bash
mkdir -p ~/dev_ws/git_ws/test_project   # 연습용 작업 폴더
cd ~/dev_ws/git_ws/test_project
git init
# Initialized empty Git repository in .../test_project/.git/
ls -a          # .git 폴더가 생겼는지 확인
```
`.git` 폴더 안 주요 항목:

| 항목 | 역할 |
|---|---|
| `HEAD` | 지금 작업 중인 브랜치를 가리킴 |
| `config` | 이 저장소의 local 설정 |
| `hooks/` | commit 전후 등에 자동 실행할 스크립트 |
| `objects/`, `refs/` | 실제 commit 데이터와 브랜치 정보 |

> ⚠️ `.git` 폴더를 지우면 **이력이 전부 사라진다.** 직접 손대지 않는다.

### 실습 2: git clone
1. GitHub에서 **New repository**로 저장소를 만든다 (README, .gitignore 포함 가능).
2. 저장소 페이지의 `Code` 버튼에서 HTTPS 주소를 복사한다: `https://github.com/<owner>/<repo>.git`
3. 내 컴퓨터에서 clone:
   ```bash
   cd ~/dev_ws/git_ws
   git clone https://github.com/<owner>/<repo>.git
   cd <repo> && ls -a    # .git, README.md 등이 보이면 성공
   ```
4. **Private 저장소**를 받거나 push하려면 인증이 필요하다 → [[02_GitHub-Basics]]의 "Personal Access Token" 참고.

## 가장 자주 쓰는 흐름

### A. 남의 저장소를 받아서 쓰기 (가장 흔함)
```bash
git clone https://github.com/<owner>/<repo>.git   # 처음 한 번
cd <repo>
git pull                                          # 이후 업데이트 받을 때
```

### B. 내 저장소에서 작업하고 올리기 (매일 반복)
```bash
git status                  # 1. 뭐가 바뀌었나 확인
git add 파일명               # 2. 올릴 파일 담기 (전부: git add .)
git commit -m "무엇을 왜 바꿨는지"   # 3. 스냅샷 저장
git push                    # 4. GitHub에 올리기
```

### C. 실험용 브랜치 만들기
```bash
git switch -c exp/new-reward   # 새 브랜치 만들고 이동
# ... 수정, add, commit ...
git switch main                # main으로 돌아가기
git merge exp/new-reward       # 실험이 좋으면 합치기
```

## 명령어 치트시트

| 하고 싶은 것 | 명령어 |
|---|---|
| 상태 확인 | `git status` |
| 이력 보기 | `git log --oneline --graph` |
| 무엇이 바뀌었나 (줄 단위) | `git diff` |
| 수정 취소 (commit 전, 파일 하나) | `git restore 파일명` |
| add 취소 | `git restore --staged 파일명` |
| 마지막 commit 메시지 고치기 (push 전) | `git commit --amend` |
| 특정 commit 되돌리는 새 commit 만들기 | `git revert <해시>` |
| 브랜치 목록 / 이동 | `git branch` / `git switch 이름` |
| 원격 주소 확인 | `git remote -v` |
| 특정 버전(태그)으로 이동 | `git checkout v2.0.0` |
| 잠깐 변경 치워두기 | `git stash` / 다시 꺼내기 `git stash pop` |

## 헷갈리기 쉬운 점
- **Git ≠ GitHub**: Git은 내 컴퓨터의 도구, GitHub는 Git 저장소를 올려두는 웹 서비스. → [[02_GitHub-Basics]]
- **commit ≠ push**: commit은 내 컴퓨터에만 저장. push해야 GitHub에 올라간다.
- **`git reset --hard`, `git push --force`는 조심**: 이력이 지워질 수 있다. 되돌릴 땐 `revert`가 안전.
- **큰 파일(체크포인트 .pt, 영상, 메시)**은 일반 Git에 넣지 말 것 → `.gitignore` 또는 [[Git-LFS]].

## 로봇/시뮬레이션 프로젝트용 `.gitignore` 예시
```gitignore
# Python
__pycache__/
*.pyc
.venv/
# 학습 결과
logs/
outputs/
wandb/
*.pt
*.onnx
# OS
.DS_Store
Thumbs.db
```

## 연결된 개념
- 다음에 볼 것: [[02_GitHub-Basics]], [[03_Git-Workflow]], [[04_Git-History]], [[05_Remote-Repository]], [[06_Branch-and-Checkout]], [[07_Merge-and-Conflict]], [[08_Tag]], [[09_README-and-Markdown]], [[90_Using-Robot-Repos]]

## 참고 자료
- Pro Git (무료, 한국어판 있음): https://git-scm.com/book/ko/v2
- GitHub Docs — Git 시작하기: https://docs.github.com/ko/get-started
