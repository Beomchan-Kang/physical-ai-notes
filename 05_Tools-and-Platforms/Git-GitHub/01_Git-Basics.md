---
title: Git 기초
aliases: [깃, Git 사용법]
category: 05_Tools-and-Platforms
level: 입문
status: growing
source: [Pro Git (git-scm.com/book), 개인 학습자료(로컬 git 폴더) — 반영 예정]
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

## 설치와 첫 설정 (Windows)
1. https://git-scm.com 에서 **Git for Windows** 설치 → 기본 옵션 그대로 진행해도 된다. (Git Bash가 함께 설치됨)
2. 터미널(Git Bash 또는 PowerShell)에서 이름·이메일 등록 (한 번만):
   ```bash
   git config --global user.name "내 이름"
   git config --global user.email "GitHub에 등록한 이메일"
   git config --global init.defaultBranch main
   ```
3. 확인: `git --version`, `git config --list`

> 명령어가 부담스러우면 **GitHub Desktop**(GUI) 또는 **VS Code의 Source Control 탭**으로 시작해도 된다. 개념은 똑같다.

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
- 다음에 볼 것: [[02_GitHub-Basics]], [[03_Using-Robot-Repos]]

## 참고 자료
- Pro Git (무료, 한국어판 있음): https://git-scm.com/book/ko/v2
- GitHub Docs — Git 시작하기: https://docs.github.com/ko/get-started
