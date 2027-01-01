---
class: quizmanager
title: "수학"
date: "문제지"
preamble+: |
  % 교과서식 수식(koredumath)이 필요하면 다음 줄의 주석을 푼다. README 참고.
  % \usepackage{koredumath}
  \providecommand\dint{\int} % koredumath 가 없을 때의 대체
---

\twocolumn[\maketitle]

:::{for n in 1..2}

\question
||
{{questions.md#problem{{=n}}}}

:::

\newpage

:::{for n in 3..4}

\question
||
{{questions.md#problem{{=n}}}}

:::
