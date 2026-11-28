---
title: Tag
aliases: [태그, git tag, 버전 릴리스]
category: 05_Tools-and-Platforms
level: 입문
status: growing
source: [개인 학습자료 12. Tag]
updated: 2026-11-29
---

# Tag

## 한 줄 정의
**특정 commit에 붙이는 이름표**다. 주로 `v1.0.0`처럼 버전을 릴리스할 때 쓴다.
브랜치는 commit이 추가되면 따라 움직이지만, **태그는 처음 붙인 commit에 고정**된다.

```
C1 ── C2 ── C3 ── C4 ── C5   ← main
       ↑            ↑
     v1.0         v1.1
```

## 명령어

| 하고 싶은 것 | 명령 |
|---|---|
| 현재 commit(HEAD)에 태그 붙이기 | `git tag <태그이름>` |
| 특정 commit에 태그 붙이기 | `git tag <태그이름> <commit_id>` |
| 태그 목록 | `git tag` |
| 태그 상세 정보 (commit 내용 포함) | `git show <태그이름>` |
| Remote에 올리기 (배포) | `git push origin <태그이름>` |
| Local 태그 삭제 | `git tag --delete <태그이름>` (= `-d`) |
| Remote 태그 삭제 | `git push --delete origin <태그이름>` |

> ⚠️ `git push`만 해서는 **태그가 올라가지 않는다.** 태그는 따로 push해야 한다. 한꺼번에 올리려면 `git push origin --tags`(보충).

## 실습 흐름 (학습자료 요약)
```bash
git log --oneline                 # 태그 붙일 commit 확인
git tag v0.1 8f5527d              # 예전 commit에 태그
git tag v0.2                      # 현재 commit에 태그
git tag                           # v0.1, v0.2

# GitHub에 빈 저장소를 만들어 연결하고 push
git remote add origin https://github.com/<id>/log_repository.git
git push -u origin main
git push origin v0.1              # 태그 배포
# → GitHub 저장소 페이지의 'Tags'에서 확인

git show v0.1                     # 상세 정보
git tag --delete v0.2             # Local 삭제
git push --delete origin v0.1     # Remote 삭제
```

## (보충) 두 종류의 태그
| 종류 | 만드는 법 | 특징 |
|---|---|---|
| Lightweight | `git tag v1.0` | 이름표만 붙음 (학습자료 방식) |
| **Annotated** | `git tag -a v1.0 -m "첫 릴리스"` | 만든 사람, 날짜, 메시지가 함께 저장됨 → **정식 릴리스에 권장** |

## (보충) 태그와 GitHub Release
- GitHub의 **Releases**는 태그를 바탕으로 만든다. 릴리스 노트와 빌드 파일(zip, 바이너리)을 함께 올릴 수 있다.
- 저장소 오른쪽의 **Releases → Draft a new release**에서 태그를 고르거나 새로 만들어 작성한다.

## Physical AI 작업에서 태그가 중요한 이유
- **Isaac Lab과 Isaac Sim은 버전 짝을 맞춰야 한다.** 그래서 저장소를 쓸 때 태그로 버전을 고정한다.
  ```bash
  git clone https://github.com/isaac-sim/IsaacLab.git
  cd IsaacLab
  git tag                    # 사용 가능한 버전 목록
  git checkout v2.3.0        # 그 버전으로 이동 (detached HEAD, 사용만 할 땐 OK)
  ```
- 내 실험도 태그로 표시해 두면 나중에 재현하기 쉽다: `git tag -a exp-walk-v1 -m "평지 보행 성공, reward v2"`
- → [[06_Branch-and-Checkout]], [[90_Using-Robot-Repos]]

## 연결된 개념
- 선수 지식: [[04_Git-History]], [[05_Remote-Repository]]
- 다음에 볼 것: [[09_README-and-Markdown]]
