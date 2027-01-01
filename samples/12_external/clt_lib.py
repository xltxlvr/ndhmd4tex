"""clt_lib.py - clt.md 의 파이썬 블록들이 쓰는 보조 함수.

ndhmd4tex 의 external 블록은 블록마다 프로세스가 따로 뜬다. 값은 ndvars() 로 내놓으면
본문과 뒤 블록에서 {{=이름}} 으로 쓸 수 있다. 함수: num, ndvars, summary, histogram, scatter

histogram, scatter 는 matplotlib 으로 PDF 그림을 만든다. 블록은 `tool=plot` 으로 부르고
(mapping 의 plot: result: pdf, run: "python3 %(src)s %(out)s") 캡션·라벨은 펜스에 준다.
그림이 PDF 이므로 LaTeX(ndhmd4tex)와 Typst(ndhmd2typst)가 같은 그림을 쓴다.
옛 pgfplots 판은 histogram_tex, scatter_tex 로 남겨 두었다(result=tex, LaTeX 전용).
"""
import json
import math
import os
import sys
import traceback


def num(x, digits=None, math=False):
    """숫자를 글자로. 천 단위 쉼표를 넣고, 수식 안에 쓸 값이면 math=True 로 {,} 로 묶는다."""
    if isinstance(x, str):
        return x
    if digits is None:
        digits = 0 if float(x).is_integer() else 2
    s = f"{x:,.{digits}f}"
    return s.replace(",", "{,}") if math else s


def ndvars(**values):
    """본문에서 {{=이름}} 으로 부를 값들을 내놓는다(ndhmd4tex 의 변수 채널)."""
    out = {k: num(v) for k, v in values.items()}
    with open(os.environ["NDHMD_VARS"], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)


def quantile(xs, p):
    """R 의 기본 방식(type 7)."""
    xs = sorted(xs)
    h = (len(xs) - 1) * p
    lo = math.floor(h)
    return xs[lo] + (h - lo) * (xs[min(lo + 1, len(xs) - 1)] - xs[lo])


def summary(columns):
    """R 의 summary(데이터프레임) 과 비슷한 표를 글자로 찍는다."""
    rows = [("Min.", min), ("1st Qu.", lambda x: quantile(x, .25)),
            ("Median", lambda x: quantile(x, .5)), ("Mean", lambda x: sum(x) / len(x)),
            ("3rd Qu.", lambda x: quantile(x, .75)), ("Max.", max)]
    print(" " * 8 + "".join(f"{c:>10}" for c in columns))
    for label, f in rows:
        print(f"{label:<8}" + "".join(f"{f(xs):>10.2f}" for xs in columns.values()))


def _breaks(xs):
    """R 의 hist() 처럼 Sturges 수를 보기 좋은 간격(1, 2, 5 x 10^k)으로 맞춘다."""
    lo, hi = min(xs), max(xs)
    raw = (hi - lo) / math.ceil(math.log2(len(xs)) + 1) or 1
    unit = 10 ** math.floor(math.log10(raw))
    step = min((unit * m for m in (1, 2, 5, 10)), key=lambda s: abs(math.log(s / raw)))
    start = math.floor(lo / step) * step
    n = math.ceil((hi - start) / step - 1e-9)
    return [start + step * k for k in range(n + 1)]


def _axis(options, body):
    print("\\begin{tikzpicture}\n\\begin{axis}[%s]\n%s\n\\end{axis}\n\\end{tikzpicture}"
          % (options, body))


def histogram_tex(xs, xlabel="", ylabel="", options="width=.8\\linewidth, height=6cm, tick label style={font=\\footnotesize}"):
    """pgfplots 히스토그램. 구간은 R 과 같이 (a, b] 로 센다."""
    b = _breaks(xs)
    counts = [sum(1 for x in xs if (l < x <= r) or (k == 0 and x == l))
              for k, (l, r) in enumerate(zip(b, b[1:]))]
    pts = " ".join(f"({x:g},{c})" for x, c in zip(b, counts + [0]))
    _axis(f"{options}, ybar interval, ymin=0, xtick=data, x tick label as interval=false, "
          f"grid=none, xlabel={{{xlabel}}}, ylabel={{{ylabel}}}",
          "\\addplot[fill=black!15, draw=black!70] coordinates {%s};" % pts)


def scatter_tex(xs, ys, xlabel="", ylabel="", options="width=.8\\linewidth, height=6cm, tick label style={font=\\footnotesize}"):
    pts = " ".join(f"({x:g},{y:g})" for x, y in zip(xs, ys))
    _axis(f"{options}, xlabel={{{xlabel}}}, ylabel={{{ylabel}}}",
          "\\addplot[only marks, mark=o] coordinates {%s};" % pts)


# ---------------------------------------------------------------------------
# matplotlib 판: PDF 그림 파일을 만든다(출력 경로는 명령줄 첫 인자, mapping 의 %(out)s).
# ---------------------------------------------------------------------------
_KO_FONTS = ["KoPubDotum Light", "KoPubDotum Medium", "Malgun Gothic", "AppleGothic", "NanumGothic",
             "Noto Sans CJK KR", "Noto Sans CJK JP", "Noto Sans CJK SC", "DejaVu Sans"]


def _figure(width_cm=11.0, height_cm=6.0):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": _KO_FONTS, "font.size": 8,
        "axes.unicode_minus": False, "pdf.fonttype": 42,
        "axes.linewidth": .6, "xtick.major.width": .6, "ytick.major.width": .6,
    })
    fig, ax = plt.subplots(figsize=(width_cm / 2.54, height_cm / 2.54))
    return plt, fig, ax


def _save(plt, fig):
    """출력 경로는 명령줄 첫 인자다. 없으면(직접 실행) plot.pdf 로 쓴다."""
    out = sys.argv[1] if len(sys.argv) > 1 else "plot.pdf"
    fig.tight_layout()
    fig.savefig(out, format="pdf")
    plt.close(fig)


def histogram(xs, xlabel="", ylabel="", width_cm=11.0, height_cm=6.0):
    """히스토그램. 구간은 R 과 같이 (a, b] 로 센다."""
    plt, fig, ax = _figure(width_cm, height_cm)
    b = _breaks(xs)
    counts = [sum(1 for x in xs if (l < x <= r) or (k == 0 and x == l))
              for k, (l, r) in enumerate(zip(b, b[1:]))]
    ax.bar(b[:-1], counts, width=[r - l for l, r in zip(b, b[1:])], align="edge",
           color="#d9d9d9", edgecolor="#4d4d4d", linewidth=.6)
    ax.set_xticks(b)
    ax.set_ylim(bottom=0)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    _save(plt, fig)


def scatter(xs, ys, xlabel="", ylabel="", width_cm=11.0, height_cm=6.0):
    plt, fig, ax = _figure(width_cm, height_cm)
    ax.scatter(xs, ys, s=14, facecolors="none", edgecolors="black", linewidths=.6)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    _save(plt, fig)
