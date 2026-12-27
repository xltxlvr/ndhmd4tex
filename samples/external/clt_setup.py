# clt.md 의 모든 블록 앞에 붙는 공통 코드(mapping 의 prelude). 고치면 모든 블록이 저절로 다시 돈다.
import os
import sys
sys.path.insert(0, os.getcwd())
from clt_lib import *
import math
import random
from statistics import fmean, pvariance

random.seed(20130811)          # 고정하지 않으면 블록마다 다른 표본이 나온다

balls = range(1, 1000)         # 상자 안의 공 1..999 (모집단)
n = 30                         # 한 번에 뽑는 공의 수
reps = 50                      # 반복 횟수

mean = fmean(balls)
var = pvariance(balls)         # 모분산: 999 로 나눈다
se = math.sqrt(var / n)        # 표본평균의 (이론) 표준편차

xbars = [fmean(random.sample(balls, n)) for _ in range(reps)]
lbound, ubound = mean - 2 * se, mean + 2 * se
inside = sum(lbound <= x <= ubound for x in xbars)

# R 에 들어 있는 두 자료
cars = {
    "speed": [4, 4, 7, 7, 8, 9, 10, 10, 10, 11, 11, 12, 12, 12, 12, 13, 13, 13, 13, 14,
              14, 14, 14, 15, 15, 15, 16, 16, 17, 17, 17, 18, 18, 18, 18, 19, 19, 19, 20, 20,
              20, 20, 20, 22, 23, 24, 24, 24, 24, 25],
    "dist": [2, 10, 4, 22, 16, 10, 18, 26, 34, 17, 28, 14, 20, 24, 28, 26, 34, 34, 46, 26,
             36, 60, 80, 20, 26, 54, 32, 40, 32, 40, 50, 42, 56, 76, 84, 36, 46, 68, 32, 48,
             52, 56, 64, 66, 54, 70, 92, 93, 120, 85],
}
pressure = {
    "temperature": list(range(0, 361, 20)),
    "pressure": [.0002, .0012, .006, .03, .09, .27, .75, 1.85, 4.2, 8.8, 17.3, 32.1, 57,
                 96, 157, 247, 376, 558, 806],
}
