---
setup: article.nmd
title: Your Paper
author: You
maketitle: true
preamble+: |
    \usepackage{amsmath,graphicx}
    \usepackage{tabularray}
    \UseTblrLibrary{booktabs}
    \usepackage[colorlinks, allcolors=blue]{hyperref}
bibliography:
  resource: sampleref.bib
  style: alpha
compileoption: --bibtex='bibtex'
---

:::{abstract}
This document shows how to write an article in the standard \LaTeX{} `article` class with ndhmd4tex. It is adapted from the Overleaf example project.
:::

# Introduction

Write your text in markdown. \LaTeX{} commands can be used wherever you need them.

# Some examples to get started

## Sections and subsections {#sec:sections}

A line starting with `#` is a section, and `##` is a subsection. Put `{#id}` after a heading to refer to it, as in Section~[#sec:sections].

## Figures

An image with a caption becomes a numbered figure, such as Figure~[#fig:frog].

![A frog.](frog.png){width=.3\textwidth,label="fig:frog",align="\centering"}

## Tables

Grid tables and pipe tables are both supported. See Table~[#tab:widgets].

:::{table align="\centering",caption="An example table.",label="tab:widgets"}
+---------+----------+
| Item    | Quantity |
+:========+=========:+
| Widgets | 42       |
+---------+----------+
| Gadgets | 13       |
+---------+----------+
:::

## Lists

You can make numbered lists ...

1. Like this,
1. and like this.

... or bullet points ...

- Like this,
- and like this.

## Mathematics

Let $X_1, X_2, \ldots, X_n$ be a sequence of independent and identically distributed random variables with $\text{E}[X_i] = \mu$ and $\text{Var}[X_i] = \sigma^2 < \infty$, and let
\[\bar{X}_n = \frac{X_1 + X_2 + \cdots + X_n}{n}
      = \frac{1}{n}\sum_{i=1}^{n} X_i\]
denote their mean. Then as $n$ approaches infinity, the random variables $\sqrt{n}(\bar{X}_n - \mu)$ converge in distribution to a normal $\mathcal{N}(0, \sigma^2)$.

## Citations

Cite the entries of a `.bib` file like this: [@greenwade93]. The reference list is added at the end of the document.
