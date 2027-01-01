# 06. Typst 출력

`ndhmd2typst`로 Typst 문서를 만드는 예제. LaTeX으로도 컴파일할 수 있다.

## 테스트하는 것

| 파일 | 내용 |
|---|---|
| `ko-twoside.md` | 양면 책, 장·절, 차례 |
| `multicols.md` | 두 단·세 단 구간 |
| `lagerstroemia.md` | URL 그림, 그림 옆 글 흐름, 운문, 인용구, 참조식 링크 |
| `typst-raw.md` | `{=typst}` raw 블록과 인라인 |
| `bib/bibtest.md` | 여러 `.bib` 파일, 한국어 문헌 |
| `bib/cites-numeric.md`, `bib/cites-authoryear.md` | 인용 표기와 스타일 |

## 만들기

    ndhmd2typst multicols.md
    typst compile multicols.typ

`lagerstroemia.md`는 처음 한 번 `--fetch-images`로 URL 그림을 내려받아야 한다.
