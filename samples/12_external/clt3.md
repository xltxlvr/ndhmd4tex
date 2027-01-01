---
setup: articlelike.nmd
mapping: external.yaml
title: 중심극한정리(Central Limit Theorem)의 예시
author: 한글 텍 사용자 그룹
maketitle: true
tocloft:
  toc: true
  asterisk: true
compileoption: --makeindex='texindy -L korean -C utf8' --lualatex
---

<!--
  ndhmd4tex clt3.md --external --pdflua
  그림 블록에는 python3 의 matplotlib 이 필요하다.
-->

```external tool=py result=none
ndvars(N=len(balls), lo=min(balls), hi=max(balls), n=n, reps=reps,
       mean=mean, var=num(var, 0), se=se,
       xbarmean=fmean(xbars), lbound=lbound, ubound=ubound, inside=inside,
       inpct=100*inside/reps)
```

# 중심극한정리

[[상자]] 안에 {{=lo}}에서 {{=hi}}까지 숫자가 표시된
{{=N}}개의 상태가 균질한 공($X$)을 넣고 이를 특정한
모집단([[population]])이라고 가정하자.[[|모집단]]
이 모집단의 [[평균]] $\mu$는 {{=mean}}이다.
모집단의 [[분산]] $\mathrm{var}(X)$는 {{=var}}이다.

이 중 {{=n}}개의 공을 {{=reps}}회에 걸쳐 [[반복 추출]]한다.
이 경우 표본평균의 분포는 $E(\bar{X})=\mu$이고 분산이 $\mathrm{var}(\bar{X})=\frac{\sigma^2}{n}$인 [[정규분포]]에 [[근사]]한다. 즉, $\bar{X} \sim \mathcal{N}({{=mean}},~{{=se}}^2)$이다.

# 실험

## 이를 실험을 통해 살펴보자.

{{=N}}개의 공이 든 상자에서 {{=n}}개의 공을 {{=reps}}회에 걸쳐
무작위 [[반복]][[추출]]하고({{=n}}개의 공을 뽑은 뒤, 다시 그 공을 상자 안에 집어 놓고 상자를 처음과 같은 상태가 되도록 뒤흔들어서 다시 {{=n}}개의 공을 뽑는 것을 {{=reps}}회 [[반복]]한다), 그 각각의 [[평균]]을 기록하면 다음과 같다.[[|실험]]

```external tool=py result=markdown
print(f"> **{reps}회 반복추출의 평균값:**")
print("> " + ", ".join(f"{x:.1f}" for x in xbars))
```

표본평균값의 분포를 [[히스토그램]]으로 표현하면 [F:fig:test]\과 같다.

```external tool=plot caption="표본평균의 히스토그램" label=fig:test
histogram(xbars, xlabel="표본평균", ylabel="도수")
```

## 그림에서 보듯

$\bar{X}$는 {{=mean}}을 중심으로 좌우대칭적으로 분포하고 있다.
이들의 평균은 {{=xbarmean}}\으로 [[모평균]] {{=mean}}과 [[근사]]하다.
이들 중 이론적으로 산출한 평균으로부터 약 2 [[표준편차]]만큼 떨어진 구간($\mu \pm 2\frac{\sigma}{\sqrt{n}}$) 안에 속하는 값, 즉 $[{{=lbound}}, {{=ubound}}]$의 범위 안에 있는 값의 개수를 세면 모두 {{=inside}}개이다.

이는 추출한 [[표본평균]]의 {{=inpct}}\%이며, 이론적으로는 약 95\%를 포괄할 것으로 기대된다.[[|분포]]

## 다이내믹 도큐멘트

**[컴파일]**을 누르면 [[문서가 생성|문서 생성]]된다. 여기에는 내용과 함께 내장된 [[파이썬]] [[코드 블록]]의 실행 결과가 들어간다. 코드는 다음과 같이 포함할 수 있다.

```external tool=py echo=true
summary(cars)
```

## 플로트 포함하기

[[플로트]]도 포함할 수 있으니, 다음과 같다.

```external tool=plot caption="Pressure" label=fig:test2
scatter(pressure["temperature"], pressure["pressure"], xlabel="temperature", ylabel="pressure")
```

`echo=true`를 주지 않았기 때문에 이 플로트를 생성하는 [[파이썬]] [[코드]]가 [[인쇄]]되지 않는다. [F:fig:test2]\을 보자.

\printindex
