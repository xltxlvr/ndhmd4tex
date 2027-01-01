# 14. 시험지 만들기

문항, 정답, 해설을 `questions.md` 한 곳에 적고 문제지와 해설지를 따로 만든다.

## 테스트하는 것

- `{{questions.md#태그}}`: 태그로 문항, 정답, 해설 골라 넣기
- `:::{for n in 1..4}`로 문항 반복
- 전용 클래스 `quizmanager.cls`, `quizmanageranssheet.cls`: 2단 편집, 문항 번호, 선택지

## 만들기

    ndhmd4tex exam.md --latexmk=-lualatex
    ndhmd4tex solution.md --latexmk=-lualatex
