---
title: Merge와 Conflict
aliases: [병합, 충돌, git merge, Fast-forward]
category: 05_Tools-and-Platforms
level: 입문
status: growing
source: [개인 학습자료 11. Merge and Conflict]
updated: 2026-11-29
---

# Merge와 Conflict

## 1. Merge란?
**현재 있는 브랜치(HEAD)에 다른 브랜치의 변경을 합치는 작업**이다.
브랜치를 합칠 때만이 아니라 `git pull`(= fetch + **merge**)을 할 때도 일어난다.

```bash
git checkout main      # 1. 합쳐서 '받을' 브랜치로 이동
git merge dev          # 2. dev의 변경을 main에 합치기
```
> 방향이 헷갈리면 이렇게 기억한다: **"나(HEAD)에게 ○○를 가져온다."** `git merge dev` = 지금 브랜치에 dev를 가져온다.

## 2. Merge의 네 가지 경우

### ① 양쪽 다 변경이 있을 때 → Merge Commit 생성
main에서 dev를 merge:
```
before                               after  (git merge dev, HEAD=main)
C0─C1─C2─C3─C5   ← main (HEAD)       C0─C1─C2─C3─C5─C6   ← main (HEAD)
         └─C4    ← dev                        └─C4──┘    ← dev
```
- 두 갈래를 합친 **새 commit C6(Merge Commit)**가 만들어진다. C6의 부모는 C5와 C4 두 개다.
- **main만 C6로 이동**하고, dev는 C4에 그대로 있다.

### ② 반대로 dev에서 main을 merge
```
C0─C1─C2─C3─C5          ← main
         └─C4──C6       ← dev (HEAD)    (C6 = C4 + C5)
```
- 이번에는 **dev가 C6로 이동**하고, main은 그대로다.
- 용도: 내 작업 브랜치에 main의 최신 변경을 먼저 받아 두고 계속 작업할 때.

### ③ main에 변경이 없을 때 dev를 merge → Fast-forward
```
before                         after
C0─C1─C2       ← main (HEAD)   C0─C1─C2─C4   ← main (HEAD), dev
         └─C4  ← dev
```
- main이 dev의 조상이라 합칠 것이 없다. **main 포인터만 C4로 앞으로 당긴다.**
- 새 Merge Commit이 생기지 않는다. 이걸 **Fast-forward**라고 한다.

### ④ dev에서, 변경이 없는 main을 merge
- dev가 이미 main의 내용을 다 갖고 있다 → **아무 일도 일어나지 않는다** (`Already up to date.`).

| 경우 | 결과 |
|---|---|
| 양쪽 다 새 commit 있음 | **Merge Commit** 생성 (충돌 가능) |
| 받는 쪽에 새 commit 없음 | **Fast-forward** (포인터만 이동) |
| 가져올 쪽에 새 commit 없음 | 변화 없음 (`Already up to date`) |

> 💡 (보충) Fast-forward가 가능해도 일부러 Merge Commit을 남기고 싶으면 `git merge --no-ff dev`. "여기서 dev 기능이 합쳐졌다"는 기록이 이력에 남는다.

## 3. Conflict란?
**두 브랜치가 같은 파일의 같은 부분을 서로 다르게 수정해서** Git이 자동으로 합칠 수 없을 때 생긴다. **개발자가 직접 골라야 한다.**
- 다른 파일을 고쳤거나, 같은 파일이라도 다른 줄을 고쳤다면 Git이 자동으로 합친다(Auto-merging).

```text
$ git merge dev3
Auto-merging main.py
CONFLICT (content): Merge conflict in main.py
Automatic merge failed; fix conflicts and then commit the result.
```

### 충돌 난 파일 찾기 — `git status`
```text
You have unmerged paths.
  (fix conflicts and run "git commit")
  (use "git merge --abort" to abort the merge)
Unmerged paths:
        both modified:   main.py
```

### 충돌 표시 읽는 법
```text
<<<<<<< HEAD
print("hello, cat")        ← 지금 브랜치(HEAD = main)의 내용
=======
print("hello, dog")        ← 가져오려는 브랜치(dev3)의 내용
>>>>>>> dev3
```
> 학습자료의 개념 설명 슬라이드에는 끝줄이 `>>>>>>> HEAD`로 되어 있는데, 실제로는 **가져오는 브랜치 이름**(위 예에서는 `dev3`)이 표시된다. 실습 슬라이드의 화면이 맞다.

## 4. Conflict 해결 3단계
```bash
# 1. 파일 수정: 표시(<<<<<<<, =======, >>>>>>>)를 지우고 최종 내용만 남긴다
#    → 한쪽을 고르거나, 둘을 섞어서 새로 써도 된다
print("hello, cat")

# 2. 해결했다고 Git에 알리기
git add main.py

# 3. commit하면 Merge Commit이 만들어지고 merge가 끝난다
git commit                       # 기본 메시지 "Merge branch 'dev3'"가 자동으로 채워짐
```
- 학습자료 실습처럼 `git commit -a -m "resolved conflict"`로 2·3단계를 한 번에 해도 된다.
- **머지를 포기하고 원래대로**: `git merge --abort`
- VS Code에서 충돌 파일을 열면 `Accept Current` / `Accept Incoming` / `Accept Both` 버튼이 보인다. 클릭으로 고를 수 있어 편하다.

> 학습자료에는 "commit이 실패하면 `git commit -i`로 강제 commit"이라고 적혀 있다. 그런데 `-i`(`--include`)는 강제 옵션이 아니다. 지정한 파일을 Staged에 추가하면서 commit하는 옵션이다. merge 중 commit이 실패하는 이유는 대부분 **충돌 파일을 아직 `git add`하지 않았거나, 충돌 표시가 남아 있기 때문**이다. `git status`로 확인하고 add한 뒤 commit하면 된다.

## 5. Remote 브랜치와 Merge (실습 요약)
```bash
# GitHub 웹에서 dev2 브랜치를 만들고 파일 추가·commit 했다고 하자
git branch -a            # Local에는 dev2가 안 보임
git fetch                # Remote 정보를 받아오면 origin/dev2가 생김
git branch -a            # remotes/origin/dev2 확인
git checkout main
git merge origin/dev2    # Remote 브랜치 내용을 main에 합치기
```

## 6. 충돌을 줄이는 습관
- 작업 전에 `git pull`로 최신 상태 받기
- 브랜치는 **작고 짧게**: 오래 떨어져 있을수록 충돌이 커진다
- 한 commit에는 한 가지 변경만
- 같은 파일을 여러 명이 동시에 고칠 때는 미리 이야기하기

## 연결된 개념
- 선수 지식: [[06_Branch-and-Checkout]], [[05_Remote-Repository]]
- 다음에 볼 것: [[08_Tag]], Pull Request(GitHub에서 merge하기) → [[02_GitHub-Basics]]
