# 메일 머지 샘플

`guests.csv` 의 줄마다 틀을 한 번씩 채워 초대장(`invite.md`)과 주소 라벨(`labels.md`)을 만든다.
ndhmd4tex 의 표 파일 반복(`:::{for}`)과 조건(`:::{if}`)만 쓰므로 스크립트나 외부 도구가 필요 없다.

ndhmd4tex 0.39.1 이상이 필요하다. Typst 는 ndhmd2typst 0.1.29 에서 확인했다.

## 만들기

    ndhmd4tex invite.md
    xelatex invite.tex

`labels.md` 도 같다.

## Typst

    ndhmd2typst invite.md
    typst compile invite.typ

초대장 모양은 `card.typ`, 라벨 모양은 `label.typ` 에서 고친다.

## 틀

    :::{for g in guests.csv}            줄마다 되풀이
    {{=g.name}}                         그 줄의 값 ({{=g.#}} 는 행 번호)
    :::{if g.age<8}                     조건에 맞을 때만
    *보호자와 함께 오세요.*
    :::
    :::

- 조건: `g.열`, `g.열=값|값`, `g.열!=값`, `<` `<=` `>` `>=` (`7<=g.age<10` 처럼 이어 쓰기 가능), `&` 로 잇기.
- 조건에 맞는 줄만 만들려면 `:::{for g in guests.csv where age<8}`. 여기서는 `g.` 없이 열 이름을 쓴다.
- 한 사람 것만 미리 보려면 `where name=지민` 을 붙이고, 끝나면 지운다.
- `:::{if}` 앞에는 빈 줄을 둔다. 빈 줄이 없으면 Typst 에서 앞 문단에 붙는다.

## 명단

첫 줄이 열 이름이다. `.csv` `.tsv` `.xlsx` 를 읽는다. CSV 는 UTF-8 또는 CP949(한국어 Windows 엑셀의
'CSV' 저장)면 된다. xlsx 는 `openpyxl` 이 필요하고, `명단.xlsx!손님` 처럼 시트를 고른다.
다른 명단을 쓰려면 `:::{for}` 줄의 파일 이름을 바꾼다.

## 값에 든 기호

- 본문의 값은 마크다운 글로 들어간다. `& # $ _ *` 등은 그대로 찍히지만, `2. 서연` 처럼 "숫자+점"으로
  시작하면 번호 목록이 되고, 백틱(`` ` ``)은 코드, `~` 는 빈칸이 된다.
- `:::{card to="{{=g.name}}"}` 처럼 속성에 들어가는 값은 처리 없이 그대로 들어간다. 따옴표(`"`)가
  있으면 거기서 **조용히 잘리고**, `& % # _` 등은 LaTeX 오류가 날 수 있다.
