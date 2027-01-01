---
class: article
classoption: a4paper,11pt
mappingrule+: |
  typst:
    style: label.typ
    environments: {addr: addr}
  external:
    labels:
      run: "ndh-mailmerge %(src)s --data guests.csv"
      ext: txt
      result: markdown
      deps: [guests.csv]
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

```external tool=labels
:::{addr}
<<address>>

**<<name>>** 귀하
:::
```
