# 07. 그림, 목록, 포스트잇

## 테스트하는 것

| 파일 | 내용 |
|---|---|
| `graphicstest.md` | 그림 크기, 플로트, wrapfig, URL 그림, 인라인 그림 |
| `listpars.md` | 커스텀 라벨, `enumitem`, 긴 설명·번호 목록, `\|\|` 이어 붙이기 |
| `postittest.md` | `mapping: postit.yaml`의 환경과 인라인 규칙 |

## 만들기

    ndhmd4tex graphicstest.md --fetch-images --pdflua
    ndhmd4tex listpars.md --pdflua
    ndhmd4tex postittest.md --pdflua

`--fetch-images`는 처음 한 번만 필요하다.
