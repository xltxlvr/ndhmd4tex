---
bibliography:
  backend: biber
  resource: sample.bib
  style: authoryear
  title: 문헌 목록
  lang: en+ko
compileoption: --biber
---

# 문헌 인용 (authoryear)

한국어 문헌과 구미어 문헌은 목록을 만드는 방법과 인용 방법이 다르다.
`lang: en+ko`로 두면 두 가지를 나누어 싣는다.

한국어 문헌은 [@kimuycwung_hankwukphan_2003]\과 같이,
영어 문헌은 [@Allport:1992:OND]\과 같이 인용한다.

저자-연도 방식에서는 `[@t:키]`로 저자를 문장의 일부로 쓸 수 있다.
[@t:Allport:1992:OND]\를 보라.
