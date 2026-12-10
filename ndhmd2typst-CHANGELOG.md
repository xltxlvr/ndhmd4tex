# ndhmd2typst 변경 내역

## 0.1.11 (2026-12-10)
- `graphicspath:` 읽기(문자열 하나 또는 목록). 그림은 원고 폴더, 그다음 `graphicspath:` 의 폴더 차례로 찾고, 찾은 파일은 폴더 구조 그대로 출력 폴더로 함께 옮긴다. 원고 폴더 밖의 절대 경로는 Typst 가 읽지 못해 경고하고 건너뛴다.

## 0.1.10 (2026-12-10)
- `toplevel: chapter`/`part` 해석: 장·부 제목 모양, 장별 번호(그림·표·수식·정리 `1.1`), 제목 쪽, 차례 모양. `part` 에서는 `#`=부, `##`=장.

## 0.1.9 (2026-12-09)
- 각주 `{markonly}`/`{textonly}` 짝: `markonly` 자리에서 번호와 본문을 함께 내고 `textonly` 는 낼 것이 없다(중복 방지). ndhmd4tex 0.31.0 이상(설명 목록 용어 칸의 `{..}` 도 이 판이 받는다).

## 0.1.8 (2026-12-09)
- `dblfloat`: `{dblfloat}`, `:::{figure* …}`, `:::{table* …}` 를 2단 문서에서 두 단에 걸치는 float 로 옮긴다(`#dblfloat[…]`). ndhmd4tex 0.30.0 이상 필요. 1단 문서에서는 평범한 float.
- 시험: `dblfloat-result/`.

## 0.1.7 (2026-12-09)
- `:::{multicols raw="{N}"}` 로 문서 중간의 다단. 단 높이는 근사 균형(두 줄 안팎 차이), 위아래 12pt.

## 0.1.6 (2026-12-09)
- `classoption: twocolumn` 을 읽어 `_style.typ` 에 `column-count: 2` 를 적는다. 제목 블록은 두 단에 걸쳐 쪽 맨 위에. 단 간격 `column-gap`.
- `\AmS`, `\hologo{…}` 를 글자로 옮긴다.

## 0.1.5 (2026-12-07)
- 문서 언어 `lang: "ko" | "en"`: 요약/Abstract, 그림/Figure, 정리·증명, 차례, 날짜(`\today` 는 컴파일 때 계산), 캡션 구분이 따라 바뀜. 첫 `_style.typ` 의 `lang` 은 메타데이터 → `babel` 옵션 → 한글 비율 순으로 고른다.
- LaTeX article(영어)과 oblivoir(한국어)에 맞춘 제목 블록·abstract·장/절 제목 크기와 간격, 줄 간격(ko 1.33), 들여쓰기(ko 1.5em), 번호와 제목 사이 1em. 제목 크기가 Typst 기본 1.4배에 곱해지던 오류 수정.
- `first-indent`(제목 뒤 첫 문단 들여쓰기, 기본 없음), 여백 기본값 1in, 그림·표 위아래 간격 `float-gap`, 차례 들여쓰기.
- `--init-setup`: 내장 `ndhmd.typ` 를 현재 폴더에 꺼냄. 원고 폴더 → 작업 폴더 → 내장본 순으로 `ndhmd.typ` 를 찾는다.
- `\verb|…|`, TeX 식 따옴표 ``…'' 지원. 문헌 인용·`bibliography:` 는 미구현임을 출력 끝에 주석으로 남김.

## 0.1.4
- `{=typst}` raw 펜스/스팬(블록과 인라인)을 그대로 통과. 다른 `{=포맷}` 은 버림. ndhmd4tex 0.29.1 이상 필요.

## 0.1.3
- 인용문 좌우 여백 2.5em(LaTeX quote). 제목·그림·표 뒤 들여쓰기 처리(`#parindent;`).

## 0.1.2
- 그림(`figure`, 대체텍스트·캡션·라벨·크기), `wrap` 그림(wrap-it), 링크와 참조 링크, `--fetch-images`.

## 0.1.1
- 조사 처리(`\는` 등), 음절 단위 줄바꿈, 하이픈 처리, 줄 간격 1.3.

## 0.1.0
- 시제품: ndhmd 방언 Markdown 을 Typst 로 번역(`ndhmd.typ` + `<원고>_style.typ` 구조, mitex 수식).
