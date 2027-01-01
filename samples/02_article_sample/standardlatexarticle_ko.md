---
setup: articlekotex.nmd
title: 당신의 논문
author: 작성자
maketitle: true
preamble+: |
    \usepackage[colorlinks, allcolors=blue]{hyperref}
bibliography:
  resource: sampleref.bib
  style: alpha
compileoption: --bibtex='bibtex'
---

:::{abstract}
ndhmd4tex로 표준 \LaTeX{} `article` 클래스 문서를 작성하는 예제이다. Overleaf의 example project를 바탕으로 고쳐 썼다.
:::

# 서론

본문은 markdown으로 쓴다. 필요한 곳에서는 \LaTeX{} 명령을 그대로 쓸 수 있다.

# 몇 가지 예

## 절과 항 {#sec:sections}

`#`로 시작하는 줄은 절(section), `##`는 항(subsection)이다. 제목 뒤에 `{#id}`를 붙이면 [#sec:sections]항처럼 참조할 수 있다.

## 그림

캡션이 있는 그림은 번호가 붙은 figure가 된다. 그림 [#fig:frog]\을 보라.

![개구리.](frog.png){width=.3\textwidth,label="fig:frog",align="\centering"}

## 표

grid 표와 pipe 표를 모두 쓸 수 있다. 표 [#tab:widgets]\를 보라.

:::{table align="\centering",caption="예제 표.",label="tab:widgets"}
+---------+----------+
| 항목    | 수량     |
+:========+=========:+
| 위젯    | 42       |
+---------+----------+
| 가젯    | 13       |
+---------+----------+
:::

## 목록

번호 목록을 만들거나 \ldots

1. 이렇게,
1. 또 이렇게.

글머리표 목록을 만들 수 있다.

- 이렇게,
- 또 이렇게.

## 수식

$X_1, X_2, \ldots, X_n$이 $\text{E}[X_i] = \mu$, $\text{Var}[X_i] = \sigma^2 < \infty$인 독립 동일 분포 확률 변수열이고, 그 평균이
\[\bar{X}_n = \frac{X_1 + X_2 + \cdots + X_n}{n}
      = \frac{1}{n}\sum_{i=1}^{n} X_i\]
라 하자. $n$이 무한히 커지면 $\sqrt{n}(\bar{X}_n - \mu)$는 정규 분포 $\mathcal{N}(0, \sigma^2)$로 분포 수렴한다.

## 인용

`.bib` 파일의 항목은 [@greenwade93]\과 같이 인용한다. 문헌 목록은 문서 끝에 붙는다.
