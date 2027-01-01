# raw Typst 펜스 {#sec:raw}

## 블록

아래 상자는 Typst 출력에만 나온다.

```{=typst}
#rect(width: 100%, fill: luma(240), inset: 8pt)[
  *Typst 전용 상자.* 오늘의 합: $sum_(k=1)^10 k = 55$
]
```

상자 뒤의 문단이다. 문단은 평소처럼 들여 쓴다.

## 정의와 호출

```{=typst}
// 여기서 정의한 함수를 문장 안에서 부른다
#let hl(body) = highlight(fill: yellow, body)
```

문장 안의 `#hl[형광펜]`{=typst} 표시와 `#h(2em)`{=typst}2em 띄우기,
그리고 `#sym.arrow.r`{=typst}. 바로 뒤에 마침표를 붙여도 된다.

## 표

```{=typst}
#align(center, table(
  columns: 3,
  [구분], [Typst], [LaTeX],
  [`{=typst}`], [들어감], [버림],
  [`{=latex}`], [버림], [들어감],
))
```

## 다른 포맷은 버려진다

다음의 `{=latex}` 블록은 Typst 결과에는 나타나지 않는다.

```{=latex}
\begin{center}\LaTeX\ 전용 문장\end{center}
```

```{=html}
<p style="text-align:center">HTML 전용 문장</p>
```

문장 안에서도 `\textbf{LaTeX만}`{=latex}`<b>HTML만</b>`{=html} 마찬가지다.

## 코드를 보여 주는 펜스

`=` 이 없으면 실행하지 않고 코드로 보여 준다.

```typst
#let hl(body) = highlight(fill: yellow, body)
```

raw 펜스의 문법 자체를 보여 줄 때는 백틱 네 개로 감싼다.

````markdown
```{=typst}
#pagebreak()
```
````
