---
title: Git History (git log)
aliases: [git log, 커밋 이력]
category: 05_Tools-and-Platforms
level: 입문
status: growing
source: [개인 학습자료 08. Git History]
updated: 2026-11-29
---

# Git History — `git log`

## 한 줄 정의
`git log`는 저장소의 commit 이력을 **최신순**으로 보여준다. commit마다 ID(해시), 작성자, 날짜, 메시지가 표시된다.

```text
commit 3f173996fdb96c6e...  (HEAD -> main)     ← commit ID, 현재 위치
Author: name <email>
Date:   Wed Oct 4 00:25:43 2023 +0900

    rename test2.txt                           ← commit 메시지
```
- 결과가 길면 페이지 화면(less)으로 열린다. **Space** 다음 페이지 · **b** 이전 페이지 · **/단어** 검색 · **q** 나가기
- `(HEAD -> main)`: 내가 지금 main 브랜치의 이 commit에 있다는 뜻
- `(origin/main)`: Remote 저장소의 main이 가리키는 commit → [[05_Remote-Repository]]

## 옵션 정리

| 하고 싶은 것 | 명령 | 예 |
|---|---|---|
| 최근 N개만 | `git log -N` | `git log -2` |
| 앞의 N개 건너뛰기 | `git log --skip N` | `git log --skip 5` |
| commit별 변경 내용(diff)까지 | `git log -p` | `git log -p -1` (최신 1개의 변경 내용) |
| 한 줄씩 간단히 | `git log --oneline` | `git log --oneline -5` |
| 작성자로 검색 | `git log --author=<이름 또는 이메일>` | `git log --author=beom -2` |
| **파일 내용**에 특정 문자열이 추가·삭제된 commit | `git log -S <문자열>` | `git log -p -S pycache` |
| **commit 메시지**로 검색 | `git log --grep <문자열>` | `git log --grep rename` |

옵션은 조합할 수 있다: `git log --oneline -5`, `git log -p -S reward --author=beom`

### 추가로 알아두면 좋은 옵션 (학습자료 외)
| 명령 | 용도 |
|---|---|
| `git log --oneline --graph --all` | **브랜치 구조를 그림으로** 보기 (브랜치 공부할 때 필수) → [[06_Branch-and-Checkout]] |
| `git log -- <파일경로>` | 특정 파일의 이력만 |
| `git log --since="2 weeks ago"` | 기간 지정 |
| `git show <commit_id>` | commit 하나의 상세 내용 |
| `git diff <id1> <id2>` | 두 commit 사이의 차이 |

## `-S`와 `--grep`의 차이
- `--grep reward` → commit **메시지**에 "reward"가 들어간 commit
- `-S reward` → **코드 내용**에서 "reward"라는 문자열이 생기거나 사라진 commit
  - 예: "이 보상 항이 언제 추가됐지?"를 찾을 때 유용

> 💡 학습자료의 한마디: **"뒤져보면 다 나와!"** commit 메시지를 잘 써 두면 나중에 `--grep`으로 바로 찾을 수 있다. → 메시지 규칙은 [[HOW-TO-USE]] 참고

## 연습 순서 (학습자료 실습 요약)
```bash
git init history_test && cd history_test
touch test.txt && git add test.txt && git commit -m "add test.txt"
echo "1" >> test.txt && git commit -a -m "edit 1"
echo "2" >> test.txt && git commit -a -m "edit 2"
git log                 # 전체
git log --oneline       # 한 줄로
git log -2 --oneline    # 최근 2개
git log -p -1           # 최근 1개의 변경 내용
git log -S "2"          # 내용 검색
git log --grep edit     # 메시지 검색
```

## 연결된 개념
- 선수 지식: [[03_Git-Workflow]]
- 다음에 볼 것: [[05_Remote-Repository]], [[06_Branch-and-Checkout]]
