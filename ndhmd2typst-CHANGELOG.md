# ndhmd2typst 변경 내역

## 0.1.25 (2026-12-30)
- ndhmd4tex 0.38.0~0.38.1 / ndhmd2html 0.17.0 의 조건·반복·태그 포함을 따른다. 변환 앞머리에서 `nd.prepare_flow` 와 `nd.expand_flow` 를 불러 `:::{for}` `:::{if}` `:::{ifnot}` 를 풀고(포함된 파일 본문에도 적용된다), `{{파일#태그}}` 는 `nd.resolve_includes` 가 그대로 처리한다. `--define 이름=값` 옵션을 추가했고 front matter 의 `define:` 도 읽는다. 이전에는 `{{파일#=변수}}` 가 든 원고가 오류로 멈추고 `:::{if}` 는 일반 환경으로 남았다.
- 확인: 태그 포함(문단·절), `define:` 에 따른 `if`, `--define` 덮어쓰기, `for k in 1..3` 의 목록, `for t in 파일` 의 태그 반복이 맞게 풀려 PDF 로 컴파일된다. 원고 속 `<!-- #이름 -->` 표지는 출력에 영향이 없다. 기존 샘플 4개의 `.typ` 이 ndhmd4tex 0.37.0 과 0.38.1 에서 같다.


## 0.1.24 (2026-12-28)
- `external` 블록과 `{{=변수}}` 를 푼다(ndhmd2html 과 같은 방식). 본문에 `nd.expand_external` 을 돌려 ndhmd4tex 의 규칙·캐시(`_external/`)를 그대로 쓴다. `--external` 옵션을 추가했다(없으면 캐시에 있는 결과만 쓰고, 실행이 필요하면 오류로 멈춘다). 이전에는 `external` 블록을 조용히 생략하고 `{{=n}}` 은 글자로 남았다. ndhmd4tex 0.37.0 의 변경(변수 `{{=이름}}`, `result=none`, `echo`, `prelude`, `deps`, 공백으로 이은 펜스 옵션)이 같이 따라온다.
- 결과의 쓰임: `text`/`markdown` 은 끼워 넣고, `math` 는 `\(…\)` 인라인 수식(`#m(…)`)으로, 그림은 PDF 를 그대로 `image()` 에 넣는다(Typst 가 PDF 를 읽으므로 HTML 처럼 PNG 를 따로 만들지 않는다). `tex` 결과는 raw LaTeX 라 생략한다.
- 확인: 변수(앞에서 쓴 것 포함), `math`, `text`, 그림(캡션·라벨·너비·상호참조) 시험 원고가 `--external` 로 컴파일되고 PDF 에 값 7, 수식, 글, 그림이 나온다. 캐시가 있으면 `--external` 없이도 같은 결과이며, 없는 채로 돌리면 도구 이름을 밝히며 멈춘다. 기존 샘플 4개의 `.typ` 이 ndhmd4tex 0.36.3 과 0.37.0 에서 같다. 옛 ndhmd4tex(변수 미지원)에서는 `{{=n}}` 을 포함 파일로 읽으려다 오류를 낸다(ndhmd4tex 0.37.0 이상 권장).


## 0.1.23 (2026-12-21)
- ndhmd4tex 0.36.0~0.36.1 / ndhmd2html 0.15.0 의 인라인 서식 변경을 따른다: `*강조*`, `**굵게**`, `~~취소~~`, `_산세_`, `^^방점^^` 같은 서식 규칙은 소스의 줄바꿈을 넘어 짝지어지지 않는다. 여는 표지와 닫는 표지가 다른 줄에 있으면 서식은 걸리지 않고 표지가 글자 그대로 남는다(전에는 두 줄에 걸쳐 `#emph[…]` 가 되었다). 문단과 리스트 항목의 줄을 이을 때 줄 경계 표지(`\x02`)를 두고, 서식 규칙을 돌릴 때만 그 앞에 개행을 넣어 `.` 이 걸리지 않게 한 뒤 원래의 공백 하나로 되돌린다. 수식·링크·코드 스팬은 예전처럼 줄을 넘을 수 있다.
- 확인: 줄을 넘는 `*…*` 는 글자로 남고 한 줄 안의 서식, 수식(줄을 넘는 `$a +\nb$`), 따옴표, 리스트 항목의 이어 쓴 줄, `* * *`, 방점, 산세가 정상이며, 기존 샘플 12개의 `.typ` 이 ndhmd4tex 0.35.2 와 0.36.1 에서 같다. 다만 `chap1` 은 원고에 `*The Art of Computer\nProgramming*` 처럼 줄을 넘는 강조가 있어 `#emph[…]` 이던 것이 `\*…\*` 로 바뀌었다(ndhmd4tex 의 tex 출력도 같다).

