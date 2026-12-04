// ndhmd.typ — ndhmd2typst.py 가 내보내는 함수들의 기본 정의 (시제품 0.1.2)
// 이 파일은 변환할 때마다 새로 덮어쓴다. 고칠 것은 <원고>_style.typ 에서 같은 이름으로 다시 정의한다.
#import "@preview/mitex:0.2.7": mi as _mi, mitex as _mitex

// ── 수식 ────────────────────────────────────────────────
#let m(src) = _mi(src)
#let dm(src) = _mitex(src)
#let eq(src) = _mitex(src, numbering: "(1)")

// ── 인라인 ──────────────────────────────────────────────
#let dotemph(body) = {
  show regex("[^\s]"): c => box[#c#place(top + center, dy: -0.4em, text(size: 0.35em)[●])]
  body
}
#let sans(body) = text(font: ("Noto Sans CJK KR",), body)
#let vqt(kind, body) = if kind == "4" [『#body』] else if kind == "3" [「#body」] else if kind == "2" [《#body》] else [〈#body〉]
#let note-side(body) = footnote(body)
#let note-page(body) = footnote(body)

// ── 상호참조: LaTeX 처럼 번호만 낸다 ───────────────────
#let _number(el, loc) = {
  if el.func() == heading {
    if el.numbering == none { el.body } else { numbering(el.numbering, ..counter(heading).at(loc)).trim(".", at: end) }
  } else if el.func() == figure {
    numbering(el.numbering, ..el.counter.at(loc))
  } else if el.func() == math.equation {
    numbering("1", ..counter(math.equation).at(loc))
  } else {
    numbering("1.1", ..counter(heading).at(loc))
  }
}
#let nref(l) = context {
  let found = query(l)
  if found.len() == 0 { [??] } else { link(found.first().location(), _number(found.first(), found.first().location())) }
}
#let pref(l) = context {
  let found = query(l)
  if found.len() == 0 { [??] } else {
    let loc = found.first().location()
    link(loc, str(counter(page).at(loc).first()))
  }
}
#let tref(l) = context {
  let found = query(l)
  if found.len() == 0 { [??] } else {
    let el = found.first()
    link(el.location(), if el.func() == heading { el.body } else if el.func() == figure and el.caption != none { el.caption.body } else { [??] })
  }
}
#let eqref(l) = [(#nref(l))]

// 번호 뒤의 조사: 영·일·삼·육·칠·팔 은 받침이 있고, 일·칠·팔 은 ㄹ 받침이다.
#let josaref(l, with-final, without-final) = context {
  let found = query(l)
  if found.len() == 0 { return without-final }
  let n = _number(found.first(), found.first().location())
  if type(n) != str { return without-final }
  let d = n.last()
  let closed = d in ("0", "1", "3", "6", "7", "8")
  if with-final == "으로" and d in ("1", "7", "8") { closed = false }
  if closed { with-final } else { without-final }
}

