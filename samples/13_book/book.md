---
setup: [oblivoirbook.nmd, defaultnoto.nmd]
title: 단편 셋
preamble+: |
  \usepackage{fapapersize}
  \usefapapersize{152mm,225mm,20mm,*,22mm,*}
  \AtBeginDocument{\hypersetup{hidelinks}}
---

<!-- 속표지 -->
\frontmatter
```{=latex}
\begin{titlingpage}
\centering
\vspace*{40mm}
{\Huge\bfseries 단편 셋}\par
\vspace{8mm}
{\large 현진건 · 김유정 · 이효석}\par
\vfill
ndhmd 출판 연습
\end{titlingpage}
```

\tableofcontents*

# 엮은이의 말

1920년대와 30년대의 단편 세 편에서 첫머리를 골라 실었다.
이 책은 markdown 원고를 한 권의 책 모양으로 만드는 연습용이다.
본문은 위키문헌(ko.wikisource.org)에 실린 것을 옮겼다.

\mainmatter
\pagestyle{ruled}

{{chapters/01_unsu.md}}

{{chapters/02_dongbaek.md}}

{{chapters/03_memil.md}}

<!-- 판권면 -->
\backmatter
\clearpage
\thispagestyle{empty}
\vspace*{\fill}

**단편 셋**

| 항목   | 내용                         |
|:-------|:-----------------------------|
| 지은이 | 현진건, 김유정, 이효석       |
| 펴낸이 | (이름)                       |
| 펴낸날 | 2027년 1월 2일               |
| 판형   | 신국판 (152 × 225 mm)        |