## 0.1.22 (2026-12-18)
- 목록의 기본 간격을 손봤다. 맨 바깥 목록(itemize, enumerate, description, `-`/`+`/`/` 목록)의 앞뒤에 `ndhmd-doc` 의 `list-gap`(기본 `0.4em`)만큼을 문단 간격에 더해 띄우고(합쳐서 약 10pt), 항목 사이는 행 간격(기준선 간격)의 `item-extra`(기본 `0.1`, 한글 문서에서 약 1.6pt)만큼 더 벌린다. 안쪽 목록은 앞뒤 간격 없이 그 항목에 붙는다. `list-gap: 0em`, `item-extra: 0` 이면 이전과 같다. 이미 `ndhmd.typ` 가 있는 원고 폴더에서는 변환기가 그것을 덮어쓰지 않으므로 지우고 다시 변환해야 새 기본값이 들어간다(또는 `_style.typ` 에서 값을 준다).
- 확인: 목록 시험 원고에서 본문→목록 20.7pt, 항목 사이 17.6pt(이전 15.9pt 안팎), 안쪽 목록은 간격이 더 붙지 않는 것을 쟀고, 기존 샘플 12개와 목록 시험 원고가 새 `ndhmd.typ` 로 컴파일된다.

## 0.1.21 (2026-12-17)
- ndhmd4tex 0.35.0~0.35.2 / ndhmd2html 0.14.x 의 목록 환경 변경을 따른다.
  - 자유 라벨: `:::{enumerate method=short}` 에서 `가나다. 항목`, `(가). 항목` 처럼 표준 머릿표가 아닌 "공백 없는 8자 이하 토큰 + 마침표" 도 라벨로 읽는다. Typst 에서는 `numbering: n => ([가나다.], [(가).]).at(n - 1)` 로 낸다. 환경 옵션 `period=false` 로 마침표를 뺀다(기본 `true`). 0.35.0 의 "닫는 괄호 앞 마침표를 뺀다" 규칙은 ndhmd4tex 에서 폐기됐다.
  - 항목 속 표·그림: 항목 뒤 빈 줄 다음에 들여쓰지 않은 표(파이프·grid)가 오면 직전 항목에 속하고 `#table` 로 나온다(환경 바로 안에서만). 항목·하위 목록 속 그림도 그대로 들어간다.
  - `method` 와 `period` 는 하위 목록이 물려받는다.
- 옛 ndhmd4tex(`_parse_labeled_list` 에 `free`/`lenient` 가 없는 판)와도 함께 쓸 수 있다. 그 판에서는 새 기능만 빠진다.
- 확인: 기존 샘플 12개의 `.typ` 이 ndhmd4tex 0.34.1 과 0.35.2 에서 같다. 시험 원고(자유 라벨 두 가지, `period=false`, 항목 속 표·그림·하위 목록, 기본 방식, ①②, itemize)의 PDF 를 확인했다. 0.20 시험 원고와 `description` 시험도 0.35.2 에서 컴파일된다.

