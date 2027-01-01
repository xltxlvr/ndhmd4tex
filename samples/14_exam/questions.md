<!-- #problem1 -->
$\left| 4x^2+16x-33 \right|$이 소수(素數)가 되도록 하는 정수 $x$를 구하고, 그때의 소수를 구하라.
<!-- /#problem1 -->

<!-- #answer1 -->
$x=1, -5$일 때, 소수 13
<!-- /#answer1 -->

<!-- #solution1 -->
\[\left| 4x^2+16x-33 \right| = \left| 2x-3 \right| \left| 2x+11 \right|\]

이 값이 소수가 되려면 $|2x-3|=1$ 또는 $|2x+11|=1$이어야 하므로 $x=1, 2, -5, -6$이다.
이 가운데 $x=2, -6$일 때는 값이 15가 되어 부적합하고, $x=1, -5$일 때는 13이 된다.
<!-- /#solution1 -->

<!-- #problem2 -->
$\dint_0^1 (3x^2+2x)\,dx$의 값은?

:::{selections}
\item $1$
\item $2$
\item $3$
\item $4$
\item $5$
:::
<!-- /#problem2 -->

<!-- #answer2 -->
②
<!-- /#answer2 -->

<!-- #solution2 -->
\[\dint_0^1 (3x^2+2x)\,dx = \Big[ x^3+x^2 \Big]_0^1 = 2\]
<!-- /#solution2 -->

<!-- #problem3 -->
$x^3-(m+3)x-m=0$ (단 $m>1$)의 세 근 $\alpha$, $\beta$, $\gamma$가 $\frac{\alpha^2}{\beta}+\frac{\beta^2}{\gamma}+\frac{\gamma^2}{\alpha}=-16$을 만족할 때, 세 근을 구하라.
<!-- /#problem3 -->

<!-- #answer3 -->
$x=-3, \frac{3\pm \sqrt{21}}{2}$
<!-- /#answer3 -->

<!-- #solution3 -->
근과 계수의 관계에서 $\alpha+\beta+\gamma=0$, $\alpha\beta+\beta\gamma+\gamma\alpha=-(m+3)$, $\alpha\beta\gamma=m$이다.
주어진 식의 양변에 $\alpha\beta\gamma$를 곱하면
\[\alpha^3\gamma+\beta^3\alpha+\gamma^3\beta=-16m\]
$\alpha^3=(m+3)\alpha+m$ 등을 대입하여 정리하면 $-(m+3)^2=-16m$, 곧 $(m-1)(m-9)=0$이다.
$m>1$이므로 $m=9$이고, $x^3-12x-9=(x+3)(x^2-3x-3)=0$을 풀면 된다.
<!-- /#solution3 -->

<!-- #problem4 -->
$M$을 2차 정사각행렬 전체의 집합, $A=\left( \begin{matrix} 0&-1 \\ 1&0 \end{matrix} \right)$이라 하고
\[M_n=\{X\in M \mid XA^n=A^nX\}\]
로 정한다. $X\in M_n$, $Y\in M_n$이면 $XY\in M_n$임을 증명하라.
<!-- /#problem4 -->

<!-- #answer4 -->
풀이 참조
<!-- /#answer4 -->

<!-- #solution4 -->
$XA^n=A^nX$, $YA^n=A^nY$이고 행렬의 곱셈에서는 결합법칙이 성립하므로
\begin{align*}
(XY)A^n &= X(YA^n)=X(A^nY) \\
&= (XA^n)Y=(A^nX)Y=A^n(XY)
\end{align*}
따라서 $XY\in M_n$이다.
<!-- /#solution4 -->
