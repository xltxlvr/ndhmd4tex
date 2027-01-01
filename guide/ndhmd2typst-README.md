# ndhmd2typst 0.1.30 (시제품)

ndhmd 원고를 Typst 로 바꾼다. `ndhmd2typst.py` 와 `ndhmd.typ` 를 `ndhmd4tex.py` 가 있는 폴더(저장소의 `script/`)에 둔다.

## 실행

    pip install pyyaml typst
    python ndhmd2typst.py 원고.md           # 원고.typ
    python ndhmd2typst.py 원고.md --pdf     # PDF 까지
    python ndhmd2typst.py 원고.md --fetch-images --pdf   # URL 그림을 _images/ 에 받아서

처음 컴파일할 때 Typst 가 mitex 0.2.7 패키지를 내려받으므로 인터넷 연결이 필요하다.
`setup:` 파일을 못 찾으면 `NDHMARKDOWN_RESOURCE_DIRECTORY` 를 확인한다.

## 만들어지는 파일

| 파일 | 내용 | 덮어쓰기 |
|---|---|---|
| `원고.typ` | 본문 | 매번 |
| `ndhmd.typ` | 기본 함수 정의 | 변환기가 놓은 그대로면 매번 새 판으로 바꾼다. 직접 고친 것은 그대로 둔다 |
| `원고_style.typ` | 사용자 꾸밈 | 처음 한 번만 만듦 |

## 꾸미기 (`원고_style.typ`)

    #import "ndhmd.typ": *

    #let dotemph(body) = underline(body)        // 같은 이름을 다시 정의
    #let style(body) = {
      show: ndhmd-doc.with(paper: "a5", size: 9.5pt, linestretch: 1.3)
      show heading.where(level: 1): set text(1.3em)
      body
    }

여러 원고가 함께 쓰려면 `--style mybook.typ` 또는 front matter 의

    mappingrule+: |
      typst:
        style: mybook.typ
        macros: {MiniPostIt: minipostit}      # \MiniPostIt -> #minipostit
        environments: {postit: postit}        # :::{postit} -> #postit[...]

## raw Typst (`{=typst}`)

`ndhmd4tex.py` 0.29.1 이상이 필요하다.

    ```{=typst}
    #set text(fill: navy)
    ```

    문장 안에서는 `#h(2em)`{=typst} 처럼 쓴다.

- `{=typst}` 는 Typst 출력에만 그대로 들어가고, `ndhmd4tex` 는 통째로 버린다.
- `{=latex}` `{=tex}` `{=raw}` `{=html}` 은 Typst 출력에서 경고 없이 버린다.
- `=` 이 없는 ```` ```typst ```` 는 지금까지처럼 코드를 보여 주는 블록이다.
- 환경(`:::`)이나 인용 안의 `#set` `#let` 은 그 블록 안에서만 유효하다(Typst 의 범위 규칙).
- `#set` `#let` 만 담은 블록은 앞뒤 문단의 들여쓰기에 관여하지 않는다.

## 되는 것

제목·저자·날짜, 목차·그림 차례, 헤딩, 문단과 `||`, 인라인 서식·방점, 각주, 색인(`!` `@` 포함),
상호참조(`[#..]` `[page:..]` `[E:..]` 등)와 조사, 그림(참조식 `![][이름]`, URL, `width=` `height=` `wrap`), 링크(참조식 포함), 운문, pipe/grid 표, 목록, 인용문, 코드, 수식(mitex),
정리류·abstract·boxedt 환경, 설명 리스트와 긴 설명(`:::{description}`), 머릿표 목록(`:::{enumerate}`, `:::{itemize}`), `{{포함}}`,
`external` 블록과 `{{=변수}}`(아래 "external"), 문헌 인용과 목록(`.bib` 파일을 `bibliography:` 로 지정하고 `[@키]` 로 인용하는 방식, 아래 "문헌 목록과 인용").

### ndhmd.typ 의 갱신 (0.1.28)

