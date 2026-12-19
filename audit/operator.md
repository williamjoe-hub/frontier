# L · Why the operator bound still works

[Back to the audit](README.md)

DeepSeek suggested replacing a false trace inequality by an operator norm estimate and using the paired eigenvalues of bipartite components. Its answer left the coupling between components unresolved. **The proof below was developed during the audit.** It explains why the suggested route received credit.

## The failed step

Let $W$ be a symmetric $[0,1]$-valued kernel on a finite nonempty uniform probability space. Write $Tf(x)=\mathbb E_y W(x,y)f(y)$, with the probability inner product. Let $P$ project onto constants, $d=T1$, $p=\mathbb E d$, $q=Td$, $R=T-pP$, and $\Delta=\operatorname{tr}(T^4)-p^4$. The trace is the ordinary matrix trace. Assume that degrees agree at the two ends of each length-two walk along positive entries of $W$.

The argument says that the component values of $q$ increase with component mean degree. On five points, set $W_{12}=W_{13}=7/10$, $W_{45}=24/25$ and reflect across the diagonal. Set other entries to zero. Length-two walks have equal degrees at their ends. The star and the edge have mean degrees $14/75<24/125$, yet their values of $q$ are $49/1250>576/15625$. In particular,

$$
\operatorname{Cov}(d,q)=-146/48828125,\qquad
\operatorname{tr}(R^4)-\Delta=68912/30517578125>0.
$$

## The replacement

**Claim.** Under the assumptions above, $\lVert R\rVert_{\rm op}^4\le\Delta$.

For a simple graph $F$ with $m$ edges, let $t(F,W)$ be the expected product of edge weights when vertices are sampled independently. Replace each factor by $p$ in turn. Conditional on the other vertices, the difference for one edge has the form $c\langle f,Rg\rangle$ with $c,f,g$ in $[0,1]$ by simplicity. Each term is bounded by the operator norm. Thus the claim implies $|t(F,W)-p^m|\le m\Delta^{1/4}$.

**Proof.** Write $w_i,p_i,a_i$ for the mass, mean degree and block spectral radius of each support component. Keep the global normalization. Degrees alternate along walks. Each component is regular, possibly an isolated point, or bipartite with constant but unequal degrees $\alpha,\beta$ on its parts. In the latter case $T^2$ on that block has constant row sum $\alpha\beta$, so $a_i=\sqrt{\alpha\beta}$, and both $a_i$ and $-a_i$ are eigenvalues. In either case $q=a_i^2$ on the block and $0\le p_i\le a_i$ by the Rayleigh quotient.

Using $PTP=pP$, $\operatorname{tr}(PT^2)=\mathbb E q$ and $\operatorname{tr}(PT^3)=\mathbb E[dq]$, cyclic expansion gives

$$
D=\operatorname{tr}(R^4)-\Delta
=4p\sum_i w_i(p-p_i)(a_i^2-p^2).
$$

If $D\le0$ the result follows. Otherwise the positive terms have $p_i<p<a_i$, hence come from unequal-degree bipartite blocks. Rescale all operators and degrees by the largest $a_i$ among those terms, and fourth powers accordingly. The scaled kernel need only be nonnegative. Now $0<p<1$, a contributing block has eigenvalues $\pm1$, and

$$
D\le4p(1-p^2)\sum_iw_i(p-p_i)_+\le4p^2(1-p^2)\le1.
$$

The smallest eigenvalue of $R$ is at most $-1$ since $pP$ is positive semidefinite. We show that $L=\lambda_{\max}(R)>0$ also satisfies $L^4\ge D$.

If a second block has radius at least 1, the span of the two blocks' top eigenvectors contains a unit vector perpendicular to constants. Its Rayleigh quotient for $R$ is at least 1.

Otherwise let the selected block be block 1, of mass $w$, with $a_1=1$ and $p_1<p$. Some other block has $p_i>p$ by averaging. Put $b=\max_{i\ne1}a_i$, so $p<b<1$. The same two-vector argument gives $L\ge b$. The squared projection onto constants of a unit top eigenvector supported on block 1 is at most $w$, giving $L\ge1-pw$. Moreover,

$$
\sum_i w_i(p-p_i)_+=\sum_i w_i(p_i-p)_+\le(1-w)(b-p).
$$

Since $4p(b-p)\le b^2$ and

$$
(1-pw)^2-(1-p^2)(1-w)=p^2(1-w)^2+w(1-p)^2\ge0,
$$

we get $D\le b^2(1-pw)^2\le L^4$.

Thus two distinct eigenvalues of $R$, one positive and one negative, each contribute at least $D$ to $\operatorname{tr}(R^4)$. Removing the largest fourth power leaves at least $D$. This proves the claim after undoing the scaling.
