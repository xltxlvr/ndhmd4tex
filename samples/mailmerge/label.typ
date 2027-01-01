// A4 한 장에 3단 주소 라벨
#import "ndhmd.typ": *

#let style(body) = {
  show: ndhmd-doc.with(paper: "a4", size: 11pt, lang: "ko", margin: 10mm,
    linestretch: 1.2, first-indent: false, chapters: false)
  set page(columns: 3, numbering: none)
  set text(font: "Noto Sans CJK KR")
  set par(first-line-indent: 0pt, justify: false, spacing: 0.6em)
  body
}

#let addr(body, ..extra) = block(width: 100%, height: 32mm, breakable: false,
  above: 0pt, below: 0pt, align(center + horizon, body))