변환기가 놓는 `ndhmd.typ` 끝에는 `// @ndhmd2typst-managed sha256=…` 표식이 붙는다. 변환할 때 이 표식이 내용과 맞으면(고치지 않은 사본) 새 판으로 바꾸고, 내용을 고쳤거나 표식이 없으면(`--init-setup` 으로 꺼낸 것, 예전 사본) 사용자 파일로 보아 그대로 둔다. 표식 없는 파일의 판(`ndhmd-typ-version`)이 내장본과 다르면 알림을 낸다. 낡은 사본을 새로 받으려면 그 파일을 지우고 다시 변환한다.

## 표 모양 (0.1.30)

표 속성 `{style=modern+azure}` 이나 mapping 의 `tablestyle:` 로 모양을 고른다(ndhmd4tex 0.40.0 과 같은 규칙: 표 속성이 mapping 보다 앞선다). 변환기는 `#ndhmd-table(style: "modern", color: "azure", header: 1, rows: 5, …)` 로 내고 그리는 일은 `ndhmd.typ` 가 한다.

| 모양 | 그림 |
|---|---|
| `booktabs`(기본) | 위·아래 굵은 선과 머리글 아래 가는 선(LaTeX 의 `\toprule` 류) |
| `plain` | 모든 가로·세로선 |
| `modern` | 머리글 색 바탕에 흰 글씨, 본문 줄무늬. `modern+색` 으로 ninecolors 색을 고른다(기본 cyan) |

색은 ninecolors 의 이름만 받고 대략값이다(LaTeX 쪽 색과 똑같지는 않다). 모르는 모양이나 색은 경고하고 booktabs/cyan 으로 처리한다. 예전에는 표에 Typst 기본 모양(모든 선)이 나갔으므로 **기본 모양이 바뀐다.** 옛 모양을 원하면 `tablestyle: plain`. 새 `ndhmd.typ` 가 필요하다(옛것이 작업 폴더에 남아 있으면 표가 컴파일되지 않는다. 변환기가 놓은 사본은 자동으로 갱신된다).

## 환경 속성 넘기기 (0.1.27)

`:::{환경 title="…" author="…" price=1200}` 의 속성을 모두 그 환경의 Typst 함수에 이름 붙은 인자로 넘긴다. `title` 은 종전처럼 내용(`title: [..]`)이고 나머지는 문자열이다(`author: "…", price: "1200"`). 그래서 `_style.typ` 에서 `#let env-book(title: none, author: none, price: none, body) = …` 처럼 정의하면 속성이 그대로 들어오고 우회 블록이 필요 없다. LaTeX 쪽은 템플릿, HTML 은 `data-*` 로 받는 것과 같은 뜻이다. 조판 전용 속성(`raw` `place` `align` `widest` `label` `caption` `dblfloat`)은 넘기지 않는다. 속성 이름은 Typst 식별자여야 한다. 인자를 받지 않는 함수에 넘기면 Typst 가 "unexpected argument" 로 알려 주므로 정의에 `..extra` 를 두면 된다. 내장 환경(`env-quote` 등)은 새 ndhmd.typ 에서 `..extra` 를 받는다. 작업 폴더에 예전 ndhmd.typ 가 남아 있으면 내장 환경에는 속성을 넘기지 않고 경고한다(파일을 지우고 다시 변환).

## 조건·반복·태그 포함 (0.1.25)

ndhmd4tex 0.38.0 의 `:::{if 이름=값}`, `:::{ifnot …}`, `:::{for 변수 in 값목록}`, `{{파일#태그}}`(파일의 일부만 포함)를 ndhmd4tex·ndhmd2html 과 같은 규칙으로 푼다. 값은 front matter 의 `define:` 이나 `--define 이름=값` 으로 주고(여러 번 가능, 명령줄이 우선) `{{=이름}}` 으로도 쓴다. 태그 목록을 보거나 표지를 다는 `--list-tags` `--autotag` 는 ndhmd4tex 쪽 도구다. 옆의 ndhmd4tex 가 0.38.0 보다 옛 판이면 `:::{for}`/`:::{if}` 를 풀지 못하고 경고한다.