// ── 색인 (외부 패키지 없이) ─────────────────────────────
#let idx(term, key: none) = [#metadata((term: term, key: if key == none { term } else { key }))<ndhmd-index>]
#let _initial(s) = {
  let c = s.clusters().first()
  let u = str.to-unicode(c.first())
  if u >= 0xAC00 and u <= 0xD7A3 {
    ("ㄱ","ㄱ","ㄴ","ㄷ","ㄷ","ㄹ","ㅁ","ㅂ","ㅂ","ㅅ","ㅅ","ㅇ","ㅈ","ㅈ","ㅊ","ㅋ","ㅌ","ㅍ","ㅎ").at(int((u - 0xAC00) / 588))
  } else { upper(c) }
}
#let printindex(columns-count: 2) = {
  pagebreak(weak: true)
  heading(numbering: none)[찾아보기]
  context {
    let entries = (:)
    for it in query(<ndhmd-index>) {
      let k = lower(it.value.key.join("!"))
      let loc = it.location()
      let page = counter(page).at(loc).first()
      let e = entries.at(k, default: (path: it.value.term, pages: (), locs: ()))
      if page not in e.pages { e.pages.push(page); e.locs.push(loc) }
      entries.insert(k, e)
    }
    columns(columns-count, {
      set par(first-line-indent: 0em, justify: false)
      let group = none
      let parent = none
      for k in entries.keys().sorted() {
        let e = entries.at(k)
        let g = _initial(k)
        if g != group { group = g; v(0.6em, weak: true); strong(g); linebreak() }
        if e.path.len() > 1 {
          if parent != e.path.first() and lower(e.path.first()) not in entries { [#e.path.first()]; linebreak() }
          h(1.5em)
        }
        parent = e.path.first()
        [#e.path.last(), ]
        e.pages.zip(e.locs).map(((p, l)) => link(l, str(p))).join(", ")
        linebreak()
      }
    })
  }
}

// ── 환경 ────────────────────────────────────────────────
#let _theorem(supplement) = (title: none, body) => figure(
  kind: "theorem", supplement: supplement,
  numbering: n => context numbering("1.1", counter(heading).get().first(), n),
  {
    [*#supplement #context counter(figure.where(kind: "theorem")).display(n => numbering("1.1", counter(heading).get().first(), n))*]
    if title != none [ (#title)]
    [*.* ]
    body
  },
)
#let env-theorem = _theorem([정리])
#let env-lemma = _theorem([보조정리])
#let env-corollary = _theorem([따름정리])
#let env-proof(title: none, body) = block[_증명._ #body #h(1fr) $square$]
#let env-abstract(body) = block(inset: (x: 2.5em), {
  align(center, strong[요 약])
  body
})
#let env-boxedt(title: none, body) = block[#if title != none { box(stroke: 0.5pt, inset: (x: 3pt), outset: (y: 3pt), strong(title)); [: ] }#body]
#let env-quote(body) = quote(block: true, { set par(first-line-indent: 0em); body })
#let env-quotation(body) = quote(block: true, body)   // 문단 들여쓰기를 둔다
#let env-center(body) = align(center, body)
#let env-flushleft(body) = align(left, body)
#let env-flushright(body) = align(right, body)
// 연(stanza) 사이는 빈 줄 하나만큼 띄운다
#let env-verse(body) = block(inset: (x: 2em), above: 1.4em, below: 1.4em,
  { set par(first-line-indent: 0em, justify: false, spacing: 1.6em); body })
#let env-hverse(body) = env-verse(body)
#let asterism = align(center, block(above: 1.5em, below: 1.5em)[\* \* \*])
#let hrule = line(length: 100%, stroke: 0.5pt)

// 제목·인용·운문 같은 블록 뒤에 빈 줄을 두고 시작하는 문단의 들여쓰기.
// (Typst 는 이어지는 문단만 들여 쓴다. 둘레의 first-line-indent 설정을 따른다.)
#let parindent = context h(par.first-line-indent.amount)

// ── 문서 ────────────────────────────────────────────────
#let titleblock(title: none, authors: (), date: none) = align(center, block(below: 2em, {
  set par(first-line-indent: 0em, justify: false)
  if title != none { block(text(1.7em, title)) }
  for a in authors { block(above: 0.8em, a) }
  if date != none { block(above: 0.8em, date) }
}))

#let ndhmd-doc(
  paper: "a4",
  margin: auto,
  font: ("New Computer Modern", "Noto Serif CJK KR"),
  size: 10pt,
  linestretch: 1.3,     // 행간: oblivoir/kotex 처럼 1.2 × 글자크기 × linestretch
  indent: 1em,
  chapters: false,      // toplevel: chapter 일 때 true
  quote-margin: 2.5em,  // 인용문 좌우 여백: LaTeX 의 quote 처럼 (본문 글자 크기 기준)
  body,
) = {
  set page(paper: paper, margin: margin, numbering: "1")
  // 줄의 위아래를 1em 으로 고정해 두면 (기준선 간격) = 1em + leading 이 된다
  let gap = (1.2 * linestretch - 1) * 1em
  set text(font: font, size: size, lang: "ko", top-edge: 0.8em, bottom-edge: -0.2em)
  set par(justify: true, leading: gap, spacing: gap, first-line-indent: indent,
          justification-limits: (tracking: (min: -0.01em, max: 0.02em)))
  set heading(numbering: "1.1", supplement: none)
  show quote.where(block: true): set pad(x: quote-margin)
  set math.equation(supplement: none)
  set figure.caption(separator: [. ])
  show math.equation: set text(font: ("New Computer Modern Math", "Noto Serif CJK KR"))
  show figure.where(kind: image): set figure(supplement: [그림])
  show figure.where(kind: table): set figure(supplement: [표])
  show figure.where(kind: table): set figure.caption(position: top)
  show figure.where(kind: "theorem"): set align(left)
  show figure.where(kind: "theorem"): set block(breakable: true)
  show heading: set block(above: 1.8em, below: 1em)
  show heading.where(level: 1): it => { if chapters { pagebreak(weak: true) }; it }
  // 한글에는 기울임 글꼴이 없으므로 한글만 기울여 그린다
  show emph: it => {
    show regex("[가-힣]"): c => box(skew(ax: -12deg, reflow: false, c))
    it
  }
  // 한글은 음절 사이에서 줄을 바꾼다(Typst 기본). 라틴 문자 구간은 영어로 지정해 분철한다
  show regex("\p{Latin}+"): set text(lang: "en")
  show raw: set text(hyphenate: false)
  body
}
