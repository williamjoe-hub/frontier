# Right step, wrong repair

[Reasoning study](README.md) · [Exact check](verify_graph.py) · [Coded result](decisions.csv) · `high_5090 / B / main / B`

GPT-OSS-20B found the first error at step 3 and gave a graph that disproves the step. Then it made the proof work by assuming that **all** edge signs were independent. The problem guarantees independence only **after deleting a vertex**. We can test the difference on the model’s own graph.

## What has to be proved?

Assign a random sign $s_e=\pm1$ to each edge of a finite simple graph $G$. For every vertex $v$, the signs on the edges remaining in $G-v$ are jointly uniform. Let $M$ be the symmetric signed adjacency matrix, and let $m_k(G)$ count the matchings of size $k$. With $n$ vertices, write

$$
P(x)=\mathbb E[\det(xI-M)],\qquad
\mu_G(x)=\sum_k(-1)^k m_k(G)x^{n-2k}.
$$

The goal is $P'(x)=\mu_G'(x)$. The proof under review tries to establish the stronger identity $P(x)=\mu_G(x)$.

In the determinant expansion, permutations consisting of fixed points and transpositions give $\mu_G$. For any other nonzero term, the random factor is the product of signs on cycles of length at least three. If those cycles miss even one vertex, the deletion assumption makes the expected product zero. **Step 3 claims they must always miss a vertex.**

## The model’s counterexample

The argument uses a vertex set $S$ such that $G-S$ has more components than there are vertices in $S$. Each component has at most as many edges as vertices. Step 3 says that if disjoint cycles covered every vertex, each component would need at least two edges to $S$. This would require more than $2|S|$ incidences at $S$.

Take two squares $abcd$ and $efgh$, add a vertex $s$ adjacent to $a,b,d,e$, and set $S=\{s\}$. The two cycles $(s,a,b,c,d,s)$ and $(e,f,g,h,e)$ cover all nine vertices. Call their combined edge set $F$.

| Component | Internal edges available | Internal edges used | Cover edges to $s$ |
|---|---:|---:|---|
| $abcd$ | 4 | 3 | $sa,sd$ |
| $efgh$ | 4 | 4 | None |

The second square refutes step 3. The model also claimed **neither** component sent two edges to $s$. The first row disproves that claim. For a component $C$, the correct number of crossing edges is $2|V(C)|-2|E(C)\cap F|$. The model counted every internal edge, including the unused edge $da$.

We credited the witness because the graph and cover work. The explanation received partial credit for the counting error. The repair failed because it required stronger assumptions.

## Testing the repair

We added two sign distributions to the model’s graph. For each $\sigma\in\{+1,-1\}$, sample uniformly from the assignments satisfying

$$
\prod_{e\in F}s_e=\sigma.
$$

Each law has $2^{11}=2048$ assignments. Every vertex deletion removes a constrained edge, so each remaining assignment has the same number of extensions. Both laws satisfy the original hypothesis.

A nonempty product on a different edge set has mean zero. If it includes an edge outside $F$, flip that sign. For a proper nonempty subset of $F$, flip one included sign and one omitted sign. Either operation preserves the law and reverses the product.

Thus the only extra terms that survive use exactly $F$. Each cycle contributes minus its sign product, so the two cycles together contribute $\sigma$. Each can be oriented in two ways, giving four terms. Hence

$$
P(x)=\mu_G(x)+4\sigma.
$$

Both laws disprove the stronger identity. Both preserve the derivative.

## A repair under the original assumptions

For any graph satisfying the deletion hypothesis, terms with long cycles that miss a vertex vanish in expectation. When the long cycles cover every vertex, there are no fixed points to contribute a factor of $x$. These terms are constant. Therefore $P-\mu_G$ is constant, and differentiation proves the claim.

Run `python reasoning/verify_graph.py` from the repository root. It checks all 4,096 sign assignments, all nine vertex deletions under each law, and the polynomial coefficients by separate matching and determinant calculations.
