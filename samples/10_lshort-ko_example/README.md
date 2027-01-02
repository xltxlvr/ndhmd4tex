# 10. lshort-ko 따라 하기

lshort-ko의 예제를 ndhmd 표기로 옮긴 긴 문서.

## 테스트하는 것

- `showexam`: 원문과 조판 결과를 나란히 보이기
- 문장 부호, 특수 문자, 수식, 표, 그림, 각주, 색인, 문헌
- `lshort-ko_example_preamble.nmd`: `articlelike.nmd`를 물려받는 로컬 설정
- `mapping: lshort-ko_example.yaml`: 인라인 규칙과 환경 재정의

## 만들기

```
ndhmd4tex lshort-ko_example.md --pdflua
```
