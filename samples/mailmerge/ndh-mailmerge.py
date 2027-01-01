#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ndh-mailmerge — CSV 의 줄마다 틀을 한 번씩 채워 ndhmd 원고를 만든다.

ndhmd4tex 의 external 도구로 쓴다(Python 표준 라이브러리만 사용).

    external:
      merge:
        run: "ndh-mailmerge %(src)s --data guests.csv"
        ext: txt
        result: markdown
        deps: [guests.csv]

틀 문법
    <<열이름>>            그 줄의 값
    <<if 조건>>           아래 넷은 한 줄을 통째로 쓴다
    <<else>>
    <<end>>
    <<only 조건>>         조건에 맞는 줄만 만든다(미리보기에도 쓴다)

조건: 열  /  열=값|값  /  열!=값  /  열<수  <=  >  >=  /  & 로 이어 모두 만족
"""

import argparse
import csv
import io
import re
import sys

__version__ = "0.1.0"

FIELD_RE = re.compile(r"<<([^<>\n]+?)>>")
DIRECTIVE_RE = re.compile(r"^[ \t]*<<(if|else|end|only)(?:[ \t]+(.*?))?>>[ \t]*$")
COND_RE = re.compile(r"^(.+?)[ \t]*(!=|<=|>=|=|<|>)[ \t]*(.*)$")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
# 여기에 든 값은 글자 그대로 넣는다: 코드 스팬, 링크·그림 주소
VERBATIM_RE = re.compile(r"`[^`\n]*`|\]\([^)\n]*\)")
# 속성 블록: `:::{...}`, `[글]{...}`, `![..](..){...}`
ATTR_RE = re.compile(r'(?:(?<=:::)[ \t]*|(?<=[\])]))\{(?:[^{}"\n]|"[^"\n]*")*\}')
ATTR_BAD = set('"&%#_$^{}\\~<>')
BODY_RISKY = set("$*~`\\[]<>_|{}^")
LATEX = {"#": r"\#", "$": r"\$", "_": r"\_", "{": r"\{", "}": r"\}",
         "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
         "`": r"\textasciigrave{}", "\\": r"\textbackslash{}",
         "<": r"\textless{}", ">": r"\textgreater{}", "|": r"\textbar{}",
         "[": "{[}", "]": "{]}", "-": "{-}"}


class MergeError(Exception):
    pass


def read_rows(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError as e:
        raise MergeError(f"명단 파일을 읽을 수 없습니다: {path} ({e.strerror})")
    for enc in ("utf-8-sig", "cp949"):      # cp949: 한국어 Windows 엑셀의 'CSV' 저장
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            pass
    else:
        raise MergeError(f"{path}: UTF-8 도 CP949 도 아닙니다")
    delim = "\t" if str(path).lower().endswith(".tsv") else ","
    table = [r for r in csv.reader(io.StringIO(text, newline=""), delimiter=delim)
             if any(c.strip() for c in r)]
    if len(table) < 2:
        raise MergeError(f"{path}: 첫 줄(열 이름) 아래에 자료가 없습니다")
    names = [c.strip() for c in table[0]]
    dup = sorted({n for n in names if n and names.count(n) > 1})
    if dup:
        raise MergeError(f"{path}: 열 이름이 겹칩니다: {', '.join(dup)}")
    rows = []
    for r in table[1:]:
        r = r + [""] * (len(names) - len(r))
        # 칸 안의 줄바꿈은 빈칸 하나로
        rows.append({n: " ".join(v.split("\n")).replace("\r", "").strip()
                     for n, v in zip(names, r) if n})
    return [n for n in names if n], rows


def column(name, row):
    name = name.strip()
    if name not in row:
        raise MergeError(f"없는 열 이름입니다: {name!r}  (쓸 수 있는 열: {', '.join(row)})")
    return row[name]


def check(cond, row):
    if not cond or not cond.strip():
        raise MergeError("<<if>>·<<only>> 에 조건이 없습니다")
    for part in cond.split("&"):
        m = COND_RE.match(part.strip())
        if not m:
            ok = column(part, row).lower() not in ("", "0", "false", "no", "off")
        else:
            have, op, want = column(m.group(1), row), m.group(2), m.group(3).strip()
            if op in ("=", "!="):
                ok = (have in [w.strip() for w in want.split("|")]) == (op == "=")
            else:
                try:
                    a, b = float(have.replace(",", "")), float(want.replace(",", ""))
                except ValueError:
                    raise MergeError(f"{part.strip()!r}: 수가 아닌 값은 크기를 비교할 수 없습니다 ({have!r})")
                ok = {"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[op]
        if not ok:
            return False
    return True


def raw_char(ch):
    """글자 하나를 tex·HTML·Typst 어느 쪽에서도 그대로 보이게 하는 raw 스팬 셋."""
    return (f"`{LATEX.get(ch, ch)}`{{=latex}}"
            f"`&#{ord(ch)};`{{=html}}"
            f'`#"\\u{{{ord(ch):x}}}";`{{=typst}}')


def body_value(value, at_line_start):
    """본문에 넣을 값. 마크업으로 읽힐 글자만 raw 스팬으로 바꾼다."""
    force = set()
    if at_line_start:               # 줄머리의 목록·제목 표시
        if value[:1] in ("-", "+", "#", ":"):
            force.add(0)
        m = re.match(r"\d+([.)])", value)
        if m:
            force.add(m.start(1))
    return "".join(raw_char(c) if c in BODY_RISKY or i in force else c
                   for i, c in enumerate(value))


def fill_line(line, row, in_fence):
    verbatim = [m.span() for m in VERBATIM_RE.finditer(line)]
    attrs = [m.span() for m in ATTR_RE.finditer(line)]

    def inside(spans, pos):
        return any(a <= pos < b for a, b in spans)

    def sub(m):
        name = m.group(1).strip()
        value = column(name, row)
        if in_fence or inside(verbatim, m.start()):
            return value
        if inside(attrs, m.start()):
            bad = sorted(ATTR_BAD & set(value))
            if bad:
                raise MergeError(f"속성 자리의 <<{name}>> 값에 쓸 수 없는 글자 {' '.join(bad)} 가 있습니다: {value!r}")
            return value
        return body_value(value, not line[:m.start()].strip(" \t>"))

    return FIELD_RE.sub(sub, line)


def render(lines, row):
    out, stack, fence = [], [], None       # stack: [바깥이 켜짐, 조건, else 를 지났는가]
    on = True
    for no, line in enumerate(lines, 1):
        d = DIRECTIVE_RE.match(line)
        if d:
            kind, cond = d.group(1), d.group(2)
            if kind == "if":
                ok = check(cond, row)
                stack.append([on, ok, False])
                on = on and ok
            elif kind == "else":
                if not stack or stack[-1][2]:
                    raise MergeError(f"틀 {no}행: 짝 없는 <<else>>")
                stack[-1][2] = True
                on = stack[-1][0] and not stack[-1][1]
            elif kind == "end":
                if not stack:
                    raise MergeError(f"틀 {no}행: 짝 없는 <<end>>")
                on = stack.pop()[0]
            continue                        # only 는 여기서 건너뛴다
        if not on:
            continue
        m = FENCE_RE.match(line)
        out.append(fill_line(line, row, fence is not None or bool(m)))
        if m:
            mark = m.group(1)
            if fence is None:
                fence = mark
            elif mark[0] == fence[0] and len(mark) >= len(fence) and not line.strip(" `~"):
                fence = None
    if stack:
        raise MergeError("<<if>> 를 닫는 <<end>> 가 모자랍니다")
    return "\n".join(out).strip("\n")


def merge(template, rows):
    lines = template.split("\n")
    only = [m.group(2) for m in map(DIRECTIVE_RE.match, lines) if m and m.group(1) == "only"]
    picked = [r for r in rows if all(check(c, r) for c in only)]
    if not picked:
        raise MergeError("조건에 맞는 줄이 하나도 없습니다")
    return "\n\n".join(render(lines, r) for r in picked) + "\n"


def main(argv=None):
    for s in (sys.stdout, sys.stderr):      # Windows 에서도 UTF-8 로 내보낸다
        s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="ndh-mailmerge", description="CSV 로 틀을 반복해 채운다.")
    ap.add_argument("template", help="틀 파일")
    ap.add_argument("--data", required=True, help="명단 CSV(또는 TSV)")
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args(argv)
    try:
        with open(a.template, encoding="utf-8-sig") as f:
            template = f.read()
        _, rows = read_rows(a.data)
        sys.stdout.write(merge(template, rows))
    except (MergeError, OSError) as e:
        print(f"ndh-mailmerge: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
