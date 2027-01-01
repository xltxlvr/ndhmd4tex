
# `ndhmd4tex` 첫걸음

`ndhmd4tex`는 \LaTeX{} 출력을 목표로 만든 markdown 방언이다.
이 문서에는 front matter가 없다. 기본 설정(`ndhmd-default.nmd`)이 자동으로 적용된다.

```verb
$ ndhmd4tex simple.md --pdflua
```

## 문단과 글자 모양

빈 줄은 문단을 나눈다. **굵게**, *기울임*, ~~취소선~~, ^^방점^^을
쓸 수 있고, 각주^[각주는 이렇게 적는다.]도 간단하다.

## 목록

1. 번호 목록
1. 번호는 자동으로 매겨진다.
   - 안쪽의 글머리표 목록

{markdown} ::  원고를 쓰는 문법
{\LaTeX} ::  조판을 맡는 엔진

## 수식과 \LaTeX{} 명령 {#sec:math}

수식과 명령은 \LaTeX{} 그대로 쓴다. 가우스 적분은 다음과 같다.

\[
\int_{-\infty}^{\infty} e^{-x^2}\,dx = \sqrt{\pi}
\]

## 표와 상호 참조

표 [#tab:syntax]\는 [#sec:math]절까지 쓴 표기 몇 가지를 모은 것이다.

:::{table align="\centering",caption="자주 쓰는 표기",label="tab:syntax"}
| 표기          | 결과      |
|:--------------|:----------|
| `**글자**`    | **글자**  |
| `*글자*`      | *글자*    |
| `$a^2$`       | $a^2$     |
:::

> markdown으로 쓰고, \LaTeX{}으로 조판한다.