## 0.1.20 (2026-12-16)
- ndhmd4tex 0.33.0~0.34.1 / ndhmd2html 0.13.x 의 `:::{enumerate}` / `:::{itemize}` 환경을 읽는다. 환경 **안에서만** 머릿표 `a.` `A.` `i.` `I.` `(1)` `1)` 와 한글 `가.` `ㄱ.` `①` `⑴` 를 목록으로 알아보며(환경 밖은 그대로 글), 첫 머릿표가 스타일과 시작 번호를 정한다(`opt=` > `{!옵션}` > 추정). Typst 에서는 `#enum(numbering: "a.", start: N, …)` 으로 나온다(`numbering` 패턴은 `a.` `(1)` `가.` `①` 등). 항목 사이의 빈 줄, 이어 쓴 줄, 항목 안의 둘째 문단, 하위 목록(들여쓰기)을 읽고, 둘째 문단이 있으면 `tight: false` 로 낸다. 환경 안이 목록 하나뿐이 아니면 일반 블록으로 낸다. 이전에는 "모르는 환경" 경고와 `env-enumerate` 자리표시 함수가 붙었다.
- `opt=` 는 단순한 라벨(`a.` `(a)` `I)` 등)만 해석하고 `\firmlist` 같은 LaTeX 명령은 무시한다. `raw=` 와 `method=short|enumitem` 의 LaTeX 쪽 차이는 Typst 에 없지만, ndhmd4tex 와 같게 `method=enum`(기본)에서는 ①/⑴ 를 목록으로 바꾸지 않고 경고하며, `method=short` 나 `enumitem` 일 때만 목록으로 만든다(`method=` 또는 mapping 의 `enum_method`).
- 확인: 기존 샘플 12개의 `.typ` 이 ndhmd4tex 0.32.1 과 0.34.1 에서 같다. 환경 시험 원고(`a.`, `(1)`, `가.`, 시작 번호, `1)`, ①, 하위 목록, 둘째 문단, 환경 밖 `a.`)의 PDF 를 확인했다.

