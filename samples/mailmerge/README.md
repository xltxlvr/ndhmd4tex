# ndh-mailmerge 샘플

`guests.csv` 의 줄마다 틀을 한 번씩 채워 초대장(`invite.md`)과 주소 라벨(`labels.md`)을 만든다.
Python 코드는 쓰지 않는다.

## 준비

`ndh-mailmerge` 실행 파일이 `ndhmd4tex` 과 같은 폴더나 PATH에 있어야 한다.
`ndh-mailmerge.py` 로 직접 만들려면 다음과 같이 한다(Windows에서 만들면 `ndh-mailmerge.exe`).

    pyinstaller --onefile ndh-mailmerge.py

Python이 있는 컴퓨터에서 exe 없이 쓰려면 `invite.md`, `labels.md` 의 `run:` 을
`python ndh-mailmerge.py %(src)s --data guests.csv` 로(macOS·Linux는 `python3`) 바꾸고,
`deps:` 를 `[guests.csv, ndh-mailmerge.py]` 로 바꾼다.

## 만들기

    ndhmd4tex invite.md --external
    xelatex invite.tex

`labels.md` 도 같다. ndhmdWriter에서는 외부 도구 실행을 켜고 컴파일한다.

## Typst

    ndhmd2typst invite.md --external
    typst compile invite.typ

초대장 모양은 `card.typ`, 라벨 모양은 `label.typ` 에서 고친다. 초대장의 속성(받는 사람 등)을
넘기려면 ndhmd2typst 0.1.28처럼 새 판이어야 한다(0.1.25에서는 이름이 빠진다).

## 명단

첫 줄이 열 이름이다. UTF-8 또는 CP949(한국어 Windows 엑셀의 'CSV' 저장)를 읽는다.
CP949 명단은 ndhmd4tex 0.38.5 이상이어야 한다.

## 틀

    <<name>>              그 줄의 값
    <<if age<8>>          조건에 맞을 때만
    <<else>>
    <<end>>
    <<only name=지민>>    이 조건에 맞는 줄만 만든다

- `<<if>>`, `<<else>>`, `<<end>>`, `<<only>>` 는 한 줄을 통째로 쓴다.
- 조건: `열`, `열=값|값`, `열!=값`, `열<수` (`<=`, `>`, `>=`), `&` 로 잇기.
- `{{=name}}` 은 쓰지 않는다. ndhmd4tex 자체의 변수 문법이다.
- 한 사람 것만 미리 보려면 틀 첫 줄에 `<<only name=지민>>` 을 넣고, 끝나면 지운다.

## 기호

- 본문의 값에 든 `~ $ * | [ ] < > _` 같은 기호는 글자 그대로 찍히도록 자동으로 처리한다.
- `:::{card to="<<name>>"}` 처럼 속성에 들어가는 값에는 `" & % # _ $ ^ { } \ ~ < >` 를 쓸 수 없다(오류로 알린다).

## 다른 명단, 다른 문서

front matter의 `external:` 에서 `--data` 파일과 `deps` 의 파일 이름을 함께 바꾼다.
`deps` 에 명단이 빠지면 명단을 고쳐도 `_external/` 의 옛 결과가 쓰인다.