표 파일 반복(ndhmd4tex 0.39.0 이상): `:::{for s in 명단.xlsx}`(`명단.xlsx!시트`, `.csv`, `.tsv` 도 된다)는 첫 행을 머리글로 삼아 행마다 본문을 되풀이하고, `{{=s.이름}}` 처럼 열 값을, `{{=s.#}}` 로 행 번호를 쓴다. `where 학년=1` 로 행을 거를 수 있고 반복 안에서 `:::{if s.학년=2}` 도 쓴다. 풀이는 ndhmd4tex 가 하므로 ndhmd2typst 가 따로 하는 일은 없다. xlsx 는 openpyxl 이 있어야 한다.

## external (0.1.24)

mapping 의 `external:` 에 등록한 도구를 부르는 ```` ```external ```` 블록을 ndhmd4tex·ndhmd2html 과 같은 규칙과 같은 캐시(`_external/`)로 푼다. 실행하려면 `--external` 을 준다(결과가 캐시에 이미 있으면 없어도 된다).

- 글 결과(`text` `markdown`)는 그 자리에 끼워지고, `math` 는 인라인 수식으로 나온다. `tex` 결과는 raw LaTeX 라 생략한다.
- 그림 결과는 PDF 를 그대로 `image()` 로 넣는다(Typst 가 PDF 를 직접 읽는다). 캡션·라벨·`width=`·상호참조는 일반 그림과 같다.
- ndhmd4tex 0.37.0 의 `{{=이름}}` 변수, `result=none`, `echo`, `prelude`, `deps` 도 같게 따른다. 변수는 값을 내는 블록이 글보다 뒤에 있어도 된다.
- 옆의 ndhmd4tex 가 external 을 모르는 옛 판이면 블록을 풀지 못하고 경고만 한다.

## 아직 안 되는 것

- 원고 안에 손으로 적는 문헌 목록(`:::{thebibliography}` 의 `\bibitem`). 항목을 `.bib` 파일로 옮기면 `bibliography:` 로 쓸 수 있다.
- raw LaTeX (TikZ, tabular/tblr, `{{tex:..}}`), `showexam`, Beamer, RTL 설정
- PDF↔원고 찾기(`--syncinfo`)
- `align` 의 행별 번호와 둘째 이후 라벨
- `preamble:` `class:` `classoption:` 의 LaTeX 설정 (용지는 `원고_style.typ` 에서)
- mitex 가 모르는 수식 명령은 컴파일 전체를 멈춘다

## 알아 둘 점

- 한글은 음절 사이에서 줄을 바꾸고, 라틴 문자 구간은 영어 규칙으로 분철한다. 다른 구미어가
  본문인 문서는 `원고_style.typ` 에서 조정이 필요하다.
- 행간은 `linestretch: 1.3` (10pt 에서 기준선 간격 15.6pt).
- 조사는 `\은` `\는` 처럼 적은 것만 골라 준다. LaTeX 의 `ksjosaref` 처럼 글자로 적은 조사를
  바꾸지는 않는다.
- 코드 블록 위아래에는 `code-gap:`(기본 `1.2em`)만큼 간격을 더 둔다. `원고_style.typ` 의 `ndhmd-doc` 에서 바꾸고, `0em` 이면 본문 문단 간격과 같다.
- 인라인 서식(`*` `**` `~~` `_` `^^`)은 소스의 줄바꿈을 넘어 짝지어지지 않는다(ndhmd4tex 0.36.0 과 같다). 여는 표지와 닫는 표지가 다른 줄에 있으면 서식이 걸리지 않고 표지가 글자 그대로 남는다. 수식(`$…$`), 링크, 코드 스팬은 예전처럼 줄을 넘을 수 있다. 서식을 한 줄로 합치거나 줄을 다시 나눈다. ndhmd4tex 의 `--lint` 가 이런 곳을 경고한다.
- 목록(`itemize`, `enumerate`, `description`, 그리고 `-`/`+`/`/` 로 쓴 목록)은 맨 바깥 목록의 앞뒤에 `list-gap:`(기본 `0.4em`)만큼 문단 간격에 더해 띄우고(합쳐서 약 10pt), 항목 사이는 행 간격(기준선 간격)의 `item-extra:`(기본 `0.1`, 약 1.6pt)만큼 더 벌린다. 안쪽 목록은 앞뒤 간격 없이 항목에 붙는다. 둘 다 `원고_style.typ` 의 `ndhmd-doc` 에서 바꾸고, `list-gap: 0em`, `item-extra: 0` 이면 이전과 같다.
- 제목·인용·운문·수식 블록 뒤에 빈 줄을 두고 시작하는 문단은 들여 쓴다(`#parindent`).
- 인용문은 좌우 2.5em 을 들인다. `원고_style.typ` 의 `ndhmd-doc` 에 `quote-margin:` 으로 바꾼다.
- `wrap` 은 `wrap-it` 패키지를 쓴다. 그림 줄에 이어 쓴 **한 문단**만 둘러싸고, 그 문단은 들여 쓰지 않는다.
  `wrapspec` 은 `l`/`r` 만 옮긴다.
