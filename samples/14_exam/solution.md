---
class: quizmanageranssheet
title: "수학"
date: ""
preamble+: |
  % 교과서식 수식(koredumath)이 필요하면 다음 줄의 주석을 푼다. README 참고.
  % \usepackage{koredumath}
  \providecommand\dint{\int} % koredumath 가 없을 때의 대체
---

\twocolumn[\maketitle]

:::{for n in 1..4}

\Answer[문항 {{=n}}]

{{questions.md#problem{{=n}}}}

:::{answer}

{{questions.md#answer{{=n}}}}

:::

:::{solution}

{{questions.md#solution{{=n}}}}

:::

:::
