# 이 저장소 사용법 (HOW-TO-USE)

## 1. 기본 원칙 4가지
1. **한 노트 = 한 개념.** `PD-control.md`, `Domain-Randomization.md`처럼 작게 쪼갠다.
2. **처음 보는 용어는 일단 `[[링크]]`부터.** 아직 없는 노트로 가는 링크 = 다음 공부 목록. (꼬리 물기)
3. **Glossary에는 한 문장 정의만.** 자세한 설명은 개념 노트로.
4. **급하면 Inbox에 던지고, 주 1회 정리.**

## 2. 새 키워드가 생겼을 때 (가장 자주 하는 일)

```
공부 중 모르는 단어 발견
   │
   ▼
① 00_Inbox/Keyword-Backlog.md 에 한 줄 추가   ← 날짜 | 키워드 | 출처 | 메모
   │      (정의 몰라도 OK, 흐름 끊지 않기)
   ▼  (주 1회)
② 99_Meta/Glossary.md 해당 카테고리에 한 줄 정의 추가 (상태 🌱)
   │
   ▼  (중요하면)
③ 99_Meta/Templates/Concept-Note.md 를 복사해서 알맞은 폴더에 개념 노트 생성 (상태 🌿)
   │
   ▼
④ Backlog에서 해당 줄 삭제 → commit & push
```

### Glossary 한 줄 형식
```markdown
| English Term (약어) | 한글 | 한 문장 정의. | [[Note-Name]] | 🌱 |
```
- 상태: 🌱 정의만 · 🌿 노트 작성 중 · 🌳 노트 완성
- 카테고리 안에서는 영문 알파벳 순

## 3. 노트 종류별 위치

| 이런 내용이면 | 여기에 |
|---|---|
| 이론·개념 | `01`~`04` 해당 폴더 |
| 툴 사용법 (버전 따라 바뀌는 것) | `05_Tools-and-Platforms/` |
| 응용 분야 사례 | `06_Applications/` |
| 논문 요약 | `07_Trends-and-Industry/Paper-Log/YYYY-MM_제목.md` |
| 뉴스·기업 동향 | `07_Trends-and-Industry/` |
| 내가 해 본 실습 | `08_Projects-and-Labs/YYYY-MM-DD_제목.md` |
| 아직 모르겠음 | `00_Inbox/` |

## 4. 파일 이름 규칙
- 영어, 단어 사이 하이픈: `Inverse-Kinematics.md`
- 순서가 중요한 시리즈는 번호: `01_Git-Basics.md`
- 날짜가 중요한 노트는 앞에 날짜: `2026-11_GR00T-N2.md`

## 5. 매일 / 매주 Git 작업
```bash
git pull                              # 시작 전: 최신 받기
# ... 노트 작성 ...
git add .
git commit -m "Add: Domain-Randomization 노트"
git push                              # 끝나고: 올리기
```
commit 메시지 머리말 예: `Add:` 새 노트 · `Update:` 내용 보강 · `Fix:` 오류 수정 · `Move:` 위치 변경
→ 자세한 내용: [05_Tools-and-Platforms/Git-GitHub/01_Git-Basics.md](05_Tools-and-Platforms/Git-GitHub/01_Git-Basics.md)

## 6. Claude에게 맡기기
새 세션에서 이 저장소를 열고 이렇게 요청하면 된다:
- "Backlog 정리해줘" → 정의 작성, Glossary 반영, Backlog 정리, commit
- "Glossary에 `Residual RL`, `Contact-rich manipulation` 추가해줘"
- "`Domain-Randomization` 개념 노트 템플릿대로 써줘"
- "이 논문 요약해서 Paper-Log에 넣어줘: <링크>"
- "Book-Outline 초안 만들어줘 (입문 강의 8주 분량)"

## 7. 나중에 교육·책으로 엮을 때
- `99_Meta/Book-Outline.md`에 **노트 링크로 목차만** 만든다 (노트는 옮기지 않음).
- 같은 노트로 "입문 강의용", "책용" 목차를 따로 만들 수 있다.
- 노트 frontmatter의 `level`(입문/중급/고급)로 난이도별 선별.
- MkDocs나 Quarto로 웹사이트·PDF 생성.