## 0.1.19 (2026-12-16)
- 코드 블록(```` ``` ````, verbatim)의 위아래에 여분의 간격을 준다. 이전에는 본문과 같은 문단 간격이라 사용 설명서처럼 코드가 많은 문서에서 본문과 구별이 잘 안 됐다. `ndhmd-doc` 의 `code-gap`(기본 `1.2em`, 코드 글자 크기 기준으로 약 10pt)으로 조절하며 LaTeX 의 verbatim 만큼 넓지는 않다. `0em` 이면 이전과 같다. 문장 속 코드(`` `…` ``)는 영향이 없다.

## 0.1.18 (2026-12-16)
- ndhmd4tex 0.32.0/0.32.1 에 맞춰 `:::{description}` 을 다룬다. 안이 Pandoc 식 긴 설명(`용어` 다음 줄 `:   설명`, 4칸/탭 들여쓴 줄은 같은 항목의 다른 문단·리스트·수식)이면 `#terms(terms.item([용어], [설명]), …)` 로 낸다. 안이 예전 방식의 설명 리스트(`{용어} ::  설명`) 뿐이면 그 목록이 곧 환경이다(이전에는 "모르는 환경" 경고와 `env-description` 자리표시 함수가 붙었다). 긴 설명은 ndhmd4tex 0.32.0 이상이 있어야 읽고, 그보다 옛 판이면 경고한다. `opt=`/`raw=` 는 LaTeX 전용이라 쓰지 않는다.
- 0.31.1~0.31.4 에서 바뀐 것(RTL 이름 복원은 LaTeX 전용, 제목 줄이 빈 줄 없이도 독립 블록, `* * *` 같은 표지 사이가 공백뿐인 강조 제외)은 ndhmd4tex 의 함수를 불러 쓰므로 따로 고칠 것이 없었고, 기존 샘플 12개의 `.typ` 이 ndhmd4tex 0.31.0 과 0.32.1 에서 같은 것을 확인했다. 시험: 제목 바로 뒤에 이어 쓴 본문, `* * *` 가 `#asterism` 이 되는 것.

## 0.1.17 (2026-12-11)
- 딸린 CSL(`ndhmd-alpha.csl`, `ndhmd-numeric.csl`)을 찾는 자리: ndhmd4tex 의 공유 리소스 폴더들(`NDHMARKDOWN_RESOURCE_DIRECTORY`, `~/ndhmd4tex/resources`, 프로그램 폴더의 `resources/`, 하위 폴더까지 얕은 곳 먼저) → `ndhmd2typst.py` 옆의 `csl/`. 저장소에서는 `Resources/` 아래에 두는 것을 권한다.

## 0.1.16 (2026-12-11)
- 한국어 문헌 목록의 "와/과" 없애기: 한국어 문서(`lang: ko`)에서 `numeric`, `plain`, `unsrt` 같은 번호 방식이거나 `style:` 가 없으면 `ieee` 대신 딸린 `csl/ndhmd-numeric.csl` 을 쓴다. 저자를 `and`("와/과") 없이 쉼표로 나열하고, `저자. 제목. 출처 권(호):쪽, 연도.` 꼴로 영어 약어(vol, no, pp) 없이 쓴다. 인용은 `[1]`, 여러 개는 `[1, 2]`.
- 영어 문서의 `ieee` 는 그대로.

## 0.1.15 (2026-12-11)
- `.bib` 정리: Typst 의 BibLaTeX 읽개는 `@String` 으로 정의하지 않은 약어(`acknowledgement = ack-nhfb`), `@Preamble`, 괄호가 안 맞는 줄에서 파일 전체를 못 읽는다. 변환기가 `.bib` 를 직접 읽어(`@String` 풀기, `#` 이음, 월 약어, 자주 쓰는 TeX 명령 `\TeX`, `\emdash`, `\path|…|` 따위 바꾸기) 인용한 항목과 `crossref` 로 이어진 항목만 `ndhmd_refs.bib` 로 다시 써서 쓴다. 원래 `.bib` 는 그대로 둔다. 읽지 못하는 연도(`198?`)와 풀 수 없는 약어 필드는 버린다.
- 한글 항목(저자·제목에 한글)에는 `langid = {korean}`, 그 밖에는 `english` 를 붙인다.
- `bib()` 에서 `bibliography` 를 `context` 밖으로 꺼냈다(항목이 많은 문서에서 문헌 목록을 못 찾는 오류와 .bib 읽기 오류가 가려지던 문제).
- 시험: `bibliography-result/ko/`(`bibtest.md`, `sample.bib`, `texbook1.bib`). `texbook1.bib` 의 388개 항목을 모두 인용해도 컴파일된다.

## 0.1.14 (2026-12-11)
- 문헌: `bibliography:`(resource, style, title, print)와 `[@키]`, `[@t:키]`, `[@a:키]`, `[@y:키]`, `[@p:키]`, `{rawopt="[앞][뒤]"}` 를 Typst 의 `#bibliography`/`#cite` 로 옮긴다. `alpha` 스타일은 딸린 `csl/ndhmd-alpha.csl`, 나머지 BibTeX 스타일은 가까운 내장 CSL 로 옮긴다. `.bib` 에 없는 키는 경고. `thebibliography` 는 아직 미구현.
- `rawopt` 인용을 링크 참조보다 먼저 처리하도록 순서를 바로잡았다.
- 시험: `bibliography-result/`.

## 0.1.13 (2026-12-11)
- `page-style` 의 이름을 `"headings" | "plain"` 으로 바꿨다(`"hangul"` 은 없어짐). `chapters` 문서의 기본은 `"headings"`이고 `"plain"`(쪽 번호만)으로 되돌릴 수 있다. `"headings"` 의 모양은 `lang` 이 정한다: ko 는 oblivoir `hangul` 모양, en 은 LaTeX `headings`(홀수쪽 `1.1. SECTION TITLE`···쪽 번호, 짝수쪽 쪽 번호···`CHAPTER 1. CHAPTER TITLE`, 대문자·기울임, oneside 는 모든 쪽이 장 제목).
- 영어 장 문서의 plain 쪽 번호는 본문 글꼴(고딕 아님).
- 시험: `headings-result/`(ko/en × oneside/twoside).

## 0.1.12 (2026-12-11)
- 쪽 머리글 `page-style`: `"hangul"`(oblivoir 의 `hangul` 쪽 스타일)과 `"plain"`. 한글 `toplevel: chapter/part` 문서는 기본이 `hangul`, 그 밖은 `plain`. `hangul`: 홀수쪽(oneside 는 모든 쪽)은 오른쪽 끝에 [절 제목] + 쪽 번호, 짝수쪽은 왼쪽 끝에 쪽 번호 + [제 N 장 장 제목]. 선과 꼬리글은 없고, 장(부)·차례가 시작하는 쪽은 머리글 없이 꼬리글 가운데에 쪽 번호. 절 표지는 그 쪽에서 처음 시작하는 절, 없으면 앞의 가장 가까운 절(장이 바뀌면 비움).
- `classoption: twoside` 를 읽어 `_style.typ` 에 `twoside: true`. 양면에서는 장이 홀수쪽에서 시작하고(사이에 끼는 빈 쪽에는 머리글·꼬리글 없음), 제목 쪽 뒷면도 비워 1쪽이 오른쪽에 오게 한다.
- 시험: `headings-result/`.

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
