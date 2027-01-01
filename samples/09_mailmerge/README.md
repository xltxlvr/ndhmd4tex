# 09. 메일 머지

`guests.csv` 의 줄마다 틀을 한 번씩 채워 초대장(`invite.md`)과 주소 라벨(`labels.md`)을 만든다.
ndhmd4tex 의 표 반복(`:::{for}`)을 쓰므로 Python 코드나 `--external` 이 필요 없다.

## 테스트하는 것

- `:::{for}`로 CSV의 줄마다 틀 채우기, `:::{if}` 조건
- `mappingrule+:`로 만든 환경, LaTeX과 Typst 출력

## 만들기

    ndhmd4tex invite.md
    xelatex invite.tex

`labels.md` 도 같다.

## Typst

    ndhmd2typst invite.md
    typst compile invite.typ

초대장 모양은 `card.typ`, 라벨 모양은 `label.typ` 에서 고친다.

## 명단

첫 줄이 열 이름이다. UTF-8 또는 CP949의 CSV를 읽는다. 엑셀 파일도 그대로 쓸 수 있다
(`:::{for g in guests.xlsx}`, 시트를 고르려면 `guests.xlsx!시트이름`). xlsx 는 openpyxl 이 필요하다.

## 틀

    :::{for g in guests.csv}
    {{=g.name}}
    :::{if g.age<8}
    조건에 맞을 때만
    :::
    :::

- `{{=g.열이름}}` 은 그 줄의 값이다.
- 일부만 만들거나 한 사람 것만 미리 보려면 `:::{for g in guests.csv where name=지민}` 처럼 `where` 를 붙인다.

## 기호

`& # % $ _` 는 자동으로 처리된다. **`~` 는 그대로 나가서 tex 에서는 빈칸이 된다.**
`3~4층` 같은 값은 명단에서 `3∼4층`(U+223C)이나 `3-4층` 으로 적는다.
