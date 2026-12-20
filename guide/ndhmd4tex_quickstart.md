---
setup: [articlelike.nmd,defaultnoto.nmd]
preamble+: |
  \usepackage{minted}
  \counterwithout{subsection}{section}
---

# `ndhmd4tex.py` Quick Start {unnumbered}

이 문서는 `ndhmd4tex_dialect_guide.md`(문법 사양서)와 달리, **처음 설치해서 첫 PDF를 뽑아보기까지**만 다룬다. 문법 전체 목록은 사양서를 참고할 것.

- **전제**: TeX Live(2026 계열) 또는 MiKTeX이 이미 설치되어 있고, `kpsewhich`와
`texlua`가 터미널/명령 프롬프트에서 바로 실행된다고 가정한다(배포판 설치
자체는 이 문서에서 다루지 않는다). Python 3도 설치되어 있어야 한다.

- 준비물: `ndhmd4tex.py`, `ndhmd-default.nmd`, `ksruncltex.lua`,
`ksruncltex.bat`, `cluttex_patched.lua` 다섯 파일. `ksruncltex` 관련 세
파일(README 포함)은 아래 홈페이지에서 받을 수 있다.

- `ksruncltex` [다운로드/홈페이지](https://nonametex.imweb.me/?bmode=view&idx=170827898&t=board)

> `ndhmd-default.nmd`는 헤더를 적지 않은 원고에 자동으로 씌워지는 기본
> 헤더다. `ndhmd4tex.py`와 같은 폴더에 두면 된다. Windows용 실행 파일
> (`ndhmd4tex.exe`)로 배포된 것을 쓴다면 이 파일이 실행 파일 안에 이미
> 들어 있으므로 따로 챙기지 않아도 된다.

---

## `ksruncltex` 설치

`ksruncltex`는 markdown 변환기가 아니라, 변환된 `.tex`을 실제로 컴파일해주는
쪽(ClutTeX을 감싼 래퍼 + minted/보조파일 오류 자동 재시도)이다. 다운로드는
[](https://nonametex.imweb.me/?bmode=view&idx=170827898&t=board)에서 받고,
아래 절차는 그 페이지의 README를 그대로 따른 것이다.

### 공통: `$TEXMFLOCAL` 위치 확인

아래에서 `$TEXMFLOCAL`이라고 쓴 곳은 실제 경로로 바꿔야 한다. 다음 명령으로
확인한다(Windows 명령 프롬프트에서도 동일하게 작동):

```
kpsewhich -var-value TEXMFLOCAL
```

### Windows

1. `ksruncltex.bat`을 TeX Live의 `bin` 폴더에 복사한다 — 보통
   `<TeX Live 설치경로>\2026\bin\windows` (예:
   `C:\texlive\2026\bin\windows`). TeX Live를 정상 설치했다면 이 폴더는 이미
   PATH에 등록되어 있다.
2. `$TEXMFLOCAL\scripts\ksruncltex` 폴더를 새로 만들고, 그 안에
   `ksruncltex.lua`와 `cluttex_patched.lua` **두 파일 다** 복사한다.
3. 명령 프롬프트에서 `mktexlsr`을 실행한다(파일 데이터베이스 갱신 — 이걸
   안 하면 방금 넣은 파일들을 `kpsewhich`가 못 찾는다).
4. 확인: 아무 폴더에서나 `ksruncltex --help`를 쳐서 도움말이 뜨면 성공.

### macOS / Linux (커맨드라인)

1. `$TEXMFLOCAL/scripts/ksruncltex` 폴더를 새로 만들고, 그 안에
   `ksruncltex.lua`와 `cluttex_patched.lua` **두 파일 다** 복사한다.
2. 터미널에서 `mktexlsr`을 실행한다.
3. 확인: `kpsewhich --format=lua ksruncltex.lua`를 쳤을 때 방금 넣은 파일의
   경로가 출력되면 성공이다(아무것도 안 나오면 `mktexlsr`을 다시 실행하거나
   `$TEXMFLOCAL` 경로 자체가 맞는지 다시 확인).

> macOS/Linux에는 Windows의 `.bat` 같은 실행파일을 별도로 만들지 않는다.
> `ndhmd4tex.py`가 내부적으로 `texlua $(kpsewhich ...) ...`를 알아서
> 실행해주기 때문에, 이 두 단계만 해두면 `ndhmd4tex.py`의
> `--pdf`/`--pdfxe`/`--pdflua` 옵션으로 바로 컴파일할 수 있다. `ndhmd4tex.py`
> 없이 `ksruncltex`를 터미널에서 직접 쓰고 싶을 때만(예: 이미 있는 `.tex`
> 파일을 바로 돌리고 싶을 때) 아래처럼 alias를 만들어두면 편하다:
>
```bash
# ~/.zshrc 또는 ~/.bashrc
alias ksruncltex='texlua "$(kpsewhich --format=lua ksruncltex.lua)"'
```

### 설치가 안 됐을 때 나타나는 증상

실행했을 때 다음 메시지가 뜨면 `cluttex_patched.lua`를 못 찾은 것이다 — 위
2번 단계(두 파일 다 복사했는지, `mktexlsr`을 실행했는지)를 다시 확인한다.

```
[Warning] cluttex_patched.lua not found. Falling back to default cluttex.
```

(이 경우 시스템에 별도로 설치된 일반 `cluttex`가 있으면 그걸로 대체
실행되긴 하지만, 이 조합은 minted 오류 자동 재시도 등 이 프로젝트가
검증한 동작이 아니므로 권장하지 않는다.)

---

## 첫 문서 — 헤더 없이 바로 PDF까지

**yaml 헤더는 필요 없다.** 마크다운만 적으면 된다. `hello.md`:

```markdown
# 안녕, ndhmd4tex

이건 **첫 문서**다. *기울임*도 되고, 각주도 됩니다[^a].

[^a]: 각주 예시.
```

그리고 한 줄:

```
python3 ndhmd4tex.py hello.md --pdflua
```

이걸로 markdown → tex → PDF → 뷰어 열기까지 전부 끝난다. `hello.tex`와
`hello.pdf`가 생기고, 완성된 PDF가 시스템 기본 뷰어로 열린다.

- `--pdflua`(lualatex), `--pdfxe`(xelatex), `--pdf`(pdflatex) 중 하나를
  고른다. 한글 문서는 보통 `--pdflua`나 `--pdfxe`를 쓴다(`pdflatex`은 한글
  폰트 자동 감지가 약하다).
- 컴파일 없이 `.tex`만 보고 싶으면 옵션 없이 `python3 ndhmd4tex.py hello.md`.
  `\chapter{안녕, ndhmd4tex}`, `\textbf{첫 문서}`, `\emph{기울임}`,
  `\footnote{각주 예시.}`로 바뀐 것을 확인할 수 있다.
- 내부적으로 일어나는 일:
  1. `hello.md` → `hello.tex` 변환. 이때 헤더가 없으므로
     `ndhmd-default.nmd`의 설정이 씌워진다(바로 아래 참고).
  2. Windows에서는 `ksruncltex.bat`을, 그 외에서는
     `texlua $(kpsewhich ksruncltex.lua)`를 호출해서 실제 컴파일.
  3. front matter에 `compileoption`이 있으면 그대로 추가 인자로 붙음.
  4. 성공하면 `hello.pdf`를 시스템 기본 PDF 뷰어로 자동으로 연다
     (macOS `open`, Linux `xdg-open`, Windows는 탐색기 연결 프로그램 그대로).
- 컴파일이 실패하면 터미널에 로그가 그대로 출력되니 거기서 원인을 확인한다.
  `minted`나 보조파일(`.aux` 등) 꼬임으로 인한 흔한 오류는 `ksruncltex`가
  `--fresh` 옵션으로 자동으로 한 번 재시도해준다.

---

## 그게 어떻게 되는가 — `ndhmd-default.nmd`

헤더 없는 원고가 그냥 컴파일되는 것은 **기본 헤더** 덕분이다. 변환기는
다음 순서로 이 파일을 찾는다.

1. 현재 작업 폴더
2. `ndhmd4tex.py`(또는 `ndhmd4tex.exe`)가 놓인 폴더
3. 실행 파일 안에 함께 묶여 있는 사본 (exe 배포판만)

찾으면 그 안의 yaml을 헤더의 바탕으로 쓴다. 못 찾으면 `\documentclass{book}`
한 줄만 나가는데, 그 상태로는 한글 폰트 설정이 없어 컴파일이 어렵다. 즉 이
파일이 제자리에 있는지가 "바로 컴파일되는가"를 가른다.

이 파일은 **고쳐 쓰라고 있는 것이다.** 문서 클래스, 한글 폰트, 판형, 늘
쓰는 패키지를 여기 한 번 적어두면 이후 모든 원고가 그대로 따라온다. 열어서
폰트 이름부터 자기 환경에 맞는지 확인해볼 것.

exe 배포판을 쓴다면 파일이 실행 파일 안에 들어 있어 열어볼 수 없다. 다음
명령으로 현재 폴더에 꺼내 놓고 고치면 된다(작업 폴더가 탐색 순서 맨
앞이므로, 꺼낸 사본이 그때부터 우선한다).

```
ndhmd4tex.exe --init-setup
```

폴더마다 다른 바탕을 쓰고 싶으면 그 폴더에 `ndhmd-default.nmd`를 하나씩
두면 되고, 특정 원고에만 다른 바탕을 쓰려면 실행할 때 `--setup 다른파일.md`로
지정하면 된다.

---

## 문서마다 다르게 — front matter

기본 헤더의 값은 원고 자신의 front matter로 덮어쓸 수 있다. `hello.md` 맨
위에 이런 식으로 붙인다.

```yaml
---
title: 첫 문서
author: 홍길동
toplevel: section
preamble+: |
  \usepackage{amsmath,amssymb}
compileoption: --synctex=1
---
```

- `title`, `author` — `\title{}`, `\author{}`로 나간다. 본문에서 `\maketitle`을
  적어야 실제로 찍힌다.
- `toplevel: section` — 마크다운 `#`이 `\section`으로 매핑되게 한다. 기본
  헤더가 `chapter`로 잡아두었으므로, 짧은 글에는 이렇게 낮춰 쓰면 된다.
- `preamble+:` — 기본 헤더의 프리앰블 **뒤에 덧붙는다**. 그냥 `preamble:`로
  적으면 기본 헤더의 것을 **통째로 갈아치우니** 주의할 것. 패키지 몇 개만
  보태는 경우라면 거의 언제나 `preamble+:`가 맞다.
- `compileoption: --synctex=1` — `ksruncltex`를 호출할 때 그대로 추가 인자로
  붙는다(공백 기준으로 쪼개져 전달됨). 컴파일 엔진은 `--pdflua` 같은 CLI
  옵션이 정하므로 여기에는 적지 않는다. synctex을 켜두면 지원하는 PDF
  뷰어(Skim, SumatraPDF, Okular 등)에서 에디터와 PDF 사이를 클릭 한 번으로
  오갈 수 있다.

`class:`도 여기서 바꿀 수 있지만, 그때는 `classoptions:`와 `toplevel:`도
함께 손봐야 한다. 기본 헤더가 넘기던 클래스 옵션이 그대로 남아 새 클래스와
어긋나기 쉽기 때문이다.

설정이 어디서 왔는지 헷갈리면 이 명령으로 확인한다. 병합된 최종 헤더와,
그것을 어느 파일에서 물려받았는지를 보여준다.

```
python3 ndhmd4tex.py hello.md --dump-meta
```

여기까지 되면 문서 작성을 시작할 준비가 끝난 것이다. front matter의 나머지
키는 사양서 2장, 헤더를 여러 문서가 나눠 쓰는 방법은 21장, 문법의 전체
목록은 사양서 전체를 참고할 것.
