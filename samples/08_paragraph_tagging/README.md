# 08. 문단 태깅과 조건 포함

## 테스트하는 것

- `sub.md`의 태그 붙은 문단을 `{{sub.md#태그}}`로 가져오기
- `define:`, `:::{if}`, `--define`으로 판 바꾸기

## 만들기

    ndhmd4tex main.md --pdflua
    ndhmd4tex main.md --define ver=2 --pdflua
    ndhmd4tex sub.md --list-tags
