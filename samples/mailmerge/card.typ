// 가로 A4 한 장에 초대장 두 개 (반으로 잘라 쓴다)
#import "ndhmd.typ": *

#let style(body) = {
  show: ndhmd-doc.with(paper: "a4", size: 12pt, lang: "ko", margin: 18mm,
    linestretch: 1.2, first-indent: false, chapters: false)
  set page(flipped: true, columns: 2, numbering: none)
  set columns(gutter: 36mm)
  set text(font: "Noto Sans CJK KR", size: 13pt)
  set par(first-line-indent: 0pt, justify: false)
  body
}

#let parindent = []

// 원본의 \vfil: 아래쪽 안내 묶음을 앞과 떼어 놓는다
#let reply(body, ..extra) = { v(1fr); body }

#let card(to: "", host: "", child: "", title: [], body, ..extra) = {
  set align(center)
  grid(columns: (1fr, 1fr),
    align(left, image("party2.svg", width: 30mm)),
    align(right, image("party.svg", width: 30mm)))
  v(1fr)
  text(17pt)[To. #to]
  v(1fr)
  box(stroke: 1pt, radius: 50%, inset: (x: 18pt, y: 10pt), text(17pt, host))
  block(text(28pt, weight: "bold", child))
  v(1fr)
  box(stroke: (left: 0.6pt, top: 0.6pt, right: 3pt, bottom: 3pt), inset: 12pt,
    text(17pt, weight: "bold", title))
  v(1fr)
  body
  v(1fr)
  colbreak(weak: true)
}
