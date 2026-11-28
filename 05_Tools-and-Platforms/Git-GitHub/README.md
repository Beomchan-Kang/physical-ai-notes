# Git & GitHub

## 읽는 순서
| # | 노트 | 내용 |
|---|---|---|
| 0 | [00_Version-Control-Concepts.md](00_Version-Control-Concepts.md) | VCS란? Local, Centralized, Distributed 비교, CVS→SVN→Git 역사 |
| 1 | [01_Git-Basics.md](01_Git-Basics.md) | 설치(Ubuntu/Windows), git config(범위·CRLF·에디터), 저장소 만들기(init/clone), 기본 명령어 |
| 2 | [02_GitHub-Basics.md](02_GitHub-Basics.md) | GitHub vs GitLab, 가입, 2단계 인증, 토큰(PAT), 저장소 읽는 법, LFS, submodule |
| 3 | [03_Git-Workflow.md](03_Git-Workflow.md) | Snapshot 저장 방식, 3개 영역·파일 상태, add/commit/rm/mv, .gitignore, `git add *` 주의 |
| 4 | [04_Git-History.md](04_Git-History.md) | git log 옵션 (-N, --skip, -p, --oneline, --author, -S, --grep) |
| 5 | [05_Remote-Repository.md](05_Remote-Repository.md) | remote 관리, push/pull/fetch, Local→Remote, Remote→Local 실습 |
| 6 | [06_Branch-and-Checkout.md](06_Branch-and-Checkout.md) | checkout, HEAD, 브랜치 생성·이동·배포·삭제, 삭제 에러 2가지 |
| 7 | [07_Merge-and-Conflict.md](07_Merge-and-Conflict.md) | merge 4가지 경우(Merge Commit, Fast-forward), conflict 읽고 해결하기 |
| 8 | [08_Tag.md](08_Tag.md) | 태그 생성·배포·삭제, annotated tag, Isaac Lab 버전 고정 |
| 9 | [09_README-and-Markdown.md](09_README-and-Markdown.md) | 좋은 README 구성, Markdown 문법, 이미지 넣기 |
| 응용 | [90_Using-Robot-Repos.md](90_Using-Robot-Repos.md) | 오픈소스 로봇 모델(URDF/MJCF/USD)을 Isaac Sim/Lab에서 쓰기, MicroDuck 예제 |

## 학습자료 반영 현황
개인 학습자료(강의 PDF 시리즈)를 읽고 위 노트에 내 말로 정리해 넣는다. 원본 PDF는 저장소에 올리지 않는다(저작권).

| 자료 | 주제 | 반영한 노트 | 상태 |
|---|---|---|---|
| 01 | Version Control System | 00_Version-Control-Concepts | ✅ |
| 02 | GitHub 사용 | 02_GitHub-Basics (GitHub vs GitLab, 가입) | ✅ |
| 03 | 2단계 인증 설정 (SMS) | 02_GitHub-Basics (2FA) | ✅ |
| 04 | Git 설치 + 설정 | 01_Git-Basics (설치, git config) | ✅ |
| 05 | Git Repository | 01_Git-Basics (init/clone), 02_GitHub-Basics (토큰) | ✅ |
| 06 | Git의 버전 관리 | 03_Git-Workflow (Snapshot, 3영역) | ✅ |
| 07 | Git 기본 사용 | 03_Git-Workflow (add/commit/rm/mv/.gitignore) | ✅ |
| 08 | Git History | 04_Git-History | ✅ |
| 09 | Remote 저장소 | 05_Remote-Repository | ✅ |
| 10 | Checkout and Git Branch | 06_Branch-and-Checkout | ✅ |
| 11 | Merge and Conflict | 07_Merge-and-Conflict | ✅ |
| 12 | Tag | 08_Tag | ✅ |
| 13 | README | 09_README-and-Markdown | ✅ |

> 학습자료 01~13 반영 완료 (2026-11-29)
