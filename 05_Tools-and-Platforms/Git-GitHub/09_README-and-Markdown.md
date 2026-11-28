---
title: README와 Markdown
aliases: [README.md, 마크다운, Markdown 문법]
category: 05_Tools-and-Platforms
level: 입문
status: growing
source: [개인 학습자료 13. README]
updated: 2026-11-29
---

# README와 Markdown

## README란?
프로젝트에 대한 **설명, 사용 방법, 설치법, 라이선스** 등을 적는 파일이다.
**나 자신, 동료, 프로그램 사용자**를 위해 존재한다. GitHub는 저장소의 `README.md`를 첫 화면에 자동으로 보여준다.

> 💡 학습자료의 조언: README는 **포트폴리오**다. 프로젝트마다 무엇을, 왜, 어떻게 했는지 README에 잘 정리해 두면 그대로 내 이력이 된다.
> 이 노트 저장소의 [README.md](../../README.md)도 같은 역할을 한다.

### 좋은 README에 들어갈 것
| 항목 | 내용 |
|---|---|
| 제목·한 줄 소개 | 무엇을 하는 프로젝트인가 |
| 데모 | 스크린샷, GIF, 영상 (시뮬레이션 결과라면 특히 효과적) |
| 환경·설치 | OS, Isaac Sim/Lab 버전, `pip install ...` |
| 사용법 | 실행 명령 예시 |
| 구조 | 주요 폴더 설명 |
| 결과 | 학습 곡선, 성공률 등 |
| 라이선스·참고 | 사용한 오픈소스, 논문 |

### 수정은 GitHub에서 하면 편하다
저장소에서 `README.md`를 열고 연필(✏️ Edit) 아이콘을 누른다. **Preview** 탭으로 미리 보고 → **Commit changes**를 누르면 끝이다.
> 웹에서 수정했다면 내 컴퓨터에서 작업하기 전에 `git pull`을 해야 한다 → [[05_Remote-Repository]]

## Markdown 문법

| 요소 | 문법 | 결과 |
|---|---|---|
| 제목 (Headers) | `# 제목1` … `###### 제목6` | 크기별 제목 |
| 인용문 (BlockQuote) | `> 인용` | 들여쓴 인용 블록 |
| 번호 목록 | `1. 첫째` `2. 둘째` | 1. 2. … |
| 순서 없는 목록 | `- 항목` 또는 `* 항목` | • 항목 |
| 코드 (한 줄 안) | `` `git status` `` | `git status` |
| 코드 블록 | ```` ```python ```` … ```` ``` ```` | 언어별 색이 입혀진 코드 |
| 수평선 | `---` 또는 `***` | 가로줄 |
| 링크 | `[보이는 글자](https://주소)` | 클릭 가능한 링크 |
| 강조 | `**굵게**`, `*기울임*`, `~~취소선~~` | **굵게**, *기울임*, ~~취소선~~ |
| 이미지 | `![설명](이미지주소)` | 이미지 표시 |

### (보충) 자주 쓰는 GitHub Markdown 추가 문법
```markdown
| 열1 | 열2 |          ← 표
|---|---|
| 값 | 값 |

- [ ] 할 일          ← 체크리스트
- [x] 완료

<details><summary>펼치기</summary>
숨겨둔 내용
</details>
```
- 목록 안에 목록을 넣으려면 스페이스 2~4칸으로 들여쓴다.
- 줄바꿈이 안 되면 빈 줄을 하나 넣는다.

## README에 이미지 넣기

### 방법 1: GitHub Issues를 이용 (학습자료 방식)
1. 저장소의 **Issues → New issue**를 연다.
2. 본문 칸에 이미지를 **드래그해서 올린다** → `![image](https://github.com/user-attachments/...)` 형태의 주소가 자동으로 생긴다.
3. Issue는 **저장(Submit)하지 않고** 그 주소만 복사한다.
4. README에 붙여 넣는다.
- 장점: 저장소 용량이 늘지 않는다.

### 방법 2: 저장소에 이미지 폴더 두기 (보충)
```markdown
![Isaac Sim 보행 결과](images/walk_result.png)
```
- 장점: 이미지가 저장소와 함께 관리되고, GitHub 밖(Obsidian, MkDocs, PDF로 만든 책)에서도 그대로 보인다.
- **이 노트 저장소처럼 나중에 책이나 교육 자료로 바꿀 계획이라면 방법 2를 권장**한다. 큰 영상·GIF는 [[Git-LFS]]나 외부 링크를 쓴다.

## 연결된 개념
- 선수 지식: [[02_GitHub-Basics]]
- 이 저장소의 작성 규칙: [[HOW-TO-USE]]
- Markdown 공식 가이드: https://docs.github.com/ko/get-started/writing-on-github
