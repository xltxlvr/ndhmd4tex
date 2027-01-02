# 13. 작은 책 만들기

신국판 단행본의 뼈대. 본문은 저작권 보호 기간이 끝난 단편 세 편의 첫머리(위키문헌)이다.

## 테스트하는 것

- `setup: [oblivoirbook.nmd, defaultnoto.nmd]`
- `{{chapters/파일.md}}`로 장별 원고 합치기
- 판형 지정, 속표지, 차례, 판권면
- `\frontmatter`, `\mainmatter`, `\backmatter`와 면주

## 만들기

```
ndhmd4tex book.md --latexmk=-lualatex
```

차례가 있으므로 두 번 이상 컴파일해야 한다. `--latexmk`는 알아서 처리한다.
