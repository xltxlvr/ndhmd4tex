---
class: quizmanager
title: "수학"
date: "문제지"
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
