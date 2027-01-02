# 02. 표준 article 클래스

Overleaf example project를 바탕으로 한 영문·한글 문서.

## 테스트하는 것

- `setup: article.nmd`(영문), `setup: articlekotex.nmd`(한글)
- `preamble+:`로 패키지 덧붙이기
- 그림, grid 표, 목록, 수식, 상호 참조
- bibtex 문헌 인용

## 만들기

```
ndhmd4tex standardlatexarticle.md --pdflua
ndhmd4tex standardlatexarticle_ko.md --pdflua
```
