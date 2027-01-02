# 14. 시험지 만들기

문항, 정답, 해설을 `questions.md` 한 곳에 적고 문제지와 해설지를 따로 만든다.

## 테스트하는 것

- `{{questions.md#태그}}`: 태그로 문항, 정답, 해설 골라 넣기
- `:::{for n in 1..4}`로 문항 반복
- 전용 클래스 `quizmanager.cls`, `quizmanageranssheet.cls`: 2단 편집, 문항 번호, 선택지

## 만들기

```
ndhmd4tex exam.md --latexmk=-lualatex
ndhmd4tex solution.md --latexmk=-lualatex
```

## 교과서식 수식

우리나라 중·고등학교 교과서는 교육적인 이유로 문장 속(인라인) 수식도
디스플레이 수식 모양으로 조판하는 것이 관례이다. `koredumath` 스타일이
이것을 해 준다.

`koredumath`는 KTUG 사설 저장소에서 받을 수 있다.

```
tlmgr --repository https://mirror.ischo.org/KTUG/texlive/tlnet install koredumath
```

설치한 뒤 `exam.md`와 `solution.md`의 `preamble+:`에서 다음 줄의 주석(`%`)을 푼다.

```
% \usepackage{koredumath}
```

`koredumath`를 쓸 때 적분 기호는 `\int`가 아니라 `\dint`로 적는다.
`questions.md`는 `\dint`로 적혀 있고, 패키지를 불러오지 않으면
preamble의 `\providecommand\dint{\int}`에 따라 보통의 적분 기호가 된다.
