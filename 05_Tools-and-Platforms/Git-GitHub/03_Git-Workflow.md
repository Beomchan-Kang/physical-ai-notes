---
title: Git 동작 원리와 기본 사용 (add, commit, rm, mv, .gitignore)
aliases: [Git 기본 사용, Staging Area, 파일 상태]
category: 05_Tools-and-Platforms
level: 입문
status: growing
source: [개인 학습자료 06. Git의 버전 관리, 07. Git 기본 사용]
updated: 2026-11-29
---

# Git 동작 원리와 기본 사용

## 1. Git은 버전을 어떻게 저장하나? — Diff가 아니라 Snapshot

| | SVN 등 다른 VCS | Git |
|---|---|---|
| 저장 방식 | 파일별 **변경분(Diff)**을 시간순으로 쌓음 | commit하는 순간 전체 파일의 **스냅샷**을 저장 |
| 바뀌지 않은 파일 | — | 새로 저장하지 않고 이전 스냅샷을 **가리키기만** 함 (성능) |

```
Diff 방식:   v1 ──(+Δ1)──▶ v2 ──(+Δ2)──▶ v3        특정 버전 = v1에 Δ를 차례로 적용
Snapshot:    [A1 B1 C1] → [A2 B1 C1] → [A2 B2 C2]   특정 버전 = 그 시점 사진 그대로
                              ↑ 안 바뀐 B1, C1은 링크만
```
→ 그래서 Git은 특정 버전으로 이동(checkout)하거나 브랜치를 만드는 것이 빠르다.

## 2. 세 영역과 파일 상태

```
 Working Directory        Staging Area (Index)        Repository (.git)
 내가 실제로 편집하는 폴더   다음 commit에 넣을 목록      commit된 스냅샷들
        │  git add  ────────────▶ │  git commit ─────────────▶ │
        │ ◀──────────────── git checkout / restore ───────────── │
```

| 상태 | 의미 | 어디에 |
|---|---|---|
| **Untracked** | Git이 아직 모르는 새 파일 | Working Directory |
| **Modified** | 추적 중인 파일을 수정했지만 아직 add 안 함 | Working Directory |
| **Staged** | add해서 다음 commit에 들어갈 예정 | Staging Area |
| **Committed** | 저장소에 스냅샷으로 안전하게 저장됨 | Repository |

**작업 순서**: ① Working Directory에서 수정 → ② `git add`로 Staging → ③ `git commit`으로 Repository에 저장

> 💡 왜 Staging이 따로 있나? 여러 파일을 고쳤어도 **관련된 변경만 골라서** 하나의 commit으로 묶을 수 있게 하기 위해서다.
> 예: 보상 함수 수정과 README 오타 수정을 각각 다른 commit으로.

## 3. 기본 명령어

| 명령 | 하는 일 |
|---|---|
| `git status` | Working Directory와 Staging Area의 상태 표시. **무엇을 하든 먼저 실행하는 습관** |
| `git add <파일>` | 새 파일(Untracked)이나 수정된 파일(Modified)을 Staged로 |
| `git commit -m "메시지"` | Staged 변경을 스냅샷으로 저장 |
| `git commit` (-m 없이) | 에디터가 열려 메시지를 쓴다. **메시지 없이 닫으면 commit이 취소**된다 |
| `git commit -a -m "메시지"` | add를 생략하고 **이미 추적 중인 파일의 수정분**을 바로 commit |
| `git rm <파일>` | 파일을 삭제하고 그 삭제를 Staged로 (commit해야 완료) |
| `git mv <old> <new>` | 이름 변경 또는 이동 (Staged 상태가 됨) |

### `git commit -a`의 주의점
- **새 파일(Untracked)은 포함되지 않는다.** 새 파일은 반드시 한 번 `git add` 해야 한다.
- 편하지만 원치 않는 수정까지 같이 들어갈 수 있으니, 실행 전에 `git status`로 확인한다.

### `git rm` — 두 가지 경우
| 순서 | 결과 |
|---|---|
| `git rm file` | 폴더에서도 지워지고 삭제가 Staged로 → `git commit` |
| 탐색기나 `rm`으로 먼저 삭제 | Git은 "deleted"(Modified)로 인식 → `git rm file` 또는 `git add file`로 Staged → `git commit` |
> 폴더에는 남기고 Git 추적만 끊고 싶으면 `git rm --cached <파일>`. 실수로 올린 로그나 큰 파일을 정리할 때 쓴다.

### `git mv`는 사실 세 동작의 합
```bash
git mv old.txt new.txt
# 아래와 같은 효과
cp old.txt new.txt  &&  git rm old.txt  &&  git add new.txt
```
- 폴더를 바꾸는 이동(`git mv a.txt src/a.txt`)도 Git은 **rename**으로 인식한다.
- 탐색기에서 직접 이름을 바꿔도, 삭제된 옛 파일과 새 파일을 모두 add하면 Git이 내용을 비교해서 rename으로 알아서 처리한다.

## 4. 함정: add한 뒤에 또 수정하면?

```bash
echo "a" >> test.txt
git add test.txt        # 이 시점의 내용이 Staged
echo "b" >> test.txt    # 추가 수정 → Modified
git status
#   Changes to be committed:     modified: test.txt   ← "a"까지
#   Changes not staged for commit: modified: test.txt ← "b" 추가분
git commit -m "..."     # "a"까지만 저장됨. "b"는 여전히 Modified
```
**commit은 add한 시점의 스냅샷만 저장한다.** 마지막 수정까지 넣으려면 commit 직전에 다시 `git add`한다.

## 5. `.gitignore` — Git이 무시할 파일

저장소 최상위에 `.gitignore` 파일을 만들고 패턴을 적는다.
```gitignore
*.csv          # 확장자가 csv인 모든 파일
logs/          # logs 폴더 전체
!keep.csv      # 예외: 이 파일은 무시하지 않음
/build         # 최상위의 build만
```
- 무시된 파일은 `git status`에 나오지 않고, `git add`해도 들어가지 않는다.
- `.gitignore` 자체는 commit해서 팀과 공유한다.
- **이미 commit된 파일은 나중에 `.gitignore`에 넣어도 계속 추적된다** → `git rm --cached <파일>`로 추적을 끊어야 한다.
- 언어별 템플릿: https://github.com/github/gitignore (예: `Python.gitignore`). GitHub에서 저장소를 만들 때 선택할 수도 있다.

## 6. ⚠️ `git add *`는 쓰지 말자
학습자료에서 특히 강조하는 부분이다.
- `*`는 Git이 아니라 **셸이 먼저 파일 이름으로 펼친다.** 그래서 의도와 다르게 동작한다.
  - `.`으로 시작하는 숨김 파일(`.gitignore` 등)은 빠진다.
  - 무시 대상 파일 이름이 목록에 직접 들어가서 에러가 나기도 한다.
- 무엇보다 **확인하지 않고 전부 담는 습관**이 위험하다. 비밀번호·토큰이 든 설정 파일, 학습 체크포인트, 대용량 로그가 그대로 올라갈 수 있다.

**권장 습관**
```bash
git status              # 1. 무엇이 바뀌었는지 먼저 보기
git add 파일1 파일2      # 2. 올릴 파일을 골라 담기
git add .               #    (status로 확인한 뒤 전부 담을 때만)
git status              # 3. Staged 목록 다시 확인
git commit -m "..."
```

## 연결된 개념
- 선수 지식: [[01_Git-Basics]]
- 다음에 볼 것: [[04_Git-History]], [[05_Remote-Repository]]