- URL 그림 캐시(`_images/`)는 ndhmd4tex 와 같다. 한 번 받아 둔 것은 옵션 없이도 쓴다.
- `\<4...>` 를 『 』 로 옮긴 것은 임시 대응이다(`vqt` 함수에서 바꾼다).

## 문서 언어와 간격, 2단, multicols, dblfloat, 각주 짝, toplevel (0.1.10)

- `원고_style.typ` 의 `ndhmd-doc.with(lang: "ko" | "en")` 한 줄로 요약/Abstract, 그림/Figure, 표/Table, 정리/Theorem, 증명/Proof, 차례/Contents, 캡션 구분(`. ` / `: `), 날짜 표기(`2026년 12월 7일` / `December 7, 2026`)가 함께 바뀐다. 컴파일 뒤에 이 값만 고쳐도 된다.
- 낱말 하나만 바꾸려면 `labels: (abstract: [초록], figure: [Fig.])`.
- 처음 `_style.typ` 을 만들 때의 `lang` 은 메타데이터 `lang:`, 없으면 preamble 의 `\usepackage[english]{babel}`, 그것도 없으면 한글 글자의 비율로 고른다. 영어면 `linestretch: 1.0` 으로 시작한다.
- `\today` 는 변환할 때가 아니라 컴파일할 때의 날짜로 찍힌다(`lang` 을 따른다).
- 제목 블록, abstract, 제목(section 계열)의 크기와 간격은 LaTeX article 클래스에 맞춘 값이다(10pt 기준). `heading-sizes`, `heading-above`, `heading-below`, `heading-gap`(번호와 제목 사이, 기본 1em)으로 바꾼다.
- `\verb|…|` 는 raw 로, TeX 식 따옴표 ``…'' 는 “…” 로 옮긴다.
- `first-indent:` (`true`/`false`/`auto`) 는 제목·인용·수식 뒤의 첫 문단을 들여쓸지 정한다. `auto` 는 `lang` 을 따라 ko 는 `true`, en 은 `false`(LaTeX article 처럼 이어지는 문단만 들여씀). 처음 만드는 `_style.typ` 에 `lang` 과 함께 적힌다.
- 문헌 목록은 `.bib` 파일 방식(아래 "문헌 목록과 인용")만 된다. 원고에 직접 적는 `thebibliography` 목록은 아직 안 되고, 출력 `.typ` 끝에 그 사실을 주석으로 남긴다.
- `--init-setup`: 내장 `ndhmd.typ` 를 현재 폴더에 꺼내고 끝낸다(이미 있으면 덮어쓰지 않고 오류). 변환할 때는 원고 폴더 → 작업 폴더 → 내장본 순서로 `ndhmd.typ` 를 찾아 쓰므로, 꺼낸 것을 고치면 그대로 반영되고 변환기가 덮어쓰지 않는다.
- 한국어(`lang: "ko"`)의 기본 모양은 oblivoir(article 꼴)에 맞췄다: 제목 14.4pt, 저자·날짜 11pt, 장·절 제목 12pt/11pt 굵게(번호와 제목 사이 1em), 들여쓰기 1.5em, 제목 뒤 첫 문단은 들여쓰지 않음, 줄 간격 `linestretch: 1.33`(기준선 간격 약 15.9pt), 차례의 들여쓰기. 영어는 LaTeX article 값이다. 여백의 기본값은 모든 언어에서 `1in`.
- 따로 정할 수 있는 값: `margin`, `indent`, `first-indent`, `heading-sizes`, `heading-above`, `heading-below`, `heading-gap`.
- 그림·표(float) 위아래 간격 `float-gap`(기본 1.2em ≈ LaTeX 의 \intextsep 12pt, 문단 간격에 \medskipamount 를 더한 값).
- 2단 조판: `classoption: twocolumn` 이면 `_style.typ` 에 `column-count: 2` 가 적히고, 제목 블록은 두 단에 걸쳐 맨 위에 놓인다(단 간격 `column-gap`, 기본 1em). `\AmS`, `\hologo{plainTeX}` 도 글자로 옮긴다.
- 문서 중간의 다단: `:::{multicols raw="{2}"}` … `:::` (ndhmd4tex 의 `\begin{multicols}{2}` 와 같은 원고). Typst 의 columns 는 단 높이의 균형을 맞추지 않으므로 한 단 폭으로 잰 높이를 단 수로 나누고 두 줄 여유를 더해 높이로 준다(단 길이가 두 줄 안팎 다를 수 있다). 위아래 간격은 `\multicolsep` 처럼 12pt.
- `dblfloat`(LaTeX 의 `figure*`, `table*`): 그림 `![설명](그림){dblfloat}`, 환경 `:::{figure dblfloat …}` 또는 `:::{figure* …}`, 표 `:::{table* …}`. 2단 문서에서는 두 단에 걸쳐 쪽 위에 띄우고(`#dblfloat[…]`), 1단 문서에서는 평범한 float 로 둔다. `dblfloat` 키를 읽으려면 ndhmd4tex 0.30.0 이상이 필요하다(이전 판은 이 키를 무시한다). wrap 그림이나 대체텍스트·캡션이 없는 그림·표에는 쓰이지 않고 경고한다.
- 아직 없음: 단 사이 세로선(`\columnseprule`).
- 변경 내역은 `CHANGELOG.md`.
- 각주 `{markonly}` / `{textonly}`(ndhmd4tex 0.31.0 이상): LaTeX 의 `\footnotemark`/`\footnotetext` 짝이다. Typst 의 footnote 는 설명 목록의 용어 칸 같은 곳에서도 본문이 살아 있으므로, `markonly` 자리에서 번호와 본문을 함께 내고 `textonly` 는 아무것도 내지 않는다(각주가 두 번 나오지 않는다). `{textonly, opt=1}` 처럼 옵션이 붙어도 같다.
- `toplevel: chapter`(report/book 꼴): `#` 이 장이 된다. `_style.typ` 에 `chapters: true` 가 적히고, 장 제목은 새 쪽에서 "제 N 장"/"Chapter N"(`\huge`) 줄과 제목(`\Huge`)으로 나온다(위 50pt, 아래 40pt). 절 이하는 한 단계씩 내려 article 의 장·절 값으로 조판한다. 그림·표·수식·정리 번호는 `1.1` 처럼 장 번호가 앞에 붙고 장마다 0 으로 돌아간다. `\maketitle` 은 제목 쪽을 따로 만들고 다음 쪽을 1쪽으로 센다. 차례는 장을 굵게, 절을 1.5em 안쪽으로 둔다.
- `toplevel: part`: `#` 이 부(`제 I 부`/`Part I`, 쪽 가운데)가 되고 `##` 이 장이다. 부는 차례에 오르지만 장 번호를 세지 않는다.
- 장·부 제목의 크기와 간격은 `ndhmd.typ` 의 `ndhmd-doc`(show heading) 안에 직접 적혀 있다. 고치려면 `--init-setup` 으로 꺼낸 `ndhmd.typ` 를 손본다.

