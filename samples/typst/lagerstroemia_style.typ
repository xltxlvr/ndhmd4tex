// 이 원고의 꾸밈. 한 번 만든 뒤에는 변환기가 덮어쓰지 않는다.
// ndhmd.typ 의 함수를 같은 이름으로 다시 정의하면 이쪽이 이긴다.
#import "ndhmd.typ": *

#let style(body) = {
  show: ndhmd-doc.with(
    paper: "a4",
    size: 10pt,
    linestretch: 1.3,    // 구미어 문서는 1.0 안팎
    chapters: false,
  )
  body
}

// 원고 preamble 의 설정을 Typst 로 옮겨 적은 것
// \hypersetup{colorlinks}
#let style(body) = {
  show: ndhmd-doc.with(paper: "a4", size: 10pt, linestretch: 1.3, chapters: false)
  show link: set text(fill: rgb("#1a4f9c"))
  body
}
// \AtBeginEnvironment{quote}{\small\quotefont}  (Noto Sans CJK KR Light)
#let env-quote(body) = quote(block: true, {
  set par(first-line-indent: 0em)
  set text(font: "Noto Sans CJK KR", weight: "light", size: 0.9em)
  body
})
