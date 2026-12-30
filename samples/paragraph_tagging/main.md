---
title: "문단 태깅 예제"
class: article
define:
  ver: 1
preamble: |
  \usepackage{kotex}
---

<!--
문단 태깅과 조건 포함 예제

  ndhmd4tex main.md --pdflua                  (ver1: front matter 의 기본값)
  ndhmd4tex main.md --define ver=2 --pdflua   (ver2)

sub.md 의 태그 목록 보기:  ndhmd4tex sub.md --list-tags

태그는 sub.md 처럼 "#이름"을 적은 HTML 주석 한 줄로 단다. 바로 다음
블록 하나를 가리키며, 여러 문단을 묶으려면 "/#이름"인 닫는 표지를 둔다.
-->

지금 조판한 것은 **{{=ver}}번 판**이다.

{{sub.md#common}}

:::{if ver=1}
{{sub.md#ver1}}
:::

:::{if ver=2}
{{sub.md#ver2}}
:::