## 설명 리스트와 긴 설명 `description` (0.1.18)
- `{용어} ::  설명` 은 Typst 의 `/ 용어: 설명` 이 된다. `:::{description}` 안이 이 목록 하나뿐이면 그 목록이 곧 환경이다.
- `:::{description}` 안에서 Pandoc 식 정의 목록을 쓰면(`용어` 다음 줄 `:   설명`, 4칸 또는 탭으로 들여쓴 줄은 같은 항목의 다른 문단·리스트·수식) `#terms(terms.item([용어], [설명]), …)` 로 나온다. 환경 밖에서는 인식하지 않는다(ndhmd4tex 와 같다). ndhmd4tex 0.32.0 이상이 필요하고, 옛 판이면 경고한다.
- 용어 모양(굵게, 내어쓰기 간격)은 Typst 기본이다. 바꾸려면 `원고_style.typ` 의 `style` 안, `body` 앞에 `set terms(hanging-indent: 3em)` 처럼 쓴다.
- `opt=`, `raw=` 는 LaTeX 의 `\begin{description}[…]` 용이라 Typst 출력에서는 쓰지 않는다.

## 머릿표 목록 `enumerate` / `itemize` 환경 (0.1.20, 0.1.21)
- `:::{enumerate}` 안에서만 머릿표 `a.` `A.` `i.` `I.` `(1)` `1)` 와 한글 `가.` `ㄱ.` `①` `⑴` 를 목록으로 읽는다(환경 밖의 `a.` 줄은 그냥 글이다). 첫 머릿표가 스타일과 시작 번호를 정하고(`C.` 로 시작하면 3부터), 이어지는 항목은 앞 머릿표의 다음 값이어야 한다. 오인되면 `{B}. Russell` 처럼 첫 글자를 중괄호로 감싼다.
- Typst 에서는 `#enum(numbering: "a.", start: 3, …)` 로 나온다. 항목 안의 둘째 문단과 들여쓴 하위 목록(하위 라벨 목록은 첫 값이 1일 때만)도 읽는다. `:::{itemize}` 도 같은 방식으로 `#list(…)`.
- `opt=`(또는 첫 항목 앞 `{!옵션}`)는 `a.`, `(a)`, `I)` 처럼 단순한 라벨만 해석한다. `raw=` 와 LaTeX 명령은 무시한다.
- ①/⑴ 는 ndhmd4tex 와 같게 `method=short` 나 `method=enumitem`(또는 mapping 의 `enum_method`)일 때만 목록이 되고, 기본(`enum`)에서는 목록으로 바꾸지 않고 경고한다.
- 자유 라벨(0.1.21, ndhmd4tex 0.35.0 이상): `method=short` 에서는 표준 머릿표가 아니어도 "공백 없는 8자 이하 토큰 + 마침표 + 공백 + 본문" 이 라벨이다(`가나다. 항목`, `(가). 항목`). 항목마다 라벨이 다르므로 `#enum(numbering: n => ([가나다.], [(가).]).at(n - 1), …)` 로 낸다. 마침표를 빼려면 환경 옵션 `period=false`(기본 `true`). 줄바꿈은 들여써서 잇고, 라벨로 오인되면 `{합니다}. …` 처럼 첫 글자를 중괄호로 감싼다. 하위 목록은 표준 머릿표 `1`이거나 자유 라벨이 두 줄 이상 연달을 때만 시작한다.
- 항목 속 표·그림(0.1.21, ndhmd4tex 0.35.2 이상): 항목 뒤 빈 줄 다음에 들여쓰지 않은 표(파이프·grid)가 와도 직전 항목에 속한다(환경 바로 안에서만). 항목·하위 목록 속 그림(`![]()`)도 그대로 들어간다.
- ndhmd4tex 0.33.0 이상이 필요하다(0.34.1 에서 `method` 값이 `enum`/`short`/`enumitem` 으로 정리됐고 0.35.x 에서 자유 라벨과 항목 속 표가 더해졌다). 옛 판이면 그 기능만 빠지고(자유 라벨은 글자로 남는다) 나머지는 같다. 0.33.0 보다 옛 판이면 이 환경은 일반 블록으로 처리된다.

