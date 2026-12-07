---
setup: articlekotex.nmd
toplevel: section
title: 당신의 논문
author: 작성자
date: \today
maketitle: true
preamble+: |
    \usepackage[english]{babel}
    \usepackage[letterpaper,top=2cm,bottom=2cm,left=3cm,right=3cm,marginparwidth=1.75cm]{geometry}
    \usepackage{amsmath}
    \usepackage{graphicx}
    \usepackage[colorlinks=true, allcolors=blue]{hyperref}
    \usepackage{tabularray}
    \UseTblrLibrary{booktabs}
compileoption: --bibtex='bibtex'
bibliography:
  backend: bibtex
  style: alpha
  resource: sampleref.bib
---

:::{abstract}
이 문서는 ndhmd4tex를 사용하여 표준 \LaTeX{} article 클래스로 문서를 작성하는 방법을 설명합니다. 이는 \url{https://www.overleaf.com/latex/templates/example-project/qzykddzqhkwk}에서 제공되는 원본 템플릿을 ndhmd4tex으로 변환한 것입니다.
:::

# 서론 (Introduction)

여기에 서론을 작성하세요! 간단히 문서 작성을 시작하고 'Recompile(다시 컴파일)' 버튼을 사용하여 업데이트된 PDF 미리보기를 확인할 수 있습니다. 시작하는 데 도움이 되도록 자주 사용되는 명령어와 기능의 예시가 아래에 나열되어 있습니다.

편집기에 익숙해지면 편집기 왼쪽 상단 모서리에 있는 버튼을 통해 접근할 수 있는 Overleaf 메뉴에서 다양한 프로젝트 설정을 찾을 수 있습니다. 튜토리얼, 사용자 가이드 및 추가 문서를 보려면 [도움말 라이브러리](https://www.overleaf.com/learn)를 방문하거나, 요금제 페이지로 이동하여 [요금제를 선택](https://www.overleaf.com/user/subscription/plans)하세요.

# 시작하기 위한 몇 가지 예시

## 섹션(Sections) 및 하위 섹션(Subsections) 만드는 방법

이 예제 문서처럼 section 및 subsection 명령어를 간단히 사용하세요! Overleaf를 사용하면 선택한 템플릿에 따라 모든 서식과 번호 매기기가 자동으로 처리됩니다. 리치 텍스트(Rich Text) 모드를 사용하는 경우 편집기 도구 모음의 버튼을 통해 새 섹션과 하위 섹션을 만들 수도 있습니다.

## 그림(Figures) 포함하는 방법

먼저 파일 트리 메뉴의 업로드 링크를 사용하여 컴퓨터에서 이미지 파일을 업로드해야 합니다. 그런 다음 `includegraphics` 명령어를 사용하여 문서에 이미지를 포함합니다. `figure` 환경과 `caption` 명령어를 사용하여 그림에 번호와 캡션을 추가하세요. 예시는 이 섹션의 그림 [#fig:frog] 코드를 참조하세요.

그림은 주변 텍스트와 근처에 있을 수 있는 다른 그림이나 표를 고려하여 가장 적절한 위치에 자동으로 배치됩니다. 문서에 이미지를 추가하는 방법에 대한 자세한 내용은 [Overleaf에서 이미지 포함하기](https://www.overleaf.com/learn/how-to/Including_images_on_Overleaf) 도움말 문서에서 확인할 수 있습니다.

![이 개구리는 파일 트리 메뉴를 통해 업로드되었습니다.](frog.png){width=.3\textwidth,label="fig:frog",align="\centering"}

## 표(Tables) 추가하는 방법

기본 표에는 `table` 및 `tabular` 환경을 사용합니다 --- 예를 들어 표~[#tab:widgets]를 참조하세요. 자세한 내용은 [표(tables)](https://www.overleaf.com/learn/latex/tables)에 관한 도움말 문서를 확인하시기 바랍니다. 

:::{table align="\centering",caption="예제 표.",label="tab:widgets"}
+---------+----------+
| 항목    | 수량     |
+:========+=========:+
| 위젯    | 42       |
+---------+----------+
| 가젯    | 13       |
+---------+----------+
:::

## 주석(Comments) 및 변경 내용 추적(Track Changes) 추가 방법

텍스트를 강조 표시하고 편집기 창 오른쪽 상단의 "Add comment(주석 추가)"를 클릭하여 프로젝트에 주석을 추가할 수 있습니다. 기존 주석을 보려면 상단 도구 모음의 Review(검토) 메뉴를 클릭하세요. 주석에 답글을 달려면 주석 오른쪽 하단 모서리에 있는 Reply(답글) 버튼을 클릭합니다. 당분간 검토를 마쳤다면 도구 모음에서 Review 이름을 클릭하여 검토 창을 닫을 수 있습니다.

변경 내용 추적 기능은 모든 [프리미엄 요금제](https://www.overleaf.com/user/subscription/plans)에서 사용할 수 있으며, 검토 창 상단의 옵션을 사용하여 켜거나 끌 수 있습니다. 변경 내용 추적을 사용하면 문서를 변경한 사람과 함께 문서에 적용된 모든 변경 사항을 추적할 수 있습니다. 

## 목록(Lists) 추가하는 방법

자동 번호 매기기가 적용된 목록을 만들거나 ...

1. 이렇게,
1. 그리고 이렇게 만들 수 있습니다.

... 또는 글머리 기호(불릿 포인트) 목록을 만들 수 있습니다 ...

- 이렇게,
- 그리고 이렇게 말이죠.

## 수식(Mathematics) 작성하는 방법

\LaTeX{}는 수학 조판에 매우 뛰어납니다. $X_1, X_2, \ldots, X_n$을 $\text{E}[X_i] = \mu$이고 $\text{Var}[X_i] = \sigma^2 < \infty$인 독립 동일 분포(i.i.d.) 확률 변수의 수열이라 하고,
\[S_n = \frac{X_1 + X_2 + \cdots + X_n}{n}
      = \frac{1}{n}\sum_{i}^{n} X_i\]
를 이들의 평균이라고 합시다. 그러면 $n$이 무한대로 갈 때, 확률 변수 $\sqrt{n}(S_n - \mu)$는 정규 분포 $\mathcal{N}(0, \sigma^2)$로 분포 수렴합니다.


## 여백 및 용지 크기 변경하는 방법

일반적으로 사용 중인 템플릿에는 해당 사용 사례에 맞게 페이지 여백과 용지 크기가 올바르게 설정되어 있습니다. 예를 들어, 학술지 출판사에서 제공하는 저널 논문 템플릿을 사용하는 경우 해당 템플릿은 출판사의 요구 사항에 맞게 서식이 지정되어 있습니다. 이러한 경우에는 여백을 직접 변경하지 않는 것이 가장 좋습니다.

그러나 이 템플릿과 같이 보다 일반적인 템플릿을 사용 중이며 여백을 변경하려는 경우, `geometry` 패키지를 사용하는 것이 일반적인 방법입니다. 이 예제 파일 상단의 프리앰블(preamble)에서 `geometry` 패키지가 로드된 것을 확인할 수 있으며, 설정을 조정하는 방법에 대해 자세히 알아보려면 [페이지 크기 및 여백](https://www.overleaf.com/learn/latex/page_size_and_margins) 도움말 문서를 방문하시기 바랍니다.

## 문서 언어 및 맞춤법 검사 설정 변경하는 방법

Overleaf는 하나의 문서 내에 여러 다른 언어를 포함하는 것을 비롯하여 다양한 언어를 지원합니다. 

문서 언어를 구성하려면 이 예제 프로젝트 상단의 프리앰블에서 `babel` 패키지에 제공된 옵션을 간단히 편집하세요. 다양한 옵션에 대해 자세히 알아보려면 [다국어 지원](https://www.overleaf.com/learn/latex/International_language_support) 도움말 문서를 방문하시기 바랍니다.

맞춤법 검사 언어를 변경하려면 편집기 창 왼쪽 상단의 Overleaf 메뉴를 열고 아래로 스크롤하여 맞춤법 검사 설정을 찾은 다음 그에 맞게 조정하세요.

## 인용(Citations) 및 참고 문헌 목록(References List) 추가하는 방법

JabRef와 같은 도구로 만든 BibTeX 항목이 포함된 \verb|.bib| 파일을 간단히 업로드할 수 있습니다. 그런 다음 다음과 같이 해당 파일의 항목을 인용할 수 있습니다: [@greenwade93]. 참고 문헌 스타일과 \verb|.bib|의 파일 이름을 지정하는 것을 잊지 마세요. BibTeX에 대해 자세히 알아보려면 [여기에서 비디오 튜토리얼](https://www.overleaf.com/help/97-how-to-include-a-bibliography-using-bibtex)을 확인할 수 있습니다.

[업그레이드된 계정](https://www.overleaf.com/user/subscription/plans)이 있는 경우 파일 트리의 업로드 메뉴를 통해 Mendeley 또는 Zotero 라이브러리를 \verb|.bib| 파일로 직접 가져올 수도 있습니다.

## 행운을 빕니다!

Overleaf가 유용하게 사용되기를 바라며, 더 많은 튜토리얼과 사용자 가이드는 [도움말 라이브러리](https://www.overleaf.com/learn)를 확인해 보세요! 또한 Overleaf 메뉴 하단의 'Contact Us(문의하기)' 링크를 사용하거나 [](https://www.overleaf.com/contact)의 문의 양식을 사용하여 피드백이 있으시면 언제든지 알려주시기 바랍니다.
