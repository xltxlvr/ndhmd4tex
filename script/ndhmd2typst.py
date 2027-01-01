#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""ndhmd2typst.py — ndhmd 방언 Markdown 을 Typst 로 바꾼다 (시제품 0.1.1).

ndhmd2html.py 와 같은 구조다. 원고 해석(front matter, setup, {{포함}}, 블록
분할, 정규식)은 ndhmd4tex 의 함수를 불러 쓰고 "무엇을 내보내는가"만 새로 썼다.

- 새 front matter 키는 없다. 꾸밈은 <원고>_style.typ 에서 한다(없으면 만든다).
- mapping/mappingrule 의 `typst:` 항목: style, macros, environments
- 수식은 LaTeX 원문을 mitex 패키지에 넘긴다.
"""
import argparse
import datetime
import hashlib
import os
import re
import shutil
import sys
from pathlib import Path

__version__ = "0.1.30"
_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
try:
    import ndhmd4tex as nd
except ImportError as e:  # pragma: no cover
    sys.exit("오류: ndhmd4tex.py 를 ndhmd2typst.py 옆에 두거나 PYTHONPATH 에 넣으십시오. (%s)" % e)

if not nd._FENCE_OPEN_RE.match("```{=typst}"):
    sys.exit("오류: ndhmd4tex.py 0.29.1 이상이 필요합니다(지금 %s)." % nd.__version__)

END = "\uE060"       # 함수 호출이 끝난 자리
BR = "\uE061"        # 줄 끝 공백 두 칸
_IDENT = r"[^\W\d][\w-]*"


# ── 문자열 도우미 ─────────────────────────────────────────────
def esc(s):
    """평문을 Typst 마크업에서 글자 그대로 나오게 한다."""
    # Protector 의 자리표시자(U+E000 id-번호 U+E001) 안의 - 는 건드리지 않는다
    parts = re.split("(\uE000[0-9]+-[0-9]+\uE001)", s)
    return "".join(x if i % 2 else re.sub(r"([\\#$*_`<>@\[\]~=\-+/\"'])", r"\\\1", x)
                   for i, x in enumerate(parts))


def qs(s):
    """Typst 문자열 리터럴."""
    return '"%s"' % s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def label_name(raw):
    return re.sub(r"[^\w:.-]", "-", raw.strip())


def lab(raw):
    return "label(%s)" % qs(label_name(raw))


def finish(s):
    """호출 끝 표지를 정리한다: 뒤에 ( [ . ; 가 오면 ; 로 끊는다."""
    def sub(m):
        nxt = m.group(1)
        if nxt and nxt in "([.;":
            return ";" + nxt
        return nxt
    return re.sub(END + r"+([^" + END + r"]?)", sub, s)


def call(name, *args, body=None):
    a = "(%s)" % ", ".join(args) if args else ""
    b = "[%s]" % finish(body) if body is not None else ("" if args else "()")
    return "#%s%s%s%s" % (name, a, b, END)


def braces(s, i, o="{", c="}"):
    """s[i] 가 o 일 때 짝이 맞는 c 까지. (내용, 다음 위치)"""
    depth = 0
    for j in range(i, len(s)):
        if s[j] == o and s[j - 1:j] != "\\":
            depth += 1
        elif s[j] == c and s[j - 1:j] != "\\":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
    return None, i


# ── 수식 ──────────────────────────────────────────────────────
_ARG = r"((?:[^{}]|\{[^{}]*\})*)"     # 중괄호 한 겹까지 품는 인자


def fix_math(src, ctx):
    """mitex 가 LaTeX 과 다르게 찍는 것을 미리 손본다."""
    s = src
    # physics 패키지의 \pdv, \dv 는 mitex 가 모른다
    s = re.sub(r"\\pdv\s*\{%s\}\s*\{%s\}" % (_ARG, _ARG), r"\\frac{\\partial \1}{\\partial \2}", s)
    s = re.sub(r"\\dv\s*\{%s\}\s*\{%s\}" % (_ARG, _ARG), r"\\frac{d \1}{d \2}", s)
    s = re.sub(r"\\\|((?:(?!\\\|).)+?)\\\|", r"\\left\\| \1 \\right\\|", s)
    s = re.sub(r"(?<![\\|])\|(?![\s|])([^|\n]*?[^\s\\|])\|(?!\|)",
               lambda m: m.group(0) if re.search(r"\\(left|right)", m.group(1)) else
               r"\left| %s \right|" % m.group(1), s) if r"\left|" not in s else s
    s = re.sub(r"\\text\{([^{}]*)\}", lambda m: r"\text{%s}" % m.group(1).replace("'", "\u2019"), s)
    s = re.sub(r"\\begin\{cases\}(.*?)\\end\{cases\}",
               lambda m: r"\begin{cases}%s\end{cases}" % re.sub(r"(?<!\\)&", r"& \\quad ", m.group(1)),
               s, flags=re.S)
    return s


def math_block(raw, ctx):
    raw = raw.strip()
    numbered = False
    if raw.startswith("$$"):
        body = raw[2:-2]
    elif raw.startswith("\\["):
        body = raw[2:-2]
    else:
        m = re.match(r"\\begin\{([a-z]+)(\*?)\}(.*)\\end\{\1\2\}\s*$", raw, re.S)
        env, star, body = m.group(1), m.group(2), m.group(3)
        numbered = not star
        if env in ("align", "eqnarray", "alignat", "flalign"):
            body = r"\begin{aligned}%s\end{aligned}" % body
            if numbered and r"\\" in body:
                ctx.warn("align 의 행별 번호는 옮기지 못해 전체에 번호 하나만 붙입니다.")
        elif env in ("gather", "multline"):
            body = r"\begin{gathered}%s\end{gathered}" % body
    labels = re.findall(r"\\label\{([^{}]*)\}", body)
    body = re.sub(r"\\(?:label\{[^{}]*\}|nonumber|notag)", "", body)
    body = " ".join(fix_math(body, ctx).split())
    out = call("eq" if (numbered or labels) else "dm", qs(body)).rstrip(END)
    if labels:
        ctx.labels.add(label_name(labels[0]))
        out += " <%s>" % label_name(labels[0])
        if len(labels) > 1:
            ctx.warn("수식 하나의 라벨은 첫 번째(%s)만 옮깁니다." % labels[0])
    return out


# ── 문맥 ──────────────────────────────────────────────────────
class Ctx:
    def __init__(self, cfg, meta, base_dir):
        self.cfg, self.meta, self.base_dir = cfg, meta, Path(base_dir)
        gp = meta.get("graphicspath") or []
        gp = [gp] if isinstance(gp, str) else list(gp)
        # 그림을 찾는 폴더(원고 폴더 기준, 앞이 우선): 원고 폴더 자신, 그다음 graphicspath: 의 차례대로
        self.img_dirs = [""]
        for g in gp:
            g = _bare(str(g)).replace("\\", "/")
            if not g:
                continue
            q = Path(g)
            if q.is_absolute():
                try:
                    q = q.resolve().relative_to(self.base_dir.resolve())
                except ValueError:
                    print("경고: graphicspath: %s 는 원고 폴더 밖이라 Typst 가 읽지 못해 건너뜁니다." % g,
                          file=sys.stderr)
                    continue
            d = q.as_posix().strip("/")
            d = "" if d in (".", "") else d
            if d not in self.img_dirs:
                self.img_dirs.append(d)
        t = cfg.get("typst") if isinstance(cfg.get("typst"), dict) else {}
        self.user_macros = t.get("macros") or {}
        self.user_envs = t.get("environments") or {}
        self.pr = nd.Protector()
        self.stubs = {}          # 이름 -> 정의 줄
        self.labels = set()
        self.assets = set()
        self.wraps = []          # wrap 그림: (정렬, #figure/#image 코드)
        self.fetch = False       # --fetch-images
        self.raw_blocks = set()  # ```{=typst} 의 내용
        self.warned = set()
        self.macro_re = nd.build_macro_re(cfg)
        self.refcite_re = nd.build_refcite_re(cfg)
        self.refcite_raw_re = nd.build_refcite_re(cfg, with_rawopt=True)
        self.bib = None          # bibliography: 계획(nd.resolve_bibliography)
        self.bibkeys = set()     # .bib 파일에서 읽은 키
        self.bibdb = {}          # 키 -> (종류, 필드)
        self.citedkeys = []      # 인용한 키(처음 나온 차례)
        self.bibclean = None     # 정리해서 쓸 .bib 의 (파일 이름, 내용)
        self.cited = False       # [@키] 가 하나라도 있었는가
        self.bundled = set()     # 변환기가 가진 csl/ 의 CSL 파일 중 쓴 것

    def warn(self, msg):
        if msg not in self.warned:
            self.warned.add(msg)
            print("경고: " + msg, file=sys.stderr)

    def stub(self, name, line):
        self.stubs.setdefault(name, line)


# ── 매크로 ────────────────────────────────────────────────────
_WRAP = {"textbf": "strong", "emph": "emph", "textit": "emph", "textsl": "emph",
         "textsf": "sans", "textsc": "smallcaps", "underline": "underline", "uline": "underline",
         "sout": "strike", "textsuperscript": "super", "textsubscript": "sub",
         "dotemph": "dotemph", "footnote": "footnote", "thanks": "footnote"}
_TEXT = {"LaTeX": "LaTeX", "TeX": "TeX", "XeLaTeX": "XeLaTeX", "LuaLaTeX": "LuaLaTeX",
         "AmS": "AmS", "ldots": "…", "dots": "…", "obldots": "……", "textemdash": "—", "textendash": "–",
         "expldash": "—", "textwon": "₩", "texteuro": "€", "textyen": "¥", "textdegree": "°",
         "textcelsius": "℃", "textbackslash": "\\", "S": "§", "copyright": "©"}
_CODE = {"newpage": "#pagebreak(weak: true)", "clearpage": "#pagebreak(weak: true)",
         "cleardoublepage": "#pagebreak(weak: true)", "pagebreak": "#pagebreak(weak: true)",
         "bigskip": "#v(12pt)", "medskip": "#v(6pt)", "smallskip": "#v(3pt)",
         "quad": "#h(1em)", "qquad": "#h(2em)", "noindent": "", "par": "#parbreak()",
         "newline": "#linebreak()", "linebreak": "#linebreak()", "printindex": "#printindex()",
         "tableofcontents": "#toc()",
         "listoffigures": "#lof()",
         "listoftables": "#lot()",
         "asterism": "#asterism"}
_DROP = {"pagestyle", "thispagestyle", "markboth", "markright", "frontmatter", "mainmatter",
         "backmatter", "centering", "raggedright", "relax", "protect", "indent", "vfill",
         "setcounter", "addtocounter", "setlength", "addcontentsline", "phantomsection",
         "smaller", "larger", "small", "large", "normalsize", "bfseries", "itshape"}
_JOSA = {"은": ("은", "는"), "는": ("은", "는"), "이": ("이", "가"), "가": ("이", "가"),
         "을": ("을", "를"), "를": ("을", "를"), "과": ("과", "와"), "와": ("과", "와"),
         "으로": ("으로", "로"), "로": ("으로", "로")}


def split_macro(tok):
    m = re.match(r"\\([A-Za-z\uAC00-\uD7A3]+)(\*?)", tok)
    if not m:
        return None, [], []
    i, opts, args = m.end(), [], []
    while i < len(tok):
        if tok[i] not in "[{":
            break
        inner, j = braces(tok, i, tok[i], "]" if tok[i] == "[" else "}")
        if inner is None:
            break
        (opts if tok[i] == "[" else args).append(inner)
        i = j
    return m.group(1), opts, args


def josa(name, before, ctx):
    """조사 매크로 \\는 등: 바로 앞 글자의 받침을 보고 고른다. 참조 뒤면 Typst 에서 고른다."""
    closed, open_ = _JOSA[name]
    m = re.search(r"\[(#|E:|F:|T:)([^\[\]]+)\]\s*$", before)
    if m:
        return call("josaref", lab(m.group(2)), qs(closed), qs(open_))
    tail = re.sub(r"[\]\)\}\*_\^\"'`$|\s]+$", "", before)
    ch = tail[-1:] or " "
    if "가" <= ch <= "힣":
        jong = (ord(ch) - 0xAC00) % 28
    else:
        jong = 8 if ch in "178lr" else (1 if ch in "036mn" else 0)
    has = jong != 0 and not (closed == "으로" and jong == 8)
    return (closed if has else open_) + END


def macro(tok, ctx, before):
    if tok in ("\\\\",):
        return "#linebreak()" + END
    if tok in ("\\,", "\\;"):
        return "#h(0.17em)" + END
    if len(tok) == 2 and tok[1] in "%&#_{}":
        return esc(tok[1])
    if tok.startswith("\\") and tok[1:] in _JOSA:
        return josa(tok[1:], before, ctx)
    name, opts, args = split_macro(tok)
    if name is None:
        ctx.warn("옮기지 못한 매크로: %s" % tok)
        return ""
    if name in ctx.user_macros:
        return call(str(ctx.user_macros[name]), *[qs(o) for o in opts],
                    *["[%s]" % finish(inline(a, ctx)) for a in args])
    if name in _WRAP and args:
        return call(_WRAP[name], body=inline(args[-1], ctx))
    if name == "texttt" and args:
        return call("raw", qs(args[0]))
    if name in _TEXT:
        return esc(_TEXT[name]) + END
    if name == "hologo" and args:
        return esc({"plainTeX": "plain TeX", "LaTeX": "LaTeX", "TeX": "TeX"}.get(args[0], args[0])) + END
    if name == "today":
        return "#today" + END
    if name == "fancybreak":
        return "#asterism" + END
    if name in _CODE:
        return _CODE[name] + END
    if name in _DROP:
        return ""
    if name == "label" and args:
        return "#metadata(none) <%s>" % label_name(args[0])
    if name in ("ref", "pageref", "eqref", "nameref", "titleref") and args:
        fn = {"ref": "nref", "pageref": "pref", "eqref": "eqref"}.get(name, "tref")
        return call(fn, lab(args[0]))
    if name == "url" and args:
        return call("link", qs(args[0]))
    if name == "href" and len(args) >= 2:
        return call("link", qs(args[0]), body=inline(args[1], ctx))
    # 모르는 매크로: 마지막 인자만 통과시키는 임시 정의를 만든다
    fn = "tex-" + name
    ctx.stub(fn, '#let %s(..a) = a.pos().at(-1, default: [])' % fn)
    ctx.warn("모르는 매크로 \\%s → %s (<원고>_style.typ 에서 정의할 수 있습니다)" % (name, fn))
    return call(fn, *[qs(o) for o in opts], *["[%s]" % finish(inline(a, ctx)) for a in args])


# ── 인라인 ────────────────────────────────────────────────────
# raw 스팬 `...`{=포맷} 과 raw 펜스 ```{=포맷} 에서 이 출력이 받는 포맷.
# LaTeX 쪽의 raw_inline_formats 와 별개이며, 다른 포맷은 통째로 버린다.
RAW_FORMATS = ("typst",)


def code_spans(text, ctx, P):
    def sub(m):
        body, raw = m.group(2), m.group(3)
        if raw is not None:
            if raw.lower() not in RAW_FORMATS:
                return P("")
            if len(body) >= 2 and body[0] == body[-1] == " " and body.strip():
                body = body[1:-1]
            # `#이름` `#f(..)` 뒤에 ( [ . ; 가 오면 Typst 가 이어 읽으므로 표지를 단다
            return P(body + (END if re.match(r"#.*[\w)\]]$", body) else ""))
        if len(body) >= 2 and body[0] == body[-1] == " " and body.strip():
            body = body[1:-1]
        return P(call("raw", qs(body)))
    return re.sub(r"(?<!\\)(`+)(?!`)(.+?)(?<!`)\1(?!`)(?:\{=([A-Za-z0-9_+-]+)\})?", sub, text)


def note(body, tag, ctx):
    tag = (tag or "").strip()
    spec = nd._parse_note_tag(tag, ctx.cfg) if tag and hasattr(nd, "_parse_note_tag") else None
    if isinstance(spec, dict):
        tag = spec["kind"]
    # markonly/textonly 는 LaTeX 의 \footnotemark/\footnotetext 짝이다(상자 안 용어 칸 따위에서 본문이 사라지는 문제 때문).
    # Typst 의 footnote 는 어디서나 본문이 살아 있으므로 markonly 한 곳에서 번호와 본문을 함께 내고,
    # textonly 는 낼 것이 없다 — 본문은 처리하지도 않는다(색인·라벨 같은 부작용이 겹치지 않게).
    if tag == "textonly":
        return ""
    if tag == "markonly":
        tag = ""
    if isinstance(body, nd.BlockNote):
        inner = blocks(str(body).split("\n"), ctx)
    else:
        inner = inline(body, ctx)
    fn = {"": "footnote", "default": "footnote", "side": "note-side", "sidepar": "note-side",
          "sidebar": "note-side", "page": "note-page"}.get(tag, "footnote")
    return call(fn, body=ctx.pr.restore(inner))


def _bare(v):
    v = (v or "").strip().strip("\"'")
    while v.startswith("{") and v.endswith("}"):
        v = v[1:-1].strip()
    return v


def _length(v):
    v = _bare(v)
    m = re.fullmatch(r"([0-9.]*)\s*\\(?:line|text|column)width", v)
    if m:
        return "%g%%" % (float(m.group(1) or 1) * 100)
    return v if re.fullmatch(r"[0-9.]+(cm|mm|in|pt|em)", v) else None


def _image_file(path, ctx):
    """그림 파일의 (원고 폴더 기준) 경로. 없으면 None.

    URL 은 ndhmd4tex 와 같은 _images/ 캐시를 쓰고, --fetch-images 일 때만 받는다.
    """
    if nd.is_image_url(path):
        try:
            local = (nd.fetch_image if ctx.fetch else nd.cached_image)(path, ctx.base_dir)
        except nd.ImageError as e:
            ctx.warn(str(e))
            return None
        if local is None:
            ctx.warn("URL 그림이 _images/ 에 없어 빈 상자로 둡니다(--fetch-images): %s" % path)
            return None
        return Path(local).relative_to(ctx.base_dir).as_posix()
    found = next((("%s/%s%s" % (d, path, x) if d else path + x)
                  for d in ctx.img_dirs
                  for x in ("", ".png", ".jpg", ".jpeg", ".svg", ".pdf")
                  if (ctx.base_dir / d / (path + x)).is_file()), None)
    if found is None:
        ctx.warn("그림 파일이 없어 빈 상자로 둡니다: %s" % path)
    return found


def _dbl(attrs):
    """dblfloat(단독 키 또는 dblfloat=true)가 켜졌는가. ndhmd4tex 0.30.0 이상이 attrs 에 넣어 준다."""
    v = attrs.get("dblfloat")
    return "dblfloat" in attrs and str(v).strip().strip("{}\"").lower() not in ("false", "no", "off", "0")


def _dblwrap(out):
    return "#dblfloat[\n%s\n]" % out.strip()


def figure(caption, path, attrs, ctx):
    found = _image_file(path, ctx)
    width, height = _length(attrs.get("width")), _length(attrs.get("height"))
    args = (["width: " + width] if width else []) + (["height: " + height] if height else [])
    if found is not None:
        ctx.assets.add(found)
        img = "image(%s)" % ", ".join([qs(found)] + args)
    else:
        label = "URL 그림 없음" if nd.is_image_url(path) else path
        box = args if len(args) == 2 else args + (["width: %s * 1.2" % height] if height and not width
                                                  else ["height: 4cm"] if not height else [])
        img = "rect(%s, align(center + horizon, text(size: 0.8em, %s)))" % (", ".join(box), qs(label))
    if "inline" in attrs:
        return "#box(%s)%s" % (img, END)

    # 대체텍스트: 있으면 figure+캡션, "" 이면 캡션 없는 figure, 비면 그림만.
    # 비어 있어도 caption= 을 주면 번호가 붙는 캡션을 단다.
    alt = caption.strip()
    text = _bare(attrs.get("caption")) if not alt else ("" if alt == '""' else alt)
    cap = finish(ctx.pr.restore(inline(text, ctx))) if text else ""
    if alt or cap:
        out = "#figure(%s%s)" % (img, ", caption: [%s]" % cap if cap else "")
    else:
        out = "#" + img
    label = _bare(attrs.get("label"))
    if label:
        name = label_name(label)
        ctx.labels.add(name)
        out += " <%s>" % name
    else:
        out += END
    if _dbl(attrs):
        if "wrap" in attrs or not (alt or cap):
            ctx.warn("dblfloat 는 대체텍스트가 있는 띄우는 그림에만 쓰입니다. 무시합니다.")
        else:
            out = _dblwrap(finish(ctx.pr.restore(out)))
    if "wrap" in attrs:
        spec = _bare(attrs.get("wrapspec")) or "r"      # wrapstuff 의 기본은 오른쪽
        side = spec.split(",")[0].strip()
        if side not in ("l", "r") or "," in spec:
            ctx.warn("wrapspec 은 l/r 만 옮깁니다: %s" % spec)
        ctx.wraps.append(("left" if side == "l" else "right", finish(ctx.pr.restore(out))))
        return "%d" % (len(ctx.wraps) - 1)
    return out


def link(shown, url, ctx):
    """[글](url), [글][라벨] 공통. #라벨 은 문서 안 링크, 글이 비면 주소를 보인다."""
    if url.startswith("#"):
        target, body = lab(url[1:]), shown or url[1:]
    else:
        target, body = qs(url), shown
    if not body.strip():
        return call("link", target)
    return call("link", target, body=inline(body, ctx))


_CITE_FORM = {"@": None, "@p:": None, "@t:": "prose", "@a:": "author", "@y:": "year"}


def _bib_label(k):
    return "<%s>" % k if re.fullmatch(r"[\w:.-]+", k) else "label(%s)" % qs(k)


def cite(prefix, keys, raw, ctx):
    """[@키], [@p:키], [@t:키] … 를 Typst 의 cite 로. raw 는 {rawopt="[앞][뒤]"} 의 값."""
    keys = [k.strip() for k in keys.split(",") if k.strip()]
    if ctx.bib is None:
        ctx.warn("bibliography: 가 없어 문헌 인용을 글자 그대로 둡니다: %s" % ", ".join(keys))
        return esc("[%s]" % ", ".join(keys))
    ctx.cited = True
    supp = None
    if raw:
        raw = raw.strip().strip("\"'")
        parts = re.findall(r"\[([^\]]*)\]", raw)
        if len(parts) >= 2:
            ctx.warn("인용의 앞말(%s)은 Typst 의 cite 에 자리가 없어 뺍니다. 뒷말만 supplement 로 옮깁니다." % parts[0])
        supp = (parts[-1] if parts else raw).replace("~", "\u00a0").strip() or None
    out = []
    for i, k in enumerate(keys):
        if ctx.bibkeys and k not in ctx.bibkeys:
            ctx.warn("문헌 키 '%s' 이(가) .bib 에 없습니다." % k)
            out.append(esc("[%s?]" % k))
            continue
        if k not in ctx.citedkeys:
            ctx.citedkeys.append(k)
        args = [_bib_label(k)]
        form = _CITE_FORM.get(prefix)
        if form:
            args.append("form: %s" % qs(form))
        if supp and i == len(keys) - 1:
            args.append("supplement: [%s]" % esc(supp))
        out.append("#cite(%s)%s" % (", ".join(args), END))
    return "".join(out)


def refcite(prefix, key, ctx, raw=None):
    tmpl = str(ctx.cfg["refcite"].get(prefix, ""))
    if prefix.startswith("@"):
        return cite(prefix, key, raw, ctx)
    if "pageref" in tmpl:
        return call("pref", lab(key))
    if "eqref" in tmpl:
        return call("eqref", lab(key))
    if "titleref" in tmpl or "nameref" in tmpl:
        return call("tref", lab(key))
    pre = (call("nlabel", qs("figure")) + " " if "figurename" in tmpl
           else call("nlabel", qs("table")) + " " if "tablename" in tmpl else "")
    return pre + call("nref", lab(key))


def index_entry(shown, term, ctx):
    path, keys = [], []
    for part in term.split("|")[0].split("!"):
        k, _, v = part.partition("@")
        keys.append(k.strip())
        path.append((v or k).strip())
    arr = lambda xs: "(%s,)" % ", ".join(qs(x) for x in xs)
    mark = "#idx(%s, key: %s)%s" % (arr(path), arr(keys), END)
    return (finish(ctx.pr.restore(inline(shown, ctx))) if shown else "") + mark


def inline(text, ctx):
    local = nd.Protector()
    P = local.protect
    text = text.replace(BR, P("#linebreak()" + END))

    # 수식 -> 코드 -> 그림 속성 -> 매크로 순서
    def math(m):
        s = m.group(0)
        if s == "\\$":
            return P(esc("$"))
        inner = s[1:-1] if s.startswith("$") else s[2:-2]
        return P(call("m", qs(" ".join(fix_math(inner, ctx).split()))))
    text = code_spans(text, ctx, P)
    # \verb|...| (구분 문자는 아무 것이나)
    text = re.sub(r"\\verb\*?([^\w\s*])(.*?)\1", lambda m: P(call("raw", qs(m.group(2)))), text)
    text = nd.INLINE_MATH_RE.sub(math, text)

    raw_attrs = {}

    def stash(m):
        if not m.group(3):
            return m.group(0)
        key = "\uE050%d\uE051" % len(raw_attrs)
        raw_attrs[key] = m.group(3)
        a, b = m.start(3) - m.start(0), m.end(3) - m.start(0)
        return m.group(0)[:a] + key + m.group(0)[b:]
    # rawopt 가 붙은 인용은 [앞][뒤] 가 링크 참조처럼 보이므로 맨 먼저 처리한다
    text = ctx.refcite_raw_re.sub(lambda m: P(refcite(m.group(1), m.group(2), ctx, m.group(3))), text)
    text = nd.FIGURE_RE.sub(stash, text)
    text = nd.FIGURE_REF_RE.sub(stash, text)

    # ksvqt 의 \<n ... >
    text = re.sub(r"\\<(\d?)([^<>]*)>",
                  lambda m: P(call("vqt", qs(m.group(1)), body=inline(m.group(2).strip(), ctx))), text)
    # TeX 식 따옴표 ``…'' / `…'
    text = re.sub(r"``(.+?)''", lambda m: "\u201c%s\u201d" % m.group(1), text)
    snapshot = text
    text = ctx.macro_re.sub(lambda m: P(macro(m.group(0), ctx, snapshot[:m.start()])), text)
    text = nd.INLINE_LABEL_RE.sub(lambda m: P("#metadata(none) <%s>" % label_name(m.group(1))), text)

    text = nd.FIGURE_RE.sub(lambda m: P(figure(
        m.group(1), m.group(2), nd.parse_figure_attrs(raw_attrs.get(m.group(3), m.group(3))), ctx)), text)

    def figure_ref(m):
        defn = ctx.cfg.get("_refdefs", {}).get(m.group(2))
        if defn is None:
            ctx.warn("정의되지 않은 참조 [%s] 를 그림에 썼습니다." % m.group(2))
            return P(esc(m.group(0)))
        path, _, rest = defn.partition(" ")
        attrs = nd.parse_figure_attrs(rest.strip())
        # 정의 줄의 속성은 기본값, 사용처의 {..} 가 이긴다
        use = raw_attrs.get(m.group(3), m.group(3)) or ""
        for k, v in nd.parse_figure_attrs(use).items():
            if v == "":
                attrs.pop(k, None)
            else:
                attrs[k] = v
        return P(figure(m.group(1), path, attrs, ctx))
    text = nd.FIGURE_REF_RE.sub(figure_ref, text)

    def link_ref(m):
        defn = ctx.cfg.get("_refdefs", {}).get(m.group(2))
        if defn is None:
            ctx.warn("정의되지 않은 참조 [%s] 를 링크에 썼습니다." % m.group(2))
            return P(esc(m.group(0)))
        return P(link(m.group(1), defn.split()[0], ctx))
    text = nd.LINK_REF_RE.sub(link_ref, text)
    text = nd.LINK_RE.sub(lambda m: P(link(m.group(1), m.group(2), ctx)), text)
    text = nd.INLINE_FOOTNOTE_TAG_RE.sub(lambda m: P(note(m.group(1), m.group(2), ctx)), text)

    def footref(m):
        body = ctx.cfg.get("_footnotes", {}).get(m.group(1))
        return P(note(body if body is not None else m.group(1), m.group(2), ctx))
    text = nd.FOOTNOTE_REF_TAG_RE.sub(footref, text)
    text = ctx.refcite_re.sub(lambda m: P(refcite(m.group(1), m.group(2), ctx)), text)

    def index(m):
        shown = m.group(1) or ""
        term = m.group(2) or shown
        return P(index_entry(shown, term, ctx))

    # 서식 규칙은 소스 줄 경계를 넘지 못한다(ndhmd4tex 0.36.0): 줄 경계 표지 \x02 앞에 개행을 두어 `.` 이 걸리지 않게 한다
    text = text.replace("\x02", "\n\x02")
    # 강조 표지를 색인보다 먼저: **[[용어]]** 처럼 겹친 것은 안쪽을 다시 처리한다
    for rule in list(ctx.cfg.get("extra_inline") or []) + list(ctx.cfg["inline"]):
        name = str(rule.get("name", "inline"))

        def apply(m, name=name, rule=rule):
            groups = [g or "" for g in m.groups()] or [m.group(0)]
            groups = [g.replace("\n\x02", "") for g in groups]
            bodies = [finish(local.restore(inline_keep(g, ctx))) for g in groups]
            if name == "bold_italic":
                return P(call("strong", body="#emph[%s]%s" % (bodies[0], END)))
            fn = {"bold": "strong", "italic": "emph", "strike": "strike", "sans": "sans",
                  "emphdot": "dotemph"}.get(name)
            if name == "sans_bold":
                return P(call("sans", body="#strong[%s]%s" % (bodies[0], END)))
            if fn is None:
                t = re.match(r"\\([A-Za-z]+)", str(rule.get("template", "")))
                fn = t.group(1) if t else "span-" + name
                ctx.stub(fn, "#let %s(..a) = a.pos().at(-1, default: [])" % fn)
            return P(call(fn, *["[%s]" % b for b in bodies[:-1]], body=bodies[-1]))

        def inline_keep(g, ctx, local=local):
            # 이미 자리표시자가 섞인 조각: 남은 색인·따옴표만 처리한다
            return plain_text(nd.INDEX_RE.sub(index, g), ctx, local)
        try:
            text = re.sub(rule["pattern"], apply, text)
        except re.error:
            ctx.warn("인라인 규칙 '%s' 의 pattern 을 읽지 못했습니다." % name)
    text = text.replace("\n\x02", "")          # 줄 경계 표지를 되돌린다(앞의 공백 하나가 남는다)
    text = nd.INDEX_RE.sub(index, text)
    return local.restore(plain_text(text, ctx, local)).replace("\x02", "")


def plain_text(text, ctx, local):
    """남은 평문: 대시·따옴표·줄임표·물결표를 바꾸고 이스케이프한다."""
    P = local.protect
    text = re.sub(r"(?<!-)---(?!-)", lambda m: P("—"), text)
    text = re.sub(r"(?<!-)--(?!-)", lambda m: P("–"), text)
    text = nd.ESCAPED_QUOTE_RE.sub(lambda m: P(esc(m.group(1))), text)
    text = nd.convert_smart_quotes(text, ("\u201c", "\u201d", "\u2018", "\u2019"), lambda s: P(esc(s)),
                                   cjk_only=nd.quotes_cjk_only(ctx.cfg),
                                   fallback=("\u201c", "\u201d", "\u2018", "\u2019"))
    text = text.replace("...", P("…"))
    text = re.sub(r"\\~", lambda m: P("～"), text)
    text = text.replace("~", P("~"))          # Typst 에서도 줄바꿈 없는 공백
    return esc(text)


# ── 블록 ──────────────────────────────────────────────────────
def join_lines(first, rest):
    segs = [first] + list(rest)
    out = ""
    for i, seg in enumerate(segs):
        s = seg.strip()
        out += s
        if i < len(segs) - 1:
            out += "\n" if nd._BLOCK_PLACEHOLDER_ONLY_RE.match(s) else (BR if seg.endswith("  ") else " ") + "\x02"   # \x02: 소스 줄 경계
    return out


_WRAP_MARK = re.compile("\uE070(\\d+)\uE071")


def para(text, ctx):
    out = finish(ctx.pr.restore(inline(text, ctx)))
    m = _WRAP_MARK.search(out)
    if not m:
        return out
    side, fig = ctx.wraps[int(m.group(1))]
    before, after = out[:m.start()].strip(), _WRAP_MARK.sub(
        lambda x: ctx.wraps[int(x.group(1))][1], out[m.end():]).strip()
    if not after:
        ctx.warn("wrap 그림 뒤에 같은 문단의 글이 없어 둘러싸지 않습니다.")
        return (before + "\n\n" + fig).strip()
    if before:
        ctx.warn("wrap 그림이 문단 중간에 있어 그 자리에서 문단이 나뉩니다.")
    ctx.stub("wrap-content", '#import "@preview/wrap-it:0.1.1": wrap-content')
    wrapped = "#wrap-content(\n  [%s],\n  align: top + %s,\n  column-gutter: 1em,\n)[\n%s\n]" % (
        fig, side, after)
    return (before + "\n\n" + wrapped).strip()


def kind_of(b, ctx):
    first = b[0]
    if nd.ENV_OPEN_RE.match(first):
        return "env"
    if len(b) == 1:
        if nd.HEADING_RE.match(first):
            return "heading"
        if nd.HR_STAR_RE.match(first):
            return "asterism"
        if nd.HR_DASH_RE.match(first):
            return "hr"
        if nd._PH_RE.fullmatch(first.strip()):
            return "placeholder"
    if nd.LIST_ESCAPE_UL_RE.match(first) or nd.LIST_ESCAPE_OL_RE.match(first):
        return "para"
    if nd.UL_RE.match(first) or nd.OL_RE.match(first) or nd.desc_match(first, ctx.cfg):
        return "list"
    if nd.QUOTE_RE.match(first):
        return "quote"
    if nd._is_grid_table(b):
        try:
            nd.parse_grid_table(b)
            return "grid"
        except nd.GridTableError as e:
            ctx.warn("grid 표를 해석하지 못했습니다: %s" % e)
            return "para"
    if len(b) >= 2 and "|" in first and nd.TABLE_SEP_RE.match(b[1]):
        return "table"
    return "para"


# 이것으로 끝나는 문단 뒤의 문단은 Typst 가 "이어지는 문단"으로 보지 않는다
_BLOCKISH = ("#figure(", "#wrap-content(", "#image(", "#rect(", "#pagebreak(", "#v(")


# raw Typst 블록이 이런 줄로 시작하는 것을 담으면 블록 요소를 내놓는다고 본다
_RAW_BLOCKISH = re.compile(
    r"(?m)^#(?:figure|table|grid|block|align|rect|line|image|quote|columns|stack|pad|v|pagebreak)\b")


def blocks(lines, ctx):
    bl = []
    for b, mark in nd.split_blocks(lines):
        b = nd.apply_scope_markers(b, ctx.cfg)
        if b:
            bl.append((b, mark))
    out, i = [], 0
    need_indent = False
    while i < len(bl):
        b, mark = bl[i]
        k = kind_of(b, ctx)
        if k == "para":
            piece = para(join_lines(b[0], b[1:]), ctx)
            while mark in nd._JOINS and i + 1 < len(bl) and kind_of(bl[i + 1][0], ctx) == "para":
                nxt = bl[i + 1][0]
                glue = " #linebreak()\n" if mark == nd.JOIN_BR else ""
                piece += glue + para(join_lines(nxt[0], nxt[1:]), ctx)
                i += 1
                mark = bl[i][1]
        elif k == "heading":
            piece = heading(b[0], ctx)
        elif k == "env":
            piece = environment(b, ctx)
        elif k == "list":
            piece = lst(b, ctx)
        elif k == "quote":
            inner = [nd.QUOTE_RE.match(x).group(1) if nd.QUOTE_RE.match(x) else x for x in b]
            piece = "#env-quote[\n%s\n]" % blocks(inner, ctx)
        elif k == "table":
            piece = pipe_table(b, ctx)
        elif k == "grid":
            piece = grid_table(b, ctx)
        elif k == "asterism":
            piece = "#asterism"
        elif k == "hr":
            piece = "#hrule"
        else:
            piece = ctx.pr.restore(b[0].strip())
        if piece.strip():
            blockish = any(x.startswith(_BLOCKISH) for x in piece.strip().split("\n"))
            if (k == "para" and need_indent and not piece.lstrip().startswith(_BLOCKISH)
                    and not any(r and piece.lstrip().startswith(r) for r in ctx.raw_blocks)):
                piece = "#parindent; " + piece
            # 앞이 블록이고 빈 줄(또는 제목)로 떨어져 있으면 다음 문단을 들여 쓴다
            if k == "placeholder" and piece.strip() in ctx.raw_blocks:
                # #set #let 만 담은 raw 블록은 앞뒤 문단의 관계를 바꾸지 않는다
                if _RAW_BLOCKISH.search(piece):
                    need_indent = mark is True
            else:
                need_indent = (k != "para" or blockish) and (mark is True or k == "heading")
            out.append(piece)
            # 빈 줄 없이 이어진 블록은 새 문단이 아니다
            out.append("\n\n" if mark is True or k == "heading" else "\n")
        i += 1
    return "".join(out).rstrip()


def heading(line, ctx):
    m = nd.HEADING_RE.match(line)
    level = len(m.group(1))
    attrs = nd.parse_heading_attrs(m.group(3))
    title = para(m.group(2).strip(), ctx)
    # toplevel: part 이면 `#` 은 \part, `##` 은 \chapter(= Typst 의 1단계), … 한 단계씩 당겨 옮긴다.
    if str(ctx.meta.get("toplevel") or "") == "part":
        if level == 1:
            out = "#part[%s]" % title
            if attrs.get("label"):
                name = label_name(attrs["label"])
                ctx.labels.add(name)
                out += " <%s>" % name
            return out
        level -= 1
    if attrs.get("unnumbered"):
        out = "#heading(level: %d, numbering: none)[%s]" % (level, title)
    else:
        out = "%s %s" % ("=" * level, title)
    if attrs.get("label"):
        name = label_name(attrs["label"])
        ctx.labels.add(name)
        out += " <%s>" % name
    return out


def lst(lines, ctx):
    items = []
    for line in lines:
        ul, ol = nd.UL_RE.match(line), nd.OL_RE.match(line)
        desc = None if (ul or ol) else nd.desc_match(line, ctx.cfg)
        if ul or ol:
            _o, content, _s = nd._extract_brace_option(ul.group(2) if ul else ol.group(3))
            items.append([len((ul or ol).group(1)), content, [], None, "- " if ul else "+ "])
        elif desc:
            indent, term, content = desc
            _o, content, _s = nd._extract_brace_option(content)
            items.append([indent, content, [], term.strip(), "/ "])
        elif items:
            items[-1][2].append(line)
    if not items:
        return ""
    levels = []
    out = []
    for indent, content, cont, term, marker in items:
        while levels and indent < levels[-1]:
            levels.pop()
        if not levels or indent > levels[-1]:
            levels.append(indent)
        pad = "  " * (len(levels) - 1)
        body = para(join_lines(content, cont), ctx).replace("\n", "\n" + pad + "  ")
        if term is not None:
            body = "%s: %s" % (para(term, ctx), body)
        out.append(pad + marker + body)
    return "\n".join(out)


_TABLE_STYLES = ("booktabs", "plain", "modern")
_NINECOLORS = ("red", "orange", "yellow", "lime", "green", "teal", "cyan", "azure",
               "blue", "violet", "magenta", "rose", "gray")


def table_style(attrs, ctx):
    """표 속성 style= 이나 mapping 의 tablestyle 에서 (모양, 색). `modern+azure` 처럼 색은 modern 에서만.
    ndhmd4tex 0.40.0 의 _table_style 과 같은 규칙이다(그 함수는 경고를 내다 멈추는 곳이 있어 따로 읽는다)."""
    raw = attrs.get("style") or ctx.cfg.get("tablestyle") or "booktabs"
    raw = str(raw).strip().strip("\"'").lower()
    name, _, color = raw.partition("+")
    name, color = name.strip(), color.strip()
    if name not in _TABLE_STYLES:
        ctx.warn("표 모양 '%s' 을(를) 모릅니다(%s). booktabs 로 처리합니다." % (raw, ", ".join(_TABLE_STYLES)))
        return "booktabs", "cyan"
    if color and name != "modern":
        ctx.warn("표 모양 '%s' 의 색은 modern 에서만 쓸 수 있습니다. 무시합니다." % raw)
        color = ""
    if color and color not in _NINECOLORS:
        ctx.warn("색 '%s' 은(는) ninecolors 의 색이 아닙니다(%s). cyan 으로 처리합니다." % (color, ", ".join(_NINECOLORS)))
        color = ""
    return name, (color or "cyan")


def table_wrap(cells_src, ncols, aligns, attrs, ctx, nrows=0, header=1):
    names = {"l": "left", "c": "center", "r": "right"}
    al = ", ".join(names.get(a, "left") for a in aligns)
    style, color = table_style(attrs, ctx)
    tbl = ('ndhmd-table(\n  style: "%s", color: "%s", header: %d, rows: %d,\n  columns: %d,\n  align: (%s,),\n%s\n)'
           % (style, color, header, nrows, ncols, al, cells_src))
    cap = attrs.get("caption")
    label = attrs.get("label")
    if not cap and not label:
        if _dbl(attrs):
            ctx.warn("dblfloat 는 캡션이나 라벨이 있는 표에만 쓰입니다. 무시합니다.")
        return "#align(center, %s)" % tbl
    out = "#figure(%s%s)" % (tbl, ", caption: [%s]" % para(cap.strip("\"'"), ctx) if cap else "")
    if label:
        name = label_name(label.strip("\"'"))
        ctx.labels.add(name)
        out += " <%s>" % name
    return _dblwrap(out) if _dbl(attrs) else out


def pipe_table(lines, ctx):
    rows = [x.strip() for x in lines if x.strip()]
    attrs = {}
    if len(rows) >= 3:
        m = nd._TABLE_ATTR_LINE_RE.match(rows[-1])
        if m:
            attrs, rows = nd.parse_figure_attrs(m.group(1)), rows[:-1]
    header = nd._split_table_row(rows[0])
    n = len(header)
    aligns = ["c" if c.startswith(":") and c.endswith(":") else "r" if c.endswith(":") else "l"
              for c in nd._split_table_row(rows[1])]
    aligns = (aligns + ["l"] * n)[:n]
    cells = ["  table.header(%s)," % ", ".join("[%s]" % para(h, ctx) for h in header)]
    for r in rows[2:]:
        row = (nd._split_table_row(r) + [""] * n)[:n]
        cells.append("  " + " ".join("[%s]," % para(c, ctx) for c in row))
    return table_wrap("\n".join(cells), n, aligns, attrs, ctx, nrows=len(rows) - 1, header=1)


def grid_table(b, ctx):
    tbl, attr = nd.parse_grid_table(b)
    attrs = nd.parse_figure_attrs(nd._TABLE_ATTR_LINE_RE.match(attr).group(1)) if attr else {}
    hrows = int(tbl.get("header_rows") or 0)
    head, cells = [], []
    for cl in sorted(tbl["cells"], key=lambda c: (c["row"], c["col"])):
        body = "#parbreak()".join(para(p, ctx) for p in cl["paras"])
        span = []
        if cl["cs"] > 1:
            span.append("colspan: %d" % cl["cs"])
        if cl["rs"] > 1:
            span.append("rowspan: %d" % cl["rs"])
        one = "table.cell(%s)[%s]," % (", ".join(span), body) if span else "[%s]," % body
        (head if cl["row"] < hrows else cells).append("  " + one)
    if head:
        cells.insert(0, "  table.header(\n" + "\n".join(head) + "\n  ),")
    return table_wrap("\n".join(cells), tbl["ncols"], tbl["aligns"], attrs, ctx, nrows=tbl["nrows"], header=hrows)


_TYPST_NUM = {"arabic": "1", "lalpha": "a", "ualpha": "A", "lroman": "i", "uroman": "I",
              "gana": "가", "jaso": "ㄱ", "onum": "①", "pnum": "⑴"}


def _num_pattern(style, delim):
    """머릿표 스타일과 구분 스타일을 Typst 의 numbering 패턴으로(예: a. / (1) / 가.)."""
    sym = _TYPST_NUM[style]
    return {"period": sym + ".", "rparen": sym + ")", "both": "(" + sym + ")", "none": sym}[delim]


def _nd_has(fn_name, param):
    """ndhmd4tex 의 함수가 그 매개변수를 받는가(옛 판과 새 판을 함께 지원하려고)."""
    import inspect
    fn = getattr(nd, fn_name, None)
    if fn is None:
        return False
    try:
        return param in inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return False


def labeled_env(inner, ctx, name, attrs, depth=0, method=None, period=True):
    """:::{enumerate}/:::{itemize} 안이 목록 하나뿐이면 #enum/#list 로 낸다(ndhmd4tex 0.33.0~0.35.2).
    환경 안에서만 a. A. i. I. (1) 1) 가. ㄱ. ① ⑴ 머릿표를 알아본다. method=short 에서는
    `가나다.` 같은 자유 라벨도 머릿표다. 아니면 None."""
    if not hasattr(nd, "_parse_labeled_list"):
        return None
    if depth == 0:
        method = str(attrs.get("method") or ctx.cfg.get("enum_method") or "enum").lower()
        if method == "enumerate":
            method = "enum"
        if method not in ("enum", "short", "enumitem"):
            ctx.warn("method=%r 를 모릅니다(enum, short, enumitem). enum 으로 처리합니다." % method)
            method = "enum"
        period = str(attrs.get("period", "true")).lower() not in ("false", "0", "no", "off")
    free = method == "short" and _nd_has("_parse_labeled_list", "free")
    kw = {}
    if free:
        kw["free"] = True
    if _nd_has("_parse_labeled_list", "lenient"):
        kw["lenient"] = depth == 0          # 환경 바로 안에서만: 빈 줄 뒤의 들여쓰지 않은 내용(표 등)도 직전 항목에 속한다
    P = nd._parse_labeled_list(inner, name if depth == 0 else None, **kw)
    if P is None:
        return None
    kind, style, delim, start, items = P["kind"], P["style"], P["delim"], P["start"], P["items"]
    if kind == "enumerate" and style in ("onum", "pnum") and method == "enum":
        # ndhmd4tex 와 같게: method=enum 에서는 ①/⑴ 를 목록으로 바꾸지 않는다.
        ctx.warn("①/⑴ 머릿표는 method=short 또는 method=enumitem 에서만 목록이 됩니다. "
                 "method=enum 에서는 목록으로 바꾸지 않습니다.")
        return None
    if kind == "enumerate":
        opt = attrs.get("opt", "") if depth == 0 else ""
        o, c, _s = nd._extract_brace_option(items[0]["first"])
        if o:
            items[0]["first"] = c
            opt = opt or o.strip()
        raw = nd._parse_list_opt(opt)[0] if opt else ""
        m = re.match(r"^\(?([1aAiI])\)?([.)]?)$", raw)
        if m and style != "free":        # 단순한 라벨 지정만 해석한다(\firmlist 같은 LaTeX 명령은 무시)
            style = {"1": "arabic", "a": "lalpha", "A": "ualpha", "i": "lroman", "I": "uroman"}[m.group(1)]
            delim = "both" if raw.startswith("(") else ("rparen" if raw.endswith(")") else "period")
    bodies, multi, free_labels = [], False, []
    split_kw = {"free": True} if free and _nd_has("_split_item_body", "free") else {}
    for it in items:
        parts = nd._split_item_body(it["first"], it["rest"], **split_kw)
        multi = multi or sum(1 for t, _d in parts if t == "p") > 1
        chunks = []
        for t, data in parts:
            if t == "p" and chunks and re.match(r"\s*(\+[-=:+]{2,}|\|)", data[0]):
                chunks.append(("p", blocks(data, ctx).strip("\n")))        # 항목 속 표
            elif t == "p":
                text = nd._join_wrapped_lines(data[0].strip(), [x.strip() for x in data[1:]]).replace("\x01", "")
                chunks.append(("p", para(text, ctx)))
            else:
                sub = labeled_env(data, ctx, None, {}, depth + 1, method, period)
                chunks.append(("list", sub if sub is not None else blocks(data, ctx)))
        body = ""
        for idx, (t, x) in enumerate(chunks):
            body += x if idx == 0 else ("\n" if t == "list" and chunks[idx - 1][0] == "p" else "\n\n") + x
        bodies.append(body)
        if kind == "enumerate" and style == "free":
            lab = nd._lb_free_text(it.get("label") or "", period)
            free_labels.append(para(lab, ctx))
    args = []
    if kind == "enumerate":
        if style == "free":
            # 항목마다 라벨이 다르다: 번호를 라벨 목록의 차례로 바꾼다.
            args.append("numbering: n => (%s).at(n - 1)" % ", ".join("[%s]" % x for x in free_labels))
        else:
            if (style, delim) != ("arabic", "period"):
                args.append('numbering: "%s"' % _num_pattern(style, delim))
            if start != 1:
                args.append("start: %d" % start)
    if multi:
        args.append("tight: false")
    fn = "enum" if kind == "enumerate" else "list"
    return "#%s(\n%s%s,\n)" % (fn, "".join("  %s,\n" % a for a in args), ",\n".join("  [%s]" % b for b in bodies))


def environment(lines, ctx):
    m = nd.ENV_OPEN_RE.match(lines[0])
    name, attr_str = m.group(1), m.group(2)
    if attr_str.startswith("*") and name in ("figure", "table"):      # :::{figure* …} = :::{figure dblfloat …}
        attr_str = "dblfloat " + attr_str[1:].lstrip()
    attrs = nd.parse_attrs(attr_str)
    if "dblfloat" in attrs and not _dbl(attrs):
        attrs.pop("dblfloat")
    inner = lines[1:-1] if nd.ENV_CLOSE_RE.match(lines[-1]) else lines[1:]
    tmpl = ctx.cfg["environments"].get(name) or {}
    mode = str(tmpl.get("lines", "")).lower()
    if mode == "raw":
        ctx.warn("raw 환경 :::{%s} 은 생략합니다." % name)
        return ""
    if name == "thebibliography":
        ctx.warn("thebibliography 는 시제품에서 다루지 않습니다.")
        return ""
    label = (attrs.get("label") or "").strip("{}\"'")
    tail = ""
    if label:
        ctx.labels.add(label_name(label))
        tail = " <%s>" % label_name(label)
    if name == "description" and "description" not in ctx.cfg["environments"]:
        return description_env(inner, ctx) + tail
    if name in ("enumerate", "itemize") and name not in ctx.cfg["environments"]:
        out = labeled_env(inner, ctx, name, attrs)
        if out is None:
            out = blocks(inner, ctx)          # 목록 하나뿐이 아니면 예전대로 일반 블록
        return out + tail
    if name in ("figure", "table"):
        body = blocks(inner, ctx)
        cap = attrs.get("caption")
        kind = "image" if name == "figure" else "table"
        out = "#figure(kind: %s%s)[\n%s\n]%s" % (
            kind, ", caption: [%s]" % para(cap, ctx) if cap else "", body, tail)
        return _dblwrap(out) if _dbl(attrs) else out

    if name in ("multicols", "multicols*"):
        m = re.match(r"\s*\{\s*(\d+)\s*\}", attrs.get("raw") or "")
        if not m:
            ctx.warn("multicols 의 단 수를 raw=\"{2}\" 로 적으십시오. 2단으로 처리합니다.")
        return "#env-multicols(%d)[\n%s\n]" % (int(m.group(1)) if m else 2, blocks(inner, ctx))

    title = attrs.get("title")
    if name == "boxedt" and inner:
        mm = re.match(r"\s*\[([^\]]*)\]\s*(.*)$", inner[0])
        if mm:
            title, inner = mm.group(1), [mm.group(2)] + list(inner[1:])
    fn = str(ctx.user_envs.get(name) or "env-" + name)
    if not re.fullmatch(_IDENT, fn):
        fn = "env-unknown"
    if fn == "env-" + name and name not in _BUILTIN_ENVS:
        ctx.stub(fn, "#let %s(..a) = block(a.pos().at(-1))" % fn)
        ctx.warn("모르는 환경 :::{%s} → %s (<원고>_style.typ 에서 정의할 수 있습니다)" % (name, fn))
    if mode == "keep":
        rows = [x.strip() for x in inner]
        while rows and not rows[0]:
            rows.pop(0)
        while rows and not rows[-1]:
            rows.pop()
        body = "\n".join(
            (para(x, ctx) + (" #linebreak()" if i + 1 < len(rows) and rows[i + 1] else "")) if x else ""
            for i, x in enumerate(rows))
    else:
        body = blocks(inner, ctx)
    named = ["title: [%s]" % para(title, ctx)] if title else []
    extras = dict(attrs)
    if name in _BUILTIN_ENVS and fn == "env-" + name and not _lib_takes_extra(ctx):
        if any(k not in _ENV_SKIP_ATTRS and k != "title" for k in extras):
            ctx.warn("작업 폴더의 ndhmd.typ 가 옛 판이라 :::{%s} 의 그 밖의 속성은 넘기지 않습니다 "
                     "(ndhmd.typ 를 지우고 다시 변환하면 새 판이 놓입니다)." % name)
        extras = {}
    for key, val in extras.items():         # author=, price= 같은 그 밖의 속성도 이름 붙은 인자(문자열)로 넘긴다
        if key in _ENV_SKIP_ATTRS or key == "title" or not re.fullmatch(_IDENT, key):
            continue
        named.append("%s: %s" % (key, _typst_str(val)))
    args = "(%s)" % ", ".join(named) if named else ""
    return "#%s%s[\n%s\n]%s" % (fn, args, body, tail)


def description_env(inner, ctx):
    """:::{description}. Pandoc 식 긴 설명(용어 다음 줄 `:   설명`, ndhmd4tex 0.32.0)이면
    #terms 로, 예전 방식의 설명 리스트 하나뿐이면 그 목록이 곧 환경이다(0.32.1)."""
    items = nd._parse_deflist(inner) if hasattr(nd, "_parse_deflist") else None
    if items is None:
        if not hasattr(nd, "_parse_deflist") and any(re.match(r"^:[ \t]", x) for x in inner):
            ctx.warn("긴 설명(정의 목록)을 읽으려면 ndhmd4tex 0.32.0 이상이 필요합니다.")
        return blocks(inner, ctx)
    parts = ["terms.item([%s], [\n%s\n])" % (para(term, ctx), blocks(body, ctx)) for term, body in items]
    return "#terms(\n  %s,\n)" % ",\n  ".join(parts)


# 조판 전용이거나 변환기가 직접 쓰는 속성: 사용자 함수에 넘기지 않는다(ndhmd2html 의 _ENV_SKIP_ATTRS 와 같은 뜻)
_ENV_SKIP_ATTRS = {"raw", "place", "align", "widest", "label", "caption", "dblfloat"}


_STAMP_RE = re.compile(r"^// @ndhmd2typst-managed sha256=([0-9a-f]{64})[ \t]*\r?\n?\Z", re.M)


def _lib_state(path):
    """ndhmd.typ 사본의 상태: 'auto'(변환기가 놓은 그대로), 'edited'(놓은 뒤 고침), 'user'(표식 없음)."""
    data = Path(path).read_bytes().decode("utf-8", "replace")
    m = _STAMP_RE.search(data)
    if not m:
        return "user"
    body = data[:m.start()].encode("utf-8")
    return "auto" if hashlib.sha256(body).hexdigest() == m.group(1) else "edited"


def _stamped_lib():
    """내장 ndhmd.typ 에 '변환기가 놓은 사본' 표식을 붙인 바이트."""
    body = (_HERE / "ndhmd.typ").read_bytes().decode("utf-8").replace("\r\n", "\n").rstrip("\n") + "\n"
    h = hashlib.sha256(body.encode("utf-8")).hexdigest()
    return (body + "// @ndhmd2typst-managed sha256=%s\n" % h).encode("utf-8")


def find_lib(*dirs):
    """쓸 ndhmd.typ. 사용자가 둔·고친 것이 앞서고, 변환기가 놓은 그대로의 사본은 낡을 수 있어 건너뛴다."""
    for d in dirs:
        c = Path(d) / "ndhmd.typ"
        if c.is_file() and _lib_state(c) != "auto":
            return c
    return _HERE / "ndhmd.typ"


def _lib_takes_extra(ctx):
    """변환에 쓰일 ndhmd.typ 의 내장 환경이 `..extra` 로 그 밖의 속성을 받는가(0.1.27 이후 판)."""
    c = find_lib(ctx.base_dir, Path.cwd())
    try:
        return "..extra" in c.read_text(encoding="utf-8")
    except OSError:
        return True


def _typst_str(v):
    """속성 값을 Typst 문자열 리터럴로(바깥 따옴표·중괄호는 이미 벗겨져 있다)."""
    v = str(v).strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1]
    return '"%s"' % v.replace("\\", "\\\\").replace('"', '\\"')


_BUILTIN_ENVS = {"theorem", "lemma", "corollary", "proof", "abstract", "boxedt", "quote", "quotation",
                 "center", "flushleft", "flushright", "verse", "hverse"}


# ── 블록 이전 단계 ────────────────────────────────────────────
def code_block(lang, body, ctx):
    if lang.startswith("{="):
        if lang[2:-1].lower() not in RAW_FORMATS:
            return ""
        ctx.raw_blocks.add(body.strip())
        # 앞 글에 빈 줄 없이 붙여 써도 = - + 같은 줄머리 문법이 살도록
        return "\n" + body
    if lang in ("raw", "tex", "latex") or lang.startswith("external"):
        ctx.warn("%s 블록은 생략합니다." % (lang or "raw"))
        return ""
    lang = {"verb": "text", "verbatim": "text"}.get(lang, lang)
    return "#raw(block: true, lang: %s, %s)" % (qs(lang or "text"),
                                                 '"%s"' % body.replace("\\", "\\\\").replace('"', '\\"')
                                                 .replace("\n", "\\n"))


def protect_blocks(text, ctx):
    lines, out, i = text.split("\n"), [], 0
    # ndhmd4tex 0.38.3: 정보 문자열에 옵션이 붙은 펜스(```python title="a.py", ```{.r}) 도 펜스로 보고 언어만 뽑는다
    open_re = getattr(nd, "_FENCE_OPEN_ANY_RE", nd._FENCE_OPEN_RE)
    lang_of = getattr(nd, "fence_lang", lambda info: info)
    while i < len(lines):
        m = open_re.match(lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        n, lang, body = len(m.group(1)), lang_of(m.group(2)), []
        i += 1
        while i < len(lines):
            c = nd._FENCE_CLOSE_RE.match(lines[i])
            if c and len(c.group(1)) >= n:
                i += 1
                break
            body.append(lines[i])
            i += 1
        out.append(ctx.pr.protect(code_block(lang, "\n".join(body), ctx)))
    text = "\n".join(out)
    text = nd.scope_cut_endinput(nd.COMMENT_RE.sub(nd._scope_replace(text), text))
    if ctx.cfg.get("linecomment"):
        text = nd.LINECOMMENT_RE.sub("", text)

    def skip(raw):
        ctx.warn("raw LaTeX 표(tabular/tblr)는 생략합니다.")
        return ""
    for rx, fn in ((nd.MATH_ENV_RE, lambda r: math_block(r, ctx)), (nd.TABLE_ENV_RE, skip),
                   (nd.DISPLAY_MATH_RE, lambda r: math_block(r, ctx))):
        text, _ = nd._protect_regex_outside_code(text, rx, lambda raw, fn=fn: ctx.pr.protect(fn(raw)))
    return text


class _RawTex:
    def __init__(self, ctx):
        self.ctx = ctx

    def protect(self, raw):
        self.ctx.warn("{{tex:...}} 로 넣은 raw LaTeX 은 생략합니다.")
        return ""


# ── 문서 ──────────────────────────────────────────────────────
def title_args(ctx):
    def smaller(s):
        parts = re.split(r"\\(?:smaller|small)\b\s*", s, maxsplit=1)
        out = para(parts[0].strip(), ctx)
        if len(parts) > 1:
            out += " #text(size: 0.7em)[%s]" % para(parts[1].strip(), ctx)
        return out
    args = []
    meta = ctx.meta
    if meta.get("title"):
        args.append("title: [%s]" % smaller(" ".join(str(meta["title"]).split())))
    a = meta.get("author")
    if a:
        a = a if isinstance(a, list) else [a]
        args.append("authors: (%s,)" % ", ".join("[%s]" % para(str(x), ctx) for x in a))
    if meta.get("date"):
        args.append("date: [%s]" % para(str(meta["date"]), ctx))
    return ", ".join(args)


# LaTeX/BibTeX/biblatex 스타일 이름 -> Typst 내장 CSL 스타일
_BIB_STYLES = {
    "plain": "ieee", "abbrv": "ieee", "unsrt": "ieee", "ieeetr": "ieee", "ieeetran": "ieee", "numeric": "ieee",
    "numeric-comp": "ieee", "numeric-verb": "ieee", "plainnat": "chicago-author-date", "abbrvnat": "chicago-author-date",
    "unsrtnat": "ieee", "alpha": "ndhmd-alpha.csl", "alphabetic": "ndhmd-alpha.csl", "alphabetic-verb": "ndhmd-alpha.csl",
    "apalike": "apa", "authoryear": "chicago-author-date", "authoryear-comp": "chicago-author-date",
    "authoryear-ibid": "chicago-author-date", "authortitle": "chicago-author-date", "apa": "apa", "mla": "mla",
}
_TYPST_STYLES = set("""alphanumeric american-anthropological-association american-chemical-society american-geophysical-union
american-institute-of-aeronautics-and-astronautics american-institute-of-physics american-medical-association
american-meteorological-society american-physics-society american-physiological-society american-political-science-association
american-psychological-association apa american-society-for-microbiology american-society-of-civil-engineers
american-society-of-mechanical-engineers american-sociological-association angewandte-chemie annual-reviews
annual-reviews-author-date associacao-brasileira-de-normas-tecnicas association-for-computing-machinery biomed-central
bristol-university-press british-medical-journal bmj cell chicago-author-date chicago-notes chicago-fullnotes
chicago-shortened-notes copernicus cse-citation-sequence-brackets-8th-edition council-of-science-editors cse-name-year
council-of-science-editors-author-date current-opinion deutsche-gesellschaft-für-psychologie deutsche-sprache elsevier-harvard
elsevier-vancouver elsevier-with-titles frontiers future-medicine future-science gb-7714-2005-numeric gb-7714-2015-author-date
gb-7714-2015-note gb-7714-2015-numeric gost-r-705-2008-numeric harvard-cite-them-right institute-of-electrical-and-electronics-engineers
ieee institute-of-physics-numeric iso-690-author-date iso-690-numeric karger mary-ann-liebert-vancouver
modern-humanities-research-association-notes modern-humanities-research-association modern-language-association mla
modern-language-association-8 mla-8 multidisciplinary-digital-publishing-institute nature nlm-citation-sequence vancouver
nlm-citation-sequence-superscript vancouver-superscript pensoft public-library-of-science plos royal-society-of-chemistry
sage-vancouver sist02 spie springer-basic springer-basic-author-date springer-fachzeitschriften-medizin-psychologie
springer-humanities-author-date springer-lecture-notes-in-computer-science springer-mathphys springer-socpsych-author-date
springer-vancouver taylor-and-francis-chicago-author-date taylor-and-francis-national-library-of-medicine
the-institution-of-engineering-and-technology the-lancet thieme trends turabian-author-date turabian-fullnote-8""".split())


# ── .bib 정리 ────────────────────────────────────────────────
# Typst 의 BibLaTeX 읽개는 엄격해서 @String 으로 정의하지 않은 약어, @Preamble, 여는 괄호가 맞지 않는 줄 따위에서
# 파일 전체를 못 읽는다. biber/bibtex 는 이를 견디므로, 원고에서 인용한 항목만 골라 읽기 쉬운 .bib 로 다시 쓴다.
_BIB_KEEP = {"author", "editor", "translator", "title", "subtitle", "booktitle", "journal", "journaltitle",
             "year", "date", "month", "volume", "number", "pages", "publisher", "organization", "institution",
             "school", "address", "location", "edition", "series", "chapter", "note", "url", "doi", "isbn",
             "issn", "howpublished", "type", "crossref", "eprint", "urldate", "langid", "language",
             "shorttitle", "titleaddon", "issuetitle", "volumes", "version", "pagetotal", "editora"}
_BIB_TYPES = {"article", "book", "booklet", "inbook", "incollection", "inproceedings", "manual", "mastersthesis",
              "misc", "phdthesis", "proceedings", "techreport", "unpublished", "online", "report", "thesis",
              "collection", "patent", "periodical"}
_BIB_MONTHS = ("jan feb mar apr may jun jul aug sep oct nov dec").split()
_BIB_TEX = [  # (패턴, 바꿀 글)
    (r"\\(?:path|url)\s*\|([^|]*)\|", r"\1"), (r"\\noopsort\s*\{[^{}]*\}", ""), (r"\\unskip", ""), (r"\\-", ""),
    (r"\\emdash\b\s*(?:\{\})?", "\u2014"), (r"\\endash\b\s*(?:\{\})?", "\u2013"), (r"\\AmSTeX\b\s*(?:\{\})?", "AmSTeX"),
    (r"\\LaTeX\b\s*(?:\{\})?", "LaTeX"), (r"\\TeX\b\s*(?:\{\})?", "TeX"), (r"\\(?:METAFONT|MF)\b\s*(?:\{\})?", "METAFONT"),
    (r"\\POSTSCRIPT\b\s*(?:\{\})?", "PostScript"), (r"\\TUB\b\s*(?:\{\})?", "TUGboat"), (r"\\pounds\b\s*(?:\{\})?", "\u00a3"),
    (r"\\AmSLaTeX\b\s*(?:\{\})?", "AmS-LaTeX"), (r"\\(?:AMSTEX|AmSTeX)\b\s*(?:\{\})?", "AmS-TeX"),
    (r"\\LAMSTeX\b\s*(?:\{\})?", "LAMS-TeX"), (r"\\WEB\b\s*(?:\{\})?", "WEB"), (r"\\slash\b\s*", "/"),
    (r"\\/", ""), (r"\$\\bullet\$|\\bullet\b", "\u2022"), (r"\\accent\s*'?\d+\s*(\w)", r"\1"),
    (r"\\&", "&"), (r"\\\$", "$"), (r"\\%", "%"), (r"\\(?:em|tt|sl|it|bf|sc)\s+", ""), (r"\\hphantom\{[^{}]*\}", ""),
]


def _bib_balanced(t, i):
    """t[i] == '{' 일 때 짝이 맞는 '}' 의 위치."""
    depth = 0
    for j in range(i, len(t)):
        if t[j] == "{":
            depth += 1
        elif t[j] == "}":
            depth -= 1
            if depth == 0:
                return j
    return len(t) - 1


def _bib_value(t, i, strings):
    """i 에서 시작하는 BibTeX 값(조각을 # 로 이은 것). (글, 다음 위치, 풀리지 않은 약어가 있었는가)."""
    out, unknown = [], False
    n = len(t)
    while i < n:
        while i < n and t[i].isspace():
            i += 1
        if i >= n:
            break
        c = t[i]
        if c == "{":
            j = _bib_balanced(t, i)
            out.append(t[i + 1:j])
            i = j + 1
        elif c == '"':
            j, depth = i + 1, 0
            while j < n and not (t[j] == '"' and depth == 0):
                depth += (t[j] == "{") - (t[j] == "}")
                j += 1
            out.append(t[i + 1:j])
            i = j + 1
        else:
            m = re.match(r"[^\s,#=(){}\"]+", t[i:])
            if not m:
                break
            w = m.group(0)
            i += len(w)
            if re.fullmatch(r"\d+", w):
                out.append(w)
            elif w.lower() in strings:
                out.append(strings[w.lower()])
            elif w.lower() in _BIB_MONTHS:
                out.append(w.lower())
            else:
                unknown = True
        while i < n and t[i].isspace():
            i += 1
        if i < n and t[i] == "#":
            i += 1
            continue
        break
    return "".join(out), i, unknown


def parse_bib(text, db, strings):
    """BibTeX/BibLaTeX 텍스트를 db[키] = (종류, {필드: 값}) 로 모은다. 약어는 strings 에 쌓는다."""
    for m in re.finditer(r"(?m)^[ \t]*@(\w+)[ \t\r\n]*([{(])", text):
        kind = m.group(1).lower()
        close = "}" if m.group(2) == "{" else ")"
        i = m.end()
        if kind in ("comment", "preamble"):
            continue
        if kind == "string":
            mm = re.match(r"\s*([^\s=]+)\s*=", text[i:])
            if mm:
                val, _, _ = _bib_value(text, i + mm.end(), strings)
                strings[mm.group(1).lower()] = re.sub(r"\s+", " ", val)
            continue
        mk = re.match(r"\s*([^,\s]+)\s*,", text[i:])
        if not mk:
            continue
        key, i, fields = mk.group(1), i + mk.end(), {}
        while i < len(text):
            mf = re.match(r"\s*([\w:.-]+)\s*=", text[i:])
            if not mf:
                break
            name = mf.group(1).lower()
            val, i, unknown = _bib_value(text, i + mf.end(), strings)
            if not unknown:
                fields[name] = re.sub(r"\s+", " ", val).strip()
            ms = re.match(r"\s*,", text[i:])
            if ms:
                i += ms.end()
        db[key] = (kind, fields)


def _bib_clean_text(v, url=False):
    for pat, rep in _BIB_TEX:
        v = re.sub(pat, rep, v)
    if not url:
        v = v.replace("~", "\u00a0")
    v = re.sub(r"\\cite\{[^{}]*\}", "", v)
    v = re.sub(r"\{\s*\}", "", v)
    return v.strip()


def write_bib(db, keys):
    """인용한 키(와 crossref 로 이어진 것)만 Typst 가 읽을 수 있게 다시 쓴다."""
    need, todo = [], list(keys)
    while todo:
        k = todo.pop(0)
        if k in need or k not in db:
            continue
        need.append(k)
        x = db[k][1].get("crossref")
        if x:
            todo.append(x)
    out = ["% ndhmd2typst 가 원고에서 인용한 항목만 정리해서 쓴 파일입니다. 고치지 말고 원래 .bib 를 고치십시오."]
    for k in need:
        kind, f = db[k]
        out.append("@%s{%s," % (kind if kind in _BIB_TYPES else "misc", k))
        if "langid" not in f and "language" not in f:
            # 항목의 언어: 문서 언어와 다르게 "and"/"vol." 이 한글로 나오지 않도록 항목마다 알려 준다
            han = re.search("[\uac00-\ud7a3]", " ".join(f.get(x, "") for x in ("author", "title", "journal", "journaltitle", "booktitle")))
            out.append("  langid = {%s}," % ("korean" if han else "english"))
        for name, v in f.items():
            if name not in _BIB_KEEP:
                continue
            v = _bib_clean_text(v, url=name in ("url", "doi", "eprint"))
            if name == "year":
                m = re.match(r"\d{4}(?!\d)", v)
                if not m:
                    continue            # 198? 같은 연도는 BibLaTeX 읽개가 받지 못한다
                v = m.group(0)
            elif name == "month":
                low = v.lower()
                if low in _BIB_MONTHS:
                    v = str(_BIB_MONTHS.index(low) + 1)
                elif not v.isdigit():
                    continue
            if v:
                out.append("  %s = {%s}," % (name, v))
        out.append("}")
    return "\n".join(out) + "\n"


def find_bundled(name):
    """변환기에 딸린 CSL 파일을 찾는다: ndhmd4tex 의 공유 리소스 폴더들(하위 폴더까지, 얕은 곳 먼저) → ndhmd2typst.py 옆 csl/."""
    try:
        for d in nd.resource_dirs():
            hit = nd._find_shallowest(d, name)
            if hit is not None:
                return Path(hit)
    except Exception:
        pass
    p = _HERE / "csl" / name
    return p if p.is_file() else None


def setup_bibliography(ctx):
    """bibliography: 를 읽어 계획을 세우고 .bib 의 키를 모은다."""
    try:
        plan = nd.resolve_bibliography(ctx.meta)
    except Exception as e:   # ndhmd4tex 의 경고 출력은 그대로 두고, 읽지 못하면 없는 것으로
        ctx.warn("bibliography: 를 읽지 못했습니다: %s" % e)
        plan = None
    if not plan:
        return
    ctx.bib = plan
    files = [n + ".bib" for n in plan["resources"]]
    strings = {}
    for f in files:
        p = ctx.base_dir / f
        if p.is_file():
            parse_bib(p.read_text(encoding="utf-8", errors="replace"), ctx.bibdb, strings)
        else:
            ctx.warn("문헌 파일이 없습니다: %s" % f)
    ctx.bibkeys = set(ctx.bibdb)
    ctx.bib["files"] = files


def bib_call(ctx):
    plan = ctx.bib
    style = plan.get("style")
    if not style:
        if getattr(ctx, "lang", "en") == "ko":
            st = qs("ndhmd-numeric.csl")
            ctx.bundled.add("ndhmd-numeric.csl")
        else:
            st = "ieee"
    elif (ctx.base_dir / style).is_file() or (ctx.base_dir / (style + ".csl")).is_file():
        st = style if (ctx.base_dir / style).is_file() else style + ".csl"
        ctx.assets.add(st)
        st = qs(st)
    else:
        key = style.lower()
        if getattr(ctx, "lang", "en") == "ko" and _BIB_STYLES.get(key) == "ieee":
            # 한국어 문서에서 ieee 는 저자 사이에 "와/과" 를 넣으므로, 저자를 쉼표로 나열하는 번호 방식을 쓴다
            st = qs("ndhmd-numeric.csl")
            ctx.bundled.add("ndhmd-numeric.csl")
        elif key in _TYPST_STYLES:
            st = qs(key)
        elif key in _BIB_STYLES:
            st = qs(_BIB_STYLES[key])
            if _BIB_STYLES[key].endswith(".csl"):
                ctx.bundled.add(_BIB_STYLES[key])      # 변환기에 딸린 CSL 을 출력 폴더로 함께 옮긴다
            elif _BIB_STYLES[key] != key:
                ctx.warn("문헌 스타일 %s 는 Typst 의 %s 로 옮깁니다(CSL 이라 세부는 다릅니다). "
                         "다른 모양은 .csl 파일을 두고 style: 에 적으십시오." % (style, _BIB_STYLES[key]))
        else:
            ctx.warn("문헌 스타일 '%s' 을(를) 몰라 ieee 로 둡니다." % style)
            st = "ieee"
    if not st.startswith('"'):
        st = qs(st)
    ctx.bibclean = ("ndhmd_refs.bib", write_bib(ctx.bibdb, ctx.citedkeys))
    args = [qs(ctx.bibclean[0]), "style: " + st]
    if plan.get("title"):
        args.append("title: [%s]" % esc(plan["title"]))
    return "#bib(%s)" % ", ".join(args)


_ENSURE_MATH_RE = re.compile(r"(?m)^```tex\n\\ensuremath\{(.*)\}\n```$")


def expand_external(body, ctx):
    """```external 블록과 {{=변수}} 를 ndhmd4tex 의 규칙·캐시(_external/)로 푼다.
    실행에는 --external 이 필요하고, 결과가 캐시에 있으면 없어도 된다. 그림 결과는 PDF 를
    그대로 쓴다(Typst 가 PDF 를 직접 넣는다). result: math 는 인라인 수식으로 낸다."""
    fn = getattr(nd, "expand_external", None)
    if fn is None:
        if re.search(r"(?m)^ {0,3}```+[ \t]*external", body):
            ctx.warn("옆의 ndhmd4tex 가 옛 판이라 external 블록을 풀지 못합니다(새 판이 필요).")
        return body
    ctx.cfg["_external_enabled"] = bool(getattr(ctx, "external", False))
    body = fn(body, ctx.cfg, ctx.base_dir)
    # result: math 는 raw tex 펜스(\\ensuremath{…}) 로 오므로 Typst 가 읽는 \\(…\\) 로 바꾼다
    return _ENSURE_MATH_RE.sub(lambda m: "\\(" + m.group(1) + "\\)", body)


def convert(body, ctx, src):
    if re.search(r"(?m)^ {0,3}```+[ \t]*showexam", body):
        ctx.warn("showexam 은 아직 지원하지 않습니다(결과 칸이 나오지 않습니다).")
    setup_bibliography(ctx)
    ctx.lang = detect_lang(ctx.meta, body)
    if hasattr(nd, "prepare_flow"):       # ndhmd4tex 0.38.0: `:::{for}` `:::{if}` 와 {{파일#태그}}
        nd.prepare_flow(ctx.meta, ctx.cfg, ctx.base_dir, list(getattr(ctx, "define", None) or []))
        if not hasattr(nd, "_flow_table_rows") and re.search(
                r"(?m)^:::\{for\s+\w+\s+in\s+[^}]*\.(?:csv|tsv|xlsx|xlsm)\b", body):
            ctx.warn("표 파일(.csv .xlsx)을 도는 `:::{for}` 는 ndhmd4tex 0.39.0 이상이 있어야 풀립니다.")
        body = nd.expand_flow(body)
    elif re.search(r"(?m)^:::\{(?:for|if|ifnot)[\s}]", body):
        ctx.warn("`:::{for}`/`:::{if}` 는 ndhmd4tex 0.38.0 이상이 있어야 풀립니다.")
    body = nd.resolve_includes(body, ctx.base_dir, _RawTex(ctx), self_path=src)
    body = expand_external(body, ctx)
    body = protect_blocks(body, ctx)
    if re.search(r"(?m)^={4,}", body):
        ctx.warn("Beamer 프레임(=====)은 아직 지원하지 않아 글자 그대로 나옵니다.")
    body, ctx.cfg["_footnotes"] = nd.extract_footnotes(body)
    body, ctx.cfg["_refdefs"] = nd.extract_reference_defs(body)
    main = ctx.pr.restore(blocks(body.split("\n"), ctx))
    head = []
    if ctx.meta.get("maketitle") or "\\maketitle" in str(ctx.meta.get("beforestart", "")):
        head.append("#titleblock(%s)" % title_args(ctx))
    toc = ctx.meta.get("tocloft")
    if isinstance(toc, dict) and toc.get("toc"):
        head.append("#toc()")
    tail = []
    if re.search(r"\\begin\{thebibliography\}", body):
        tail.append("// thebibliography(\\bibitem 목록)는 아직 구현되지 않았습니다(ndhmd2typst %s)." % __version__)
    if ctx.bib is not None and ctx.bib.get("print", True) and ctx.cited:
        tail.append(bib_call(ctx))
    return "\n\n".join(head + [main] + tail) + "\n"


def load_cfg(meta, src, cli_config):
    cfg_path = cli_config or meta.get("mapping")
    paths = cfg_path if isinstance(cfg_path, list) else ([cfg_path] if cfg_path else [])
    found = []
    for one in paths:
        p, tried = nd.resolve_resource(one, near=[src.parent])
        if p is None:
            raise nd.ConfigError("매핑 파일을 찾을 수 없습니다: %s" % one)
        found.append(p)
    cfg = nd.load_configs(found)
    if meta.get("mappingrule"):
        extra = nd.yaml.safe_load(meta["mappingrule"])
        if isinstance(extra, dict):
            cfg = nd.deep_merge(cfg, extra)
    return cfg


def detect_lang(meta, body):
    """문서 언어를 "ko" 나 "en" 으로 고른다. lang: 메타 > babel 옵션 > 한글 글자의 비율."""
    v = str(meta.get("lang") or meta.get("language") or "").lower()
    if v[:2] in ("ko", "en"):
        return v[:2]
    pre = str(meta.get("preamble") or "")
    m = re.search(r"\\usepackage\s*\[([^\]]*)\]\s*\{babel\}", pre)
    if m:
        opts = m.group(1).lower()
        if re.search(r"english|american|british|usenglish|ukenglish", opts):
            return "en"
        if "korean" in opts:
            return "ko"
    text = re.sub(r"```.*?```", "", body, flags=re.S)
    hangul = len(re.findall("[가-힣]", text))
    latin = len(re.findall("[A-Za-z]", text))
    return "ko" if hangul * 20 > latin else "en"


STYLE_SKELETON = """// 이 원고의 꾸밈. 한 번 만든 뒤에는 변환기가 덮어쓰지 않는다.
// ndhmd.typ 의 함수를 같은 이름으로 다시 정의하면 이쪽이 이긴다.
#import "ndhmd.typ": *

#let style(body) = {
  show: ndhmd-doc.with(
    paper: "a4",
    size: 10pt,
    lang: "%s",          // "ko" | "en" — 요약/Abstract, 그림/Figure, 날짜 표기가 바뀐다
%s    first-indent: %s,   // false: 제목 뒤 첫 문단은 들여쓰지 않음(LaTeX, oblivoir 와 같다)
    linestretch: %s,    // 한글 문서는 1.33 안팎, 영어 문서는 1.0
    chapters: %s,
  )
  body
}
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description="ndhmd → Typst (시제품)")
    ap.add_argument("input", nargs="?")
    ap.add_argument("--init-setup", action="store_true",
                    help="기본 ndhmd.typ 를 현재 폴더에 꺼내고 끝낸다")
    ap.add_argument("-o", "--output")
    ap.add_argument("--style", help="자동 생성 파일 대신 쓸 스타일 .typ")
    ap.add_argument("--config", help="mapping yaml")
    ap.add_argument("--setup")
    ap.add_argument("--pdf", action="store_true", help="typst 로 PDF 까지 만든다")
    ap.add_argument("--define", action="append", default=[], metavar="이름=값",
                    help="`:::{if 이름=값}` 조건과 {{=이름}} 에 쓰는 값(여러 번 가능, front matter 의 define: 보다 우선)")
    ap.add_argument("--external", action="store_true",
                    help="```external 블록의 외부 도구 실행을 허용한다(mapping 의 external: 에 등록한 도구만)")
    ap.add_argument("--fetch-images", action="store_true", help="URL 그림을 _images/ 에 내려받는다")
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args(argv)
    if a.init_setup:
        dest = Path.cwd() / "ndhmd.typ"
        if dest.exists():
            print("오류: 이미 있습니다 — %s\n  덮어쓰지 않습니다. 새로 받으려면 기존 파일을 옮기거나 지우십시오." % dest,
                  file=sys.stderr)
            return 1
        shutil.copyfile(_HERE / "ndhmd.typ", dest)
        print("꺼냈습니다: %s\n  원고 폴더나 작업 폴더에 ndhmd.typ 가 있으면 변환기는 이것을 씁니다." % dest)
        return 0
    if not a.input:
        ap.error("입력 .md 파일이 필요합니다 (기본 ndhmd.typ 만 꺼내려면 --init-setup)")
    src = Path(a.input).resolve()
    out = Path(a.output).resolve() if a.output else src.with_suffix(".typ")
    try:
        text = nd.read_source_text(src)
        text = text[0] if isinstance(text, tuple) else text
        try:
            meta, body, _ = nd.resolve_meta(text, src, cli_setup=a.setup)
        except nd.SetupError as e:
            print("경고: setup 을 읽지 못해 원고의 front matter 만 씁니다. %s" % str(e).split("\n")[0],
                  file=sys.stderr)
            raw, body = nd.split_frontmatter(text, source=src)
            meta = nd.merge_meta({}, {k: v for k, v in (raw or {}).items() if k.rstrip("+") != "setup"})
        cfg = load_cfg(meta, src, a.config)
        top = meta.get("toplevel")
        ctx = Ctx(cfg, meta, src.parent)
        ctx.fetch = a.fetch_images
        ctx.external = a.external
        ctx.define = a.define
        content = convert(body, ctx, src)
    except (nd.SourceError, nd.SetupError, nd.ConfigError, nd.IncludeError, getattr(nd, "ExternalError", nd.SourceError)) as e:
        print("오류: %s" % e, file=sys.stderr)
        return 1

    if meta.get("preamble") or meta.get("beforestart"):
        print("알림: preamble:/beforestart: 의 LaTeX 설정은 옮기지 않습니다.", file=sys.stderr)
    out.parent.mkdir(parents=True, exist_ok=True)
    base = out.parent / "ndhmd.typ"
    # 원고 폴더, 출력 폴더, 작업 폴더의 ndhmd.typ(--init-setup 으로 꺼내 고친 것)가 내장본보다 앞선다.
    # 변환기가 놓은 그대로의 사본(표식이 맞는 것)은 사용자 파일이 아니므로 내장본으로 갈아 놓는다.
    lib = find_lib(src.parent, out.parent, Path.cwd())
    builtin = lib.resolve() == _HERE.joinpath("ndhmd.typ").resolve()
    if not builtin:
        print("알림: %s 를 씁니다(내장 ndhmd.typ 대신)." % lib, file=sys.stderr)
        if _lib_state(lib) == "user":
            mine = re.search(r"ndhmd-typ-version:\s*(\S+)", lib.read_text(encoding="utf-8", errors="replace"))
            cur = re.search(r"ndhmd-typ-version:\s*(\S+)", (_HERE / "ndhmd.typ").read_text(encoding="utf-8"))
            if not mine or (cur and mine.group(1) != cur.group(1)):
                print("알림: 이 ndhmd.typ 는 내장본(판 %s)과 판이 다릅니다(%s). 직접 고친 것이 아니라면 지우고 "
                      "다시 변환하면 새 판이 놓입니다." % (cur.group(1) if cur else "?", "판 표시 없음" if not mine else "판 " + mine.group(1)),
                      file=sys.stderr)
    if lib.resolve() != base.resolve():
        if builtin:
            if not base.exists() or _lib_state(base) == "auto":
                base.write_bytes(_stamped_lib())
        else:
            shutil.copyfile(lib, base)

    tcfg = cfg.get("typst") if isinstance(cfg.get("typst"), dict) else {}
    chosen = a.style or tcfg.get("style")
    if chosen:
        sp = Path(chosen) if Path(chosen).is_absolute() else src.parent / chosen
        if not sp.is_file():
            print("오류: 스타일 파일이 없습니다: %s" % sp, file=sys.stderr)
            return 1
        style = out.parent / sp.name
        if sp.resolve() != style.resolve():
            shutil.copyfile(sp, style)
    else:
        style = out.parent / (out.stem + "_style.typ")
        if not style.exists():
            lg = detect_lang(meta, body)
            two = "twocolumn" in str(meta.get("classoption") or meta.get("classoptions") or "")
            chap = top in ("chapter", "part")
            opts = str(meta.get("classoption") or meta.get("classoptions") or "")
            extra = ("    column-count: 2,      // 2단 조판 (제목은 두 단에 걸쳐 놓인다)\n" if two else "")
            if "twoside" in opts:
                extra += "    twoside: true,        // 양면: 홀짝 쪽 머리글이 다르고 장은 홀수쪽에서 시작\n"
            if chap:
                extra += '    // page-style: "plain",  // 장 문서의 기본은 "headings"(ko: oblivoir hangul 모양, en: LaTeX headings). 쪽 번호만 두려면 "plain"\n'
            style.write_text(STYLE_SKELETON % (lg, extra, "false", "1.0" if lg == "en" else "1.33",
                                               "true" if chap else "false"),
                             encoding="utf-8")

    # 그림 파일: 출력 폴더가 원고 폴더와 다르면 함께 옮긴다
    for rel in sorted(ctx.assets):
        s, d = src.parent / rel, out.parent / rel
        if not s.is_file():
            ctx.warn("그림 파일이 없습니다: %s" % rel)
        elif s.resolve() != d.resolve():
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(s, d)

    if ctx.bibclean:
        (out.parent / ctx.bibclean[0]).write_text(ctx.bibclean[1], encoding="utf-8")
    for f in sorted(ctx.bundled):
        src_csl = find_bundled(f)
        if src_csl is None:
            print("오류: %s 를 찾지 못했습니다. Resources/ 아래(NDHMARKDOWN_RESOURCE_DIRECTORY, ~/ndhmd4tex/resources, "
                  "프로그램 폴더의 resources/)나 ndhmd2typst.py 옆의 csl/ 에 두십시오." % f, file=sys.stderr)
            return 1
        d = out.parent / f
        if not d.exists() or d.read_bytes() != src_csl.read_bytes():
            shutil.copyfile(src_csl, d)

    head = ["// ndhmd2typst %s 가 %s 에서 만듦. 고치지 말 것." % (__version__, src.name),
            '#import "ndhmd.typ": *'] + list(ctx.stubs.values()) + \
           ['#import "%s": *' % style.name, "#show: style", ""]
    out.write_text("\n".join(head) + "\n" + content, encoding="utf-8")
    print("변환 완료: %s" % out)

    if a.pdf:
        pdf = out.with_suffix(".pdf")
        try:
            import typst
            typst.compile(str(out), output=str(pdf),
                          package_cache_path=os.environ.get("TYPST_PACKAGE_CACHE_PATH"))
        except ImportError:
            exe = shutil.which("typst")
            if not exe:
                print("오류: typst 가 없습니다 (pip install typst).", file=sys.stderr)
                return 1
            import subprocess
            return subprocess.call([exe, "compile", str(out), str(pdf)])
        except Exception as e:
            print("오류: Typst 컴파일 실패: %s" % e, file=sys.stderr)
            return 1
        print("PDF: %s" % pdf)
    return 0


if __name__ == "__main__":
    sys.exit(main())
