---
title: Checkout과 Git Branch
aliases: [브랜치, git branch, git checkout, HEAD]
category: 05_Tools-and-Platforms
level: 입문
status: growing
source: [개인 학습자료 10. Checkout and Git Branch]
updated: 2026-11-29
---

# Checkout과 Git Branch

## 1. Checkout — 특정 버전으로 이동

```bash
git log --oneline          # 이동할 commit ID 확인
git checkout <commit_id>   # 예: git checkout 8d3dba8
```
Checkout하면 일어나는 일:
1. **Working Directory**가 그 버전의 파일 상태로 바뀐다.
2. **HEAD**가 그 commit을 가리킨다.

> **HEAD** = "내가 지금 보고 있는 위치"를 가리키는 포인터. 보통은 브랜치(예: main)를 가리키고, 브랜치는 그 브랜치의 최신 commit을 가리킨다.

### ⚠️ Detached HEAD (학습자료 외 보충)
commit ID로 checkout하면 HEAD가 브랜치가 아니라 commit을 **직접** 가리킨다. 이 상태를 **detached HEAD**라고 한다.
- 둘러보기만 하는 것은 안전하다.
- 이 상태에서 commit하면 어느 브랜치에도 속하지 않아 **나중에 잃어버리기 쉽다.**
- 돌아가기: `git checkout main` (또는 `git switch main`)
- 그 시점부터 작업을 이어가고 싶으면 브랜치로 만든다: `git switch -c fix-from-old`

> 💡 Isaac Lab처럼 버전이 중요한 저장소에서 `git checkout v2.3.0`(태그)으로 특정 릴리스를 쓰는 것도 같은 원리다.

## 2. Branch란?

개발하다 보면 코드를 복사해서 따로 실험하고 싶을 때가 많다.
- 원래 코드와 **상관없이 독립적으로** 개발하고
- 끝나면 원래 코드와 **병합**해야 한다.

Branch는 이걸 폴더 복사 없이 해 주는 기능이다. 특정 버전에서 갈래를 만들어 작업하다가 나중에 합칠 수 있다.
저장소를 만들면 **main 브랜치**가 기본으로 생긴다.

```
                 C4 ── C5   ← dev
                /
C1 ── C2 ── C3 ── C6        ← main  ← HEAD
```
- C3에서 `dev`를 만들어 C4, C5를 commit했다.
- main으로 돌아와 C6를 commit했다.
- 두 브랜치는 서로 영향을 주지 않는다. 합치는 것(merge)은 다음 자료에서 다룬다.

### Local 브랜치와 Remote 브랜치
| 표기 | 의미 |
|---|---|
| `main`, `dev` | 내 컴퓨터의 Local 브랜치 |
| `origin/main`, `origin/dev` | Remote(GitHub) 브랜치를 Local에서 기억해 둔 것 (fetch·pull 할 때 갱신됨) |

## 3. Branch 명령어

| 하고 싶은 것 | 명령 | 최신 Git의 대체 명령 |
|---|---|---|
| Local 브랜치 목록 | `git branch` | |
| Remote 브랜치 목록 | `git branch -r` | |
| 전체 목록 | `git branch -a` | |
| 브랜치 만들기 (이동은 안 함) | `git branch <이름>` | |
| 브랜치로 이동 | `git checkout <이름>` | `git switch <이름>` |
| 만들면서 바로 이동 | `git checkout -b <이름>` | `git switch -c <이름>` |
| Remote에 올리기 (배포) | `git push origin <이름>` | 처음엔 `git push -u origin <이름>` 권장 |
| Local 브랜치 삭제 | `git branch --delete <이름>` (= `-d`) | |
| Local 브랜치 강제 삭제 | `git branch -D <이름>` | |
| Remote 브랜치 삭제 | `git push origin --delete <이름>` | |

> 💡 `checkout`은 "브랜치 이동"과 "파일 되돌리기"를 둘 다 하는 명령이라 헷갈린다. 그래서 Git 2.23부터 **`switch`(브랜치 이동)**와 **`restore`(파일 되돌리기)**로 나뉘었다. 둘 다 써도 된다.

브랜치로 이동하면 **그 브랜치의 최신 commit**으로 Working Directory가 바뀌고, HEAD가 그 브랜치를 가리킨다.

## 4. 브랜치 삭제할 때 만나는 에러 2가지

| 에러 | 원인 | 해결 |
|---|---|---|
| `Cannot delete branch 'dev2' checked out at ...` | **지금 있는 브랜치**는 지울 수 없다 | `git checkout main`으로 다른 브랜치로 이동한 뒤 삭제 |
| `The branch 'dev2' is not fully merged.` | 그 브랜치에 **아직 어디에도 합쳐지지 않은 commit**이 있다. 지우면 그 commit을 잃는다 | 필요 없는 작업이 확실하면 `git branch -D dev2`. 아니면 먼저 merge |

> Local 브랜치를 지워도 Remote 브랜치는 남아 있다. Remote도 지우려면 `git push origin --delete dev2`.

## 5. 실습 흐름 (학습자료 요약)
```bash
git clone https://github.com/<id>/branch_project.git && cd branch_project
git branch -a                          # main, remotes/origin/main

echo a > a.txt && git add a.txt && git commit -m "add a"
echo b > b.txt && git add b.txt && git commit -m "add b"

git branch dev                         # dev 생성 (아직 main에 있음)
git checkout dev                       # dev로 이동
echo c > c.txt && git add c.txt && git commit -m "add c on dev"

git checkout main                      # main으로 → c.txt가 사라짐 (dev에만 있음)
echo more >> a.txt && git commit -a -m "edit a on main"

git log --oneline --graph --all        # 갈라진 구조 확인
git push origin dev                    # dev를 GitHub에 올리기

git branch dev2 && git push origin dev2
git branch --delete dev2               # (main에 있으므로 OK)
git push origin --delete dev2          # Remote에서도 삭제
```

## Physical AI 작업에서 브랜치 쓰는 예
- `main`: 잘 돌아가는 기본 환경
- `exp/reward-v2`: 보상 함수 실험
- `exp/dr-friction`: 마찰 도메인 랜덤화 실험
- 결과가 좋으면 main에 merge하고, 실패하면 브랜치를 그대로 두거나 삭제한다. 실험 기록은 [[08_Projects-and-Labs]]에 남긴다.

## 연결된 개념
- 선수 지식: [[04_Git-History]], [[05_Remote-Repository]]
- 다음에 볼 것: [[07_Merge-and-Conflict]], [[08_Tag]]
