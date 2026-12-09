// ndhmd.typ — ndhmd2typst.py 가 내보내는 함수들의 기본 정의 (시제품 0.1.2)
// 이 파일은 변환할 때마다 새로 덮어쓴다. 고칠 것은 <원고>_style.typ 에서 같은 이름으로 다시 정의한다.
#import "@preview/mitex:0.2.7": mi as _mi, mitex as _mitex

// ── 언어별 낱말(라벨) ────────────────────────────────────
// ndhmd-doc 의 lang: 가 고른다. 낱말만 바꾸려면 labels: (abstract: [초록]) 처럼 덮어쓴다.
#let _month-en = ("January", "February", "March", "April", "May", "June", "July",
                  "August", "September", "October", "November", "December")
#let ndhmd-label-sets = (
  ko: (abstract: [요 약], figure: [그림], table: [표], theorem: [정리], lemma: [보조정리],
       corollary: [따름정리], proof: [증명], contents: [차례], figures: [그림 차례],
       tables: [표 차례], index: [찾아보기], caption-sep: [. ],
       chapter: n => [제 #n 장], part: n => [제 #n 부],
       date: (y, m, d) => [#y\년 #m\월 #d\일]),
  en: (abstract: [Abstract], figure: [Figure], table: [Table], theorem: [Theorem], lemma: [Lemma],
       corollary: [Corollary], proof: [Proof], contents: [Contents], figures: [List of Figures],
       tables: [List of Tables], index: [Index], caption-sep: [: ],
       chapter: n => [Chapter #n], part: n => [Part #n],
       date: (y, m, d) => [#(_month-en.at(m - 1)) #d, #y]),
)
#let ndhmd-labels = state("ndhmd-labels", ndhmd-label-sets.ko)
#let ndhmd-chapters = state("ndhmd-chapters", false)   // toplevel: chapter/part 문서(report, book 꼴)
#let nlabel(key) = context ndhmd-labels.get().at(key)
#let today = context {
  let d = datetime.today()
  (ndhmd-labels.get().date)(d.year(), d.month(), d.day())
}
#let toc() = context outline(title: ndhmd-labels.get().contents)
#let lof() = context outline(title: ndhmd-labels.get().figures, target: figure.where(kind: image))
#let lot() = context outline(title: ndhmd-labels.get().tables, target: figure.where(kind: table))

// ── 수식 ────────────────────────────────────────────────
#let m(src) = _mi(src)
#let dm(src) = _mitex(src)
#let eq(src) = _mitex(src, numbering: n => context {
  if ndhmd-chapters.get() { [(#counter(heading).get().first().#n)] } else { [(#n)] }
})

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
    let n = el.counter.at(loc).first()
    if el.kind == "theorem" or ndhmd-chapters.at(loc) { str(counter(heading).at(loc).first()) + "." + str(n) } else { str(n) }
  } else if el.func() == math.equation {
    let n = counter(math.equation).at(loc).first()
    if ndhmd-chapters.at(loc) { str(counter(heading).at(loc).first()) + "." + str(n) } else { str(n) }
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
  heading(numbering: none, nlabel("index"))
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
#let _theorem(key) = (title: none, body) => figure(
  kind: "theorem", supplement: nlabel(key),
  numbering: n => context numbering("1.1", counter(heading).get().first(), n),
  {
    [*#nlabel(key) #context counter(figure.where(kind: "theorem")).display(n => numbering("1.1", counter(heading).get().first(), n))*]
    if title != none [ (#title)]
    [*.* ]
    body
  },
)
#let env-theorem = _theorem("theorem")
#let env-lemma = _theorem("lemma")
#let env-corollary = _theorem("corollary")
#let env-proof(title: none, body) = block[_#nlabel("proof")._ #body #h(1fr) $square$]
#let env-abstract(body) = block(inset: (x: 2.5em), {
  set text(size: 0.9em)    // article 의 abstract 는 \small
  align(center, strong(nlabel("abstract")))
  v(0.83em)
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
#let ndhmd-firstindent = state("ndhmd-firstindent", true)
#let parindent = context if ndhmd-firstindent.get() { h(par.first-line-indent.amount) }

// 부(\part): toplevel: part 에서 `#` 이 이 함수가 된다. 머리글(level 1)이지만 번호는 따로 센다.
#let part(body) = {
  counter("ndhmd-part").step()
  heading(level: 1, numbering: none, supplement: [ndhmd-part], body)
}

// ── 문서 ────────────────────────────────────────────────
// LaTeX article 의 \maketitle: 제목 \LARGE, 저자·날짜 \large
// 제목 블록: 영어는 LaTeX article(\LARGE, \large), 한글은 oblivoir 모양(\Large, 11pt)
#let ndhmd-titlesizes = state("ndhmd-titlesizes", (1.728em, 1.2em, 1.53em, 1.14em, 2.62em))
#let ndhmd-columns = state("ndhmd-columns", 1)
#let ndhmd-colgap = state("ndhmd-colgap", 1em)
// LaTeX 의 figure* / table*: 2단 문서에서는 두 단에 걸쳐 쪽 위에 띄우고, 1단 문서에서는 그냥 둔다.
#let dblfloat(body) = context if ndhmd-columns.get() > 1 {
  place(top + center, scope: "parent", float: true, clearance: 1.2em, body)
} else { body }
// LaTeX multicol 의 multicols 환경: 문서 중간의 다단.
// Typst 의 columns 는 단 높이의 균형을 맞추지 않으므로, 한 단 폭으로 쟀을 때의 높이를 단 수로 나눈 값
// (+ 두 줄 여유)을 높이로 준다. 단 길이는 두 줄 안팎으로 달라질 수 있다.
#let env-multicols(n, body) = context layout(size => {
  let g = ndhmd-colgap.get()
  let w = (size.width - (n - 1) * g) / n
  let h = measure(block(width: w, body)).height
  let pitch = text.size + par.leading
  block(height: h / n + 2 * pitch, width: 100%, above: 1.2em, below: 1.2em, columns(n, gutter: g, body))   // 위아래는 \multicolsep 12pt
})
#let titleblock(title: none, authors: (), date: none) = context {
  let (ts, ss, a-above, d-above, below) = ndhmd-titlesizes.get()
  let tb = align(center, block(below: below, {
    set par(first-line-indent: 0em, justify: false)
    if title != none { block(text(ts, title)) }
    for a in authors { block(above: a-above, text(ss, a)) }
    if date != none { block(above: d-above, text(ss, date)) }
  }))
  // report/book 꼴(chapters)은 \maketitle 이 제목 쪽을 따로 만든다
  if ndhmd-chapters.get() {
    page(numbering: none, columns: 1, align(center + horizon, {
      set par(first-line-indent: 0em, justify: false)
      if title != none { text(1.73em, title) }
      for a in authors { v(3em); text(1.2em, a) }
      if date != none { v(1.5em); text(1.2em, date) }
    }))
    counter(page).update(1)    // 제목 쪽 다음이 1쪽
    return
  }
  // 2단 조판에서는 LaTeX 의 \twocolumn[\maketitle] 처럼 두 단에 걸쳐 맨 위에 놓는다
  if ndhmd-columns.get() > 1 { place(top + center, scope: "parent", float: true, tb) } else { tb }
}

#let ndhmd-doc(
  paper: "a4",
  margin: 1in,
  font: ("New Computer Modern", "Noto Serif CJK KR"),
  size: 10pt,
  linestretch: 1.3,     // 행간: oblivoir/kotex 처럼 1.2 × 글자크기 × linestretch
  indent: auto,         // auto: ko 1.5em (oblivoir), en 1em
  chapters: false,      // toplevel: chapter/part 일 때 true: 장 제목, 장별 번호(그림·표·수식), 제목 쪽
  quote-margin: 2.5em,  // 인용문 좌우 여백: LaTeX 의 quote 처럼 (본문 글자 크기 기준)
  first-indent: auto,   // true: 제목 뒤 첫 문단도 들여쓴다, false: 이어지는 문단만(LaTeX, oblivoir 모두 이쪽). auto: false
  lang: "ko",           // "ko" | "en": 요약/Abstract, 그림/Figure, 날짜 표기 따위가 따라 바뀐다
  labels: (:),          // 낱말만 따로 바꿀 때: (abstract: [초록], figure: [Fig.])
  // auto: en 은 LaTeX article 값, ko 는 oblivoir(article 꼴) 값
  heading-sizes: auto,   // en (1.44em, 1.2em, 1em), ko (1.2em, 1.1em, 1em)
  heading-above: auto,   // 앞 줄과의 간격
  heading-below: auto,   // 뒤 줄과의 간격
  column-count: 1,      // 2: 2단 조판
  column-gap: 1em,      // 단 사이 (LaTeX 의 \columnsep 10pt)
  float-gap: 1.2em,     // 그림·표(float)와 본문 사이: LaTeX 의 \intextsep(12pt) 정도 = 문단 간격 + \medskipamount
  heading-gap: 1em,     // 번호와 제목 사이 (LaTeX 의 \quad)
  body,
) = {
  let lb = ndhmd-label-sets.at(lang, default: ndhmd-label-sets.ko) + labels
  ndhmd-labels.update(lb)
  let en = lang == "en"
  let heading-sizes = if heading-sizes != auto { heading-sizes } else if en { (1.44em, 1.2em, 1em) } else { (1.2em, 1.1em, 1em) }
  let heading-above = if heading-above != auto { heading-above } else if en { (1.36em, 1.37em, 1.37em) } else { (2.13em, 1.75em, 1.75em) }
  let heading-below = if heading-below != auto { heading-below } else if en { (0.76em, 0.64em, 0.64em) } else { (1.06em, 0.99em, 0.99em) }
  let indent = if indent != auto { indent } else if en { 1em } else { 1.5em }
  ndhmd-firstindent.update(if first-indent == auto { false } else { first-indent })
  ndhmd-titlesizes.update(if en { (1.728em, 1.2em, 1.53em, 1.14em, 2.62em) } else { (1.44em, 1.1em, 1.54em, 0.98em, 4.4em) })
  ndhmd-columns.update(column-count)
  ndhmd-chapters.update(chapters)
  ndhmd-colgap.update(column-gap)
  set page(paper: paper, margin: margin, numbering: "1", columns: column-count)
  set columns(gutter: column-gap)
  // 줄의 위아래를 1em 으로 고정해 두면 (기준선 간격) = 1em + leading 이 된다
  let gap = (1.2 * linestretch - 1) * 1em
  set text(font: font, size: size, lang: lang, top-edge: 0.8em, bottom-edge: -0.2em)
  set par(justify: true, leading: gap, spacing: gap, first-line-indent: indent,
          justification-limits: (tracking: (min: -0.01em, max: 0.02em)))
  set heading(numbering: "1.1", supplement: none)
  set outline(indent: if chapters { n => (0pt, 1.5em, 3.8em, 7em, 10em).at(n, default: 10em) } else if en { auto } else { n => 5pt + 13pt * n })
  show outline.entry.where(level: 1): it => if chapters { v(1em, weak: true); strong(it) } else { it }
  show quote.where(block: true): set pad(x: quote-margin)
  set math.equation(supplement: none)
  set figure.caption(separator: lb.caption-sep)
  show math.equation: set text(font: ("New Computer Modern Math", "Noto Serif CJK KR"))
  show figure.where(kind: image): set figure(supplement: lb.figure)
  show figure.where(kind: table): set figure(supplement: lb.table)
  show figure.where(kind: table): set figure.caption(position: top)
  show figure.where(kind: image): set block(above: float-gap, below: float-gap)
  show figure.where(kind: table): set block(above: float-gap, below: float-gap)
  show figure.where(kind: "theorem"): set align(left)
  show figure.where(kind: "theorem"): set block(breakable: true)
  set figure(numbering: if chapters { n => context [#counter(heading).get().first().#n] } else { "1" })
  show heading: it => {
    if chapters and it.level == 1 {
      // LaTeX report 의 \chapter: 새 쪽, 위 50pt, "제 N 장"(\huge) 줄 다음 제목(\Huge), 아래 40pt
      let is-part = it.supplement == [ndhmd-part]
      pagebreak(weak: true)
      if not is-part {
        counter(figure.where(kind: image)).update(0)
        counter(figure.where(kind: table)).update(0)
        counter(figure.where(kind: "theorem")).update(0)
        counter(math.equation).update(0)
      }
      set par(first-line-indent: 0em, justify: false)
      let num = if is-part { context (lb.part)(numbering("I", counter("ndhmd-part").get().first())) }
                else if it.numbering != none { context (lb.chapter)(counter(heading).get().first()) }
      if is-part {
        align(center + horizon, block(width: 100%, {
          text(size: size * 2.07, weight: "bold", num); v(1.2em); text(size: size * 2.49, weight: "bold", it.body)
        }))
        pagebreak(weak: true)
      } else {
        block(above: 5em, below: 4em, sticky: true, {
          if num != none { text(size: size * 2.07, weight: "bold", num); v(1.4em) }
          text(size: size * 2.49, weight: "bold", it.body)
        })
      }
    } else {
    let lvl = if chapters { it.level - 1 } else { it.level }
    let i = calc.max(0, calc.min(lvl, 3) - 1)
    block(above: heading-above.at(i), below: heading-below.at(i), sticky: true, {
      set text(size: size * (heading-sizes.at(i) / 1em), weight: "bold")   // Typst 기본 제목 크기(1.4em)에 곱해지지 않도록 절대 크기로
      set par(first-line-indent: 0em, justify: false)
      if it.numbering != none { counter(heading).display(it.numbering); h(heading-gap) }
      it.body
    })
    }
  }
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
