---
class: quizmanageranssheet
title: "수학"
date: ""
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
