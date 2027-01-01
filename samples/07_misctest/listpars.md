---
preamble+: |
    \usepackage[shortlabels]{enumitem}
    \usepackage{dhucs-enumitem}
mappingrule: |
    wavedash: FF5E
---

# 기본

가장 중요한 사실: **리스트 문단 중간에 빈 줄이 들어가면 그 리스트의 끝**.

- 아이테마이즈 
- 아이테마이즈 

1. enumerate item 
1. enumerate item 2

{용어} ::  해설 
{설명} ::  설명형 리스트

# 커스텀 라벨

빈 칸이 허용되는 경우는 오직 **커스텀 라벨**의 대괄호뿐이다.

-[(제1번)] G장조.
- [제1번] G장조.

# enumitem, enumerate(memoir)

1. {!(1),\firmlist} 첫 항목
1. 둘째 항목

1. {!"label={\pgana*},noitemsep"} 첫 항목
1. 둘째 항목 

# 리스트 문단과 다음 문단의 연결

리스트 문단 다음에 이어지는 문단이 새로운 문단이 아니라 들여쓰기 없는 글이 되도록 하는 방법. `||`로 이어준다.

```showexam
+ 첫 항목
+ 둘째 항목
||
들여쓰기 없는 문단
```



# 긴 리스트

## 긴 설명 리스트

:::{description raw="\firmlist"}
이백
:   이백(중국어 정체자: 李白, 병음: Lǐ Bái 리바이, 701년\~762년)은 
    당나라 시대의 시인이다. 자는 태백(太白), 호는 청련거사(靑蓮居士)이다.
    
    두보와 함께 중국 역사상 가장 위대한 시인으로 꼽힌다.

두보
:   두예의 13대손으로, 조부는 두심언(杜審言)이다. 
    과거에는 급제하지 못했다. 소릉에 살았고 훗날 공부원외랑을 지냈기 때문에 
    '두소릉', '두공부'라고도 불린다. 
    
    중산 관리 계급의 아들로 허난성의 공의(巩義, 궁이) 필가산 아래에서 출생하였다.
:::

## 긴 번호부 리스트

:::{enumerate method=short,period=false}
(가). 번호부 리스트 각각의 아이템마다 옵션 `[]`을 붙이는 방식

(나). _enumitem_ 패키지를 이용하는 방식

(다). _enumerate_ 방식. 

    _enumitem_의 `shortlabels` 옵션과 비슷하지만 _oblivoir_에서는 확장되어 있다.

(라). 제일 중요한 것은 리스트 중간에 별도의 문단, 수식, 그림, 도표 등이
    올 수 있다는 것이다.

+-----+-----+-----+
| A   | B   | C   |
+:===:+:===:+:===:+
| XXX | YYY | ZZZ |
+-----+-----+-----+

(마). 다른 마크다운 언어에서는 볼 수 없음.
:::

---

:::{enumerate opt="label={\ogana*}",raw="\setlist[enumerate,2]{label={\pjaso*}}",method=enumitem}
1. 번호부 리스트 각각의 아이템마다 옵션 `[]`을 붙이는 방식

1. _enumitem_ 패키지를 이용하는 방식. `\usepackage{dhucs-enumitem}`을 로드한다.

    1. 중요한 것. _enumerate_ 패키지와 _enumitem_ 방법은 혼용할 수 없다.
    
    1. _memoir_, _oblivoir_에서는 충돌이 발생하지는 않게 해두었으나 `\usepackage{enumitem}`하면 
       _memoir_ 자체 방식은 쓰지 않는다고 생각해야 한다.

1. _enumerate_ 방식. 

    _enumitem_의 `shortlabels` 옵션과 비슷하지만 _oblivoir_에서는 확장되어 있다.

1. 제일 중요한 것은 리스트 중간에 별도의 문단, 수식, 그림, 도표 등이
    올 수 있다는 것이다.

1. 다른 마크다운 언어에서는 볼 수 없음.
:::

