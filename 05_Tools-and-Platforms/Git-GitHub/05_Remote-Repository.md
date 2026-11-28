---
title: Remote 저장소 (remote, push, pull, fetch)
aliases: [원격 저장소, git remote, push, pull]
category: 05_Tools-and-Platforms
level: 입문
status: growing
source: [개인 학습자료 09. Remote 저장소]
updated: 2026-11-29
---

# Remote 저장소

## 한 줄 정의
Remote 저장소는 GitHub처럼 **네트워크 너머에 있는 저장소**다. Local 저장소와 **push(올리기)**, **pull·fetch(받기)**로 동기화한다.

```
 Local Repository  ── git push ──▶  Remote Repository (GitHub, 이름: origin)
                   ◀─ git pull ───   (pull = fetch + merge)
```
- `git clone`으로 받은 저장소는 Remote가 이미 `origin`이라는 이름으로 연결되어 있다.
- `git init`으로 만든 저장소는 Remote를 **직접 추가**해야 한다.

## Remote 관리 명령

| 하고 싶은 것 | 명령 |
|---|---|
| Remote 추가 | `git remote add <이름> <URL>` |
| 기본 이름으로 추가 (관례) | `git remote add origin <URL>` |
| 주소 변경 (토큰 바꿀 때 등) | `git remote set-url origin <URL>` |
| 이름 변경 | `git remote rename <old> <new>` |
| 삭제 | `git remote remove <이름>` |
| 목록과 주소 보기 | `git remote -v` |
| 상세 정보 (브랜치 추적 상태 등) | `git remote show origin` |

> Remote 이름은 아무거나 쓸 수 있지만 **기본은 항상 `origin`**으로 한다. 다른 사람 저장소를 fork해서 원본도 연결할 때는 원본을 보통 `upstream`이라고 부른다.

## 동기화 명령

| 명령 | 의미 |
|---|---|
| `git push origin main` | Local의 main 브랜치 commit을 Remote의 main으로 올리기 |
| `git push -u origin main` | 위와 같고, **추적 관계를 기억**시킴 → 이후엔 `git push`만 쳐도 됨 |
| `git pull origin main` | Remote main의 새 commit을 받아서 Local에 **합치기** |
| `git fetch origin` | Remote의 새 commit을 받아오기만 하고 **합치지는 않음** (먼저 확인하고 싶을 때) |

> 학습자료 슬라이드의 push 예시 줄에 `git pull origin main`이라고 적힌 부분은 `git push origin main`의 오타로 보인다.

### pull = fetch + merge
```bash
git fetch origin              # 1. Remote 내용 받아오기 (origin/main 갱신)
git log --oneline main..origin/main   # 2. 새로 온 commit 확인
git merge origin/main         # 3. 내 main에 합치기
```
처음에는 `git pull`로 충분하다. 내 작업과 Remote 변경이 겹칠 것 같을 때 fetch로 먼저 확인한다.

## 실습 A: Local에서 시작해서 Remote에 올리기
```bash
# 1. Local 저장소 만들고 commit
mkdir remote_test && cd remote_test
git init
echo "# remote test" > README.md
git add README.md && git commit -m "first commit"

# 2. GitHub에서 '빈' 저장소 생성 (README 체크하지 않기!) → HTTPS 주소 복사

# 3. Remote 연결 & push
git remote add origin https://github.com/<id>/remote_test.git
git remote -v
git push -u origin main
```
- 인증 창이 뜨면 로그인하거나 **토큰**을 입력한다 → [[02_GitHub-Basics]]
- 학습자료처럼 `https://<user>:<token>@github.com/...` 주소를 쓰면 매번 입력하지 않아도 되지만, 토큰이 `.git/config`에 남는다는 점을 기억하자.
- GitHub에서 README를 만들어 둔 저장소에 push하면 **이력이 서로 달라서 거부**된다. 가장 쉬운 방법은 빈 저장소로 만드는 것이다. 이미 README가 있다면 `git pull origin main --allow-unrelated-histories`로 먼저 합친 뒤 push한다.

## 실습 B: Remote에서 시작해서 받기
```bash
# 1. GitHub에서 README 포함 저장소 생성 → 주소 복사
git clone https://github.com/<id>/remote_test2.git
cd remote_test2
git remote -v            # origin이 자동 설정되어 있음

# 2. GitHub 웹에서 README.md 수정 → 웹에서 바로 Commit changes

# 3. Local에서 받기
git pull
git log --oneline        # 웹에서 한 commit이 보임
```

## 자주 만나는 상황
| 메시지 | 의미 / 해결 |
|---|---|
| `rejected ... (fetch first)` / `non-fast-forward` | Remote에 내가 없는 commit이 있다 → `git pull` 후 다시 `git push` |
| `Your branch is ahead of 'origin/main' by 3 commits` | Local에 아직 안 올린 commit 3개 → `git push` |
| `Your branch is behind ...` | Remote에 새 commit이 있다 → `git pull` |
| `Authentication failed` | 비밀번호 대신 토큰 필요, 또는 토큰 만료 → 새 토큰으로 `git remote set-url` |

## 연결된 개념
- 선수 지식: [[03_Git-Workflow]], [[02_GitHub-Basics]]
- 다음에 볼 것: [[06_Branch-and-Checkout]]