## 그림 폴더 `graphicspath:` (0.1.11)
- 머리말의 `graphicspath: ["./", "figures/"]`(문자열 하나도 가능)를 읽는다. 그림 경로는 원고 폴더 → `graphicspath:` 의 폴더 순으로 찾고, 확장자를 생략하면 png, jpg, jpeg, svg, pdf 순으로 붙여 본다.
- 찾은 그림은 폴더 구조 그대로 출력 폴더에 복사된다(`figures/a.png` → `<출력>/figures/a.png`).
- 원고 폴더 밖을 가리키는 절대 경로는 Typst 가 프로젝트 바깥 파일을 읽지 못하므로 경고하고 건너뛴다.

## 쪽 머리글 `page-style` (0.1.13)
- `_style.typ` 의 `page-style: "headings" | "plain"`. `toplevel: chapter/part` 문서의 기본은 `"headings"`, article 은 `"plain"`(쪽 번호만 꼬리글 가운데). 새로 만드는 장 문서의 `_style.typ` 에는 `"plain"` 으로 되돌리는 주석 줄이 들어간다.
- `"headings"` 의 모양은 `lang` 에 따른다.
  - ko: oblivoir 의 `hangul` 쪽 스타일. 홀수쪽(oneside 는 모든 쪽)은 오른쪽 끝에 절 제목(번호 없이, 본문의 0.9배)과 쪽 번호(고딕, 2em 칸), 짝수쪽은 왼쪽 끝에 쪽 번호와 "제 N 장 장 제목". 머리글 선과 꼬리글은 없다.
  - en: LaTeX 의 `headings`. 홀수쪽은 왼쪽에 `1.1. SECTION TITLE`, 오른쪽 끝에 쪽 번호. 짝수쪽은 왼쪽 끝에 쪽 번호, 오른쪽에 `CHAPTER 1. CHAPTER TITLE`(대문자, 기울임). oneside 는 모든 쪽이 `CHAPTER 1. CHAPTER TITLE`···쪽 번호.
