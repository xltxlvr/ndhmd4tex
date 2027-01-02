# 12. 외부 도구 실행

파이썬 블록의 결과를 문서에 넣는 중심극한정리 예제.

## 테스트하는 것

- `external.yaml`의 도구 등록(`py`, `plot`)
- 계산값을 `{{=이름}}`으로 본문에 넣기
- 그림 생성, `echo=true`로 코드 보이기

## 만들기

```
ndhmd4tex clt3.md --external --pdflua
```

`python3`와 matplotlib이 필요하다. `--external`은 문서 속 코드를 실행하므로
믿을 수 있는 원고에만 쓴다.
