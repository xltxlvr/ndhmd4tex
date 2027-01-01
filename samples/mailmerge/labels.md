---
class: article
classoption: a4paper,11pt
mappingrule+: |
  typst:
    style: label.typ
    environments: {addr: addr}
  environments:
    addr:
      begin: '\begin{addr}'
      end: '\end{addr}'
preamble: |
  \usepackage{kotex}
  \usepackage[margin=10mm]{geometry}
  \usepackage{multicol}
  \NewDocumentEnvironment{addr}{}
    {\par\noindent\begin{minipage}[t][32mm][c]{\linewidth}\centering}
    {\end{minipage}\par}
  \AtBeginDocument{\begin{multicols}{3}}
  \AtEndDocument{\end{multicols}}
  \pagestyle{empty}
---

:::{for g in guests.csv}
:::{addr}
{{=g.address}}

**{{=g.name}}** 귀하
:::
:::