- 장·부·차례가 시작하는 쪽은 머리글 없이 꼬리글 가운데에 쪽 번호가 놓인다. 번호 없는 장(차례 등)의 표지는 제목만(en 은 대문자).
- 절 표지는 그 쪽에서 처음 시작하는 절, 없으면 앞에서 가장 가까운 절이다. 장이 시작한 뒤 첫 절 앞의 쪽은 절 표지가 비어 쪽 번호만 나온다.
- `classoption: twoside` 이면 `twoside: true` 가 적힌다. 양면에서는 홀짝 쪽의 머리글이 서로 다르고, 장·부는 홀수쪽에서 시작하며, 그러려고 끼는 빈 쪽에는 머리글과 꼬리글이 없다. 제목 쪽(`\maketitle`) 뒷면도 비워서 1쪽이 오른쪽에 오게 한다.
- ko 의 쪽 번호 글꼴은 `pagenum-font`(기본 New Computer Modern Sans → Noto Sans CJK KR). 머리글 위치와 크기는 Typst 기본(`header-ascent`)이고 oblivoir 와 LaTeX 결과에 수치로 맞추지 않았다.

## 문헌 목록과 인용 (0.1.14)
- 머리말의 `bibliography:`(`resource:` 의 `.bib` 파일들, `style:`, `title:`, `print:`)를 읽어 Typst 의 `#bibliography` 로 옮긴다. 목록은 문서 끝에, 인용이 하나라도 있을 때만 나온다. `.bib` 는 출력 폴더로 함께 복사된다. 제목은 article 이면 References, 장 문서이면 Bibliography(한글은 참고 문헌), `title:` 로 바꾼다.
- 인용: `[@키]` → `#cite(<키>)`. `[@키1,키2]` 는 키마다 cite 를 이어 놓는다. `[@t:키]` → 문장 속(`form: "prose"`), `[@a:키]` 저자(`"author"`), `[@y:키]` 연도(`"year"`), `[@p:키]` 괄호(보통 인용). `{rawopt="[앞][뒤]"}` 의 뒷말은 `supplement` 로 옮기고 앞말은 Typst 의 cite 에 자리가 없어 경고하고 뺀다. `.bib` 에 없는 키는 경고하고 `[키?]` 로 둔다. `bibliography:` 가 없으면 인용은 글자 그대로 남는다.
- 스타일: BibTeX/biblatex 스타일 이름을 Typst 의 CSL 로 옮긴다. `alpha`(`alphabetic`)는 변환기에 딸린 `csl/ndhmd-alpha.csl`([Gre93] 라벨, BibTeX alpha 흉내)로, `plain`, `abbrv`, `unsrt`, `ieeetr`, `numeric` 은 `ieee`, `authoryear`, `plainnat`, `abbrvnat` 은 `chicago-author-date`, `apalike` 는 `apa`. Typst 내장 스타일 이름(`apa`, `nature`, …)과 원고 폴더의 `.csl` 파일 이름도 그대로 쓸 수 있다. 몰라서 `ieee` 로 두는 경우는 경고한다. CSL 이므로 세부 모양은 BibTeX 와 같지 않다.
- 한계: Typst 의 `alphanumeric` 은 문헌 목록에 쓸 수 없는 스타일이라 `alpha` 에는 쓰지 않았다. `[@a:키]` 가 `ndhmd-alpha.csl` 에서는 저자 뒤에 마침표가 붙는다. `\nocite`, 한국어 문헌(kskoreanbib)의 서식은 다루지 않았다. 아래 "`.bib` 정리와 한국어 문헌"을 보라.
- 시험: `bibliography-result/`(영문 article 샘플, 스타일 세 가지).

