---
class: article
classoption: a4paper,landscape,twocolumn,12pt
mappingrule+: |
  typst:
    style: card.typ
    environments: {card: card, reply: reply}
  external:
    invite:
      run: "ndh-mailmerge %(src)s --data guests.csv"
      ext: txt
      result: markdown
      deps: [guests.csv]
  environments:
    card:
      begin: '\begin{card}{%(to)s}{%(host)s}{%(child)s}{%(title)s}'
      end: '\end{card}'
    reply:
      begin: '\par\vfil'
      end: '\par'
preamble: |
  \usepackage{kotex}
  \usepackage[margin=18mm,columnsep=36mm]{geometry}
  \usepackage{graphicx,fancybox}
  \NewDocumentEnvironment{card}{mmmm}
    {\centering\sffamily\large
     \includegraphics[width=30mm]{party2.pdf}\hfill\includegraphics[width=30mm]{party.pdf}\par
     \vfil{\Large To. #1}\par
     \vfil{\fboxsep=9pt\ovalbox{\Large #2}}\par\medskip{\Huge\bfseries #3}\par
     \vfil\shadowbox{\Large\bfseries #4}\par\vfil
     \setlength{\parskip}{4pt}}
    {\par\vfil\newpage}
  \pagestyle{empty}
---

```external tool=invite
:::{card to="<<name>>" host="Susie's" child="승연" title="생일잔치!"}
12:00–2:00 P.M.

Saturday, April 30th

**Robert Burns Park**

(Beverly Bl. + Van Ness Av.)

:::{reply}
Wear play clothes.

*R.S.V.P. Regrets Only*

389)445-7100 (Mom's Work)

비 오면 연기합니다.
:::
<<if age<8>>

*보호자와 함께 오세요.*
<<end>>
:::
```