### `.bib` 정리와 한국어 문헌 (0.1.15)
- Typst 는 BibLaTeX 읽개가 엄격해서 `@String` 으로 정의하지 않은 약어, `@Preamble`, 안 맞는 괄호가 있는 `.bib` 를 통째로 못 읽는다(biber 는 이런 파일도 읽는다). 그래서 변환기는 원고가 인용한 항목(과 `crossref` 로 이어진 항목)만 골라 `ndhmd_refs.bib` 로 다시 써 `#bib` 에 넘긴다. 원래 `.bib` 는 건드리지 않는다. `@String` 약어와 `#` 이음은 풀고, 쓰지 않는 필드(`abstract`, `acknowledgement`, `bibdate` …)는 버리며, `\TeX`, `\LaTeX`, `\emdash`, `\path|…|`, `~` 등은 글자로 바꾼다.
- 한글이 든 항목에는 `langid = {korean}`, 그 밖에는 `english` 를 붙인다. 한국어 문서에서 번호 방식(`numeric`, `plain`, `unsrt` 등)이거나 `style:` 가 없으면 `ieee` 대신 딸린 `csl/ndhmd-numeric.csl` 을 쓴다: 저자를 "와/과" 없이 쉼표로 나열하고 `저자. 제목. 출처 권(호):쪽, 연도.` 꼴이다. 영어 문서는 `ieee` 그대로.
- `lang: en+ko`, `keywords = {kobib}` 로 한글 항목과 나머지를 나눠 찍는 것(kskoreanbib)은 흉내 내지 않는다. 한 목록에 인용 차례대로 번호를 매긴다.
- 딸린 CSL 파일(`csl/*.csl`)은 ndhmd4tex 의 공유 리소스 폴더(`NDHMARKDOWN_RESOURCE_DIRECTORY`, `~/ndhmd4tex/resources`, 프로그램 폴더의 `resources/`; 하위 폴더까지 얕은 곳부터)에서 먼저 찾고, 없으면 `ndhmd2typst.py` 옆의 `csl/` 에서 찾는다. 저장소에서는 `Resources/csl/` 에 두면 된다. 원고 폴더에 같은 이름의 `.csl` 을 두면 그것이 `style:` 에 쓰인다.
