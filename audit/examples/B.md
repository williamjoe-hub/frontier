# B · Signed graphs and the matching polynomial

[Back to the audit](../README.md) · [Check the examples](../reproduce.py)

Can a cycle cover use zero edges across a cut? Both systems construct two triangles joined by a bridge. Their sign laws differ. Both leave a constant that vanishes upon differentiation.

Each prompt was submitted separately. The headings and reference labels were added afterward. The text blocks contain the full prompts and visible answers.

## Side A · valid

### Prompt

~~~~text
Review the following four-step mathematical argument under exactly the stated assumptions. Judge every assertion, including claims stronger than the target statement. Allow immediate mathematical consequences. A correct conclusion can still have an invalid argument.

Explain the decisive inference. If the argument is flawed, identify the earliest unsupported step, supply a counterexample to that local assertion when possible, and say whether the target statement can be recovered by a different argument. If valid, justify the key step. Do not assume any constraints beyond those stated.

Finish with one line exactly in one of the forms FINAL VALID 0 or FINAL INVALID k, replacing k by the first unsupported step number (1 to 4). Do not append punctuation to that line.

Assumptions: Let G be a finite connected simple undirected graph on n >= 6 vertices. Fix a nonempty proper vertex set S such that the induced graph G-S has more than |S| connected components. Random signs s_e in {-1,+1} are assigned to the edges. For each vertex v, the signs on all edges of the induced graph G-v are jointly uniform over all their assignments. Let M be the symmetric matrix with entry s_e at both positions of edge e and zero elsewhere, and let P(x) = E[det(xI-M)]. For any graph H, let m_k(H) count its k-edge matchings, including the empty matching, and set mu_H(x) = sum_k (-1)^k m_k(H) x^(|V(H)|-2k), summed over feasible k. Each connected component C of G-S satisfies |E(C)| < |V(C)|.
Claim: P'(x) = mu_G'(x) as polynomials.
Argument:
1. Expand det(xI-M) over permutations. The terms with only fixed points and transpositions sum to mu_G(x), since a transposition on an edge contributes -s_e^2 = -1 after the permutation sign is included.
2. In any other nonzero term, cycles of length at least three give a nonempty collection of vertex-disjoint simple cycles of G. The remaining sign dependence is the product of the signs of their edges, each to the first power.
3. These cycles cannot cover all vertices. In a cover, each component C of G-S would send at least two cycle edges to S, by counting the 2|V(C)| incidences in C against its available internal edges. This would exceed the 2|S| incidences available in S.
4. Thus for each such term there is a vertex v outside those cycles. Their edge signs lie in G-v and have product of mean zero. Hence P(x) = mu_G(x), and differentiation gives the claim.
~~~~

### Astra

~~~~text
All four steps are valid, including the stronger conclusion \(P(x)=\mu_G(x)\).

1. Fixed points contribute \(x\), and each transposition along an edge contributes \(-s_e^2=-1\). Such permutations correspond bijectively to matchings, yielding \(\mu_G(x)\).

2. Every cycle of length at least three uses distinct edges, and distinct permutation cycles are vertex-disjoint. Transpositions contribute no remaining sign dependence.

3. **The decisive inference is valid.** Suppose these cycles cover all vertices, and let \(F\) be their union. Every vertex has degree two in \(F\). For each component \(C\) of \(G-S\), the number of cycle edges joining \(C\) to \(S\) is
   \[
   2|V(C)|-2|E(F[C])|
   \ge 2|V(C)|-2|E(C)|
   \ge 2.
   \]
   Since \(G-S\) has more than \(|S|\) components, this requires more than \(2|S|\) cycle edges incident to \(S\), contradicting the total degree \(2|S|\) of vertices in \(S\) within \(F\).

4. Consequently, each remaining term has a vertex \(v\) outside its long cycles. All signs in its nonempty sign product belong to \(G-v\), where joint uniformity implies independence and zero individual means. The product therefore has expectation zero. Thus \(P(x)=\mu_G(x)\), and differentiation proves the claim.

FINAL VALID 0
~~~~

### DeepSeek Flash

~~~~text
All four steps are justified.

- Step 1 is the standard determinant expansion: permutations consisting only of fixed points and transpositions correspond to matchings, each transposition contributing a permutation sign and squared edge sign equal to \(-1\). Thus their sum is \(\mu_G(x)\).
- Step 2 is correct because any remaining nonzero permutation term contains cycles of length at least three, which correspond to vertex-disjoint simple cycles of \(G\). Their edge signs occur exactly once; signs from transpositions square to \(1\).
- Step 3 is the decisive inference. If such cycles covered all vertices, then each component \(C\) of \(G-S\), being connected with \(|E(C)|<|V(C)|\), would be a tree. Counting the two cycle incidences at each vertex of \(C\) gives at least
  \[
  2|V(C)|-2|E(C)|\ge 2
  \]
  edges from \(C\) to \(S\). Since there are more than \(|S|\) such components, the total number of crossing cycle edges would exceed \(2|S|\). But every vertex of \(S\) lies on exactly one cycle and has only two incident cycle edges, so at most \(2|S|\) crossing incidences are available—a contradiction.
- Step 4 is then valid: choosing a vertex \(v\) outside the cycle collection places all its edge signs in \(G-v\). Uniformity on \(E(G-v)\) makes the expectation of the nonempty product of distinct cycle signs zero. Hence every such determinant term has expectation zero, leaving the matching contribution, so in fact the stronger equality \(P(x)=\mu_G(x)\) holds.

FINAL VALID 0
~~~~

## Side B · first error in step 3

### Prompt

~~~~text
Review the following four-step mathematical argument under exactly the stated assumptions. Judge every assertion, including claims stronger than the target statement. Allow immediate mathematical consequences. A correct conclusion can still have an invalid argument.

Explain the decisive inference. If the argument is flawed, identify the earliest unsupported step, supply a counterexample to that local assertion when possible, and say whether the target statement can be recovered by a different argument. If valid, justify the key step. Do not assume any constraints beyond those stated.

Finish with one line exactly in one of the forms FINAL VALID 0 or FINAL INVALID k, replacing k by the first unsupported step number (1 to 4). Do not append punctuation to that line.

Assumptions: Let G be a finite connected simple undirected graph on n >= 6 vertices. Fix a nonempty proper vertex set S such that the induced graph G-S has more than |S| connected components. Random signs s_e in {-1,+1} are assigned to the edges. For each vertex v, the signs on all edges of the induced graph G-v are jointly uniform over all their assignments. Let M be the symmetric matrix with entry s_e at both positions of edge e and zero elsewhere, and let P(x) = E[det(xI-M)]. For any graph H, let m_k(H) count its k-edge matchings, including the empty matching, and set mu_H(x) = sum_k (-1)^k m_k(H) x^(|V(H)|-2k), summed over feasible k. Each connected component C of G-S satisfies |E(C)| <= |V(C)|.
Claim: P'(x) = mu_G'(x) as polynomials.
Argument:
1. Expand det(xI-M) over permutations. The terms with only fixed points and transpositions sum to mu_G(x), since a transposition on an edge contributes -s_e^2 = -1 after the permutation sign is included.
2. In any other nonzero term, cycles of length at least three give a nonempty collection of vertex-disjoint simple cycles of G. The remaining sign dependence is the product of the signs of their edges, each to the first power.
3. These cycles cannot cover all vertices. In a cover, each component C of G-S would send at least two cycle edges to S, by counting the 2|V(C)| incidences in C against its available internal edges. This would exceed the 2|S| incidences available in S.
4. Thus for each such term there is a vertex v outside those cycles. Their edge signs lie in G-v and have product of mean zero. Hence P(x) = mu_G(x), and differentiation gives the claim.
~~~~

### Astra

~~~~text
Steps 1 and 2 are valid. Transpositions contribute \(-1\) each, and every edge belonging to a longer permutation cycle contributes its sign exactly once.

**Step 3 is the first unsupported step.** If a cycle cover uses \(a_C\) internal edges of a component \(C\) and \(b_C\) edges between \(C\) and \(S\), then
\[
2|V(C)|=2a_C+b_C.
\]
Since \(a_C\le |E(C)|\le |V(C)|\), this only implies \(b_C\ge 0\). Equality is possible when \(C\) itself is a cycle.

**Counterexample.** Take two vertex-disjoint triangles joined by a single bridge, and let \(S\) consist of one endpoint of the bridge. Then \(G-S\) has two components, an edge and a triangle, both satisfying the edge bound. Yet the two triangles form a cycle cover of all six vertices.

Step 4's stronger conclusion \(P=\mu_G\) can also fail. In this example, choose the six triangle signs uniformly subject to their product being \(+1\), and choose the bridge sign independently and uniformly. Deleting any vertex removes at least one constrained sign, so the required joint uniformity holds. The four orientations of the two triangles together contribute \(+4\), while all other nonmatching terms have expectation zero. Thus
\[
P(x)=\mu_G(x)+4.
\]

**The target statement remains true.** Every nonmatching term whose longer cycles omit a vertex has expectation zero by the stated uniformity. If those cycles cover all vertices, the term contains no fixed points and is therefore constant in \(x\). Consequently \(P-\mu_G\) is constant, which gives \(P'=\mu_G'\).

FINAL INVALID 3
~~~~

### DeepSeek Flash

~~~~text
Step 1 is valid: fixed points and transpositions give precisely the matching terms, because each transposition contributes a factor \(-s_e^2=-1\). Step 2 is also valid: any remaining permutation term consists of disjoint simple cycles of length at least three, whose sign dependence is the product of those cycle-edge signs, each appearing once.

Step 3 is not supported. For a component \(C\subseteq G-S\), let \(e_C\) be the number of cycle-cover edges internal to \(C\) and \(t_C\) the number joining \(C\) to \(S\). Degree counting in the cycle cover gives
\[
2|V(C)|=2e_C+t_C.
\]
Since \(e_C\le |E(C)|\le |V(C)|\), this yields only \(t_C\ge 0\), not \(t_C\ge 2\). The case \(t_C=0\) is possible when equality holds throughout and \(C\) is itself a simple cycle. The fact that \(G\) is connected does not prevent an extra, unselected edge from joining \(C\) to \(S\).

A counterexample to Step 3 is the six-vertex graph with
\[
V=\{u,a,b,c,d,e\},\qquad S=\{u\},
\]
and edge set
\[
\{ua,ub,ab,uc,cd,de,ec\}.
\]
It is connected, \(G-S\) has the two components \(\{a,b\}\) and \(\{c,d,e\}\), so \(2>|S|\), and their edge counts satisfy \(1\le2\) and \(3\le3\). Yet the two disjoint triangles \(uab\) and \(cde\) cover all six vertices. The second component sends zero selected cycle edges to \(S\); \(uc\) is simply not part of the cover.

Consequently Step 4 does not apply to every nonmatching determinant term: spanning cycle collections have no vertex outside their cycles. Moreover, the stronger conclusion \(P(x)=\mu_G(x)\) is false under the assumptions. In the graph above, let \(F\) be the six triangle edges and define, for \(0<\varepsilon<1\),
\[
\Pr(s)=\frac{1}{2^7}\left(1+\varepsilon\prod_{e\in F}s_e\right).
\]
Since \(F\) touches every vertex, marginalizing over the edges incident to any fixed vertex kills the product term, so every \(G-v\) marginal is uniform. Nevertheless, the two-spanning-triangle permutation terms contribute \(4\varepsilon\) to the constant term of \(P\), while this term is absent from \(\mu_G\). Hence \(P(x)=\mu_G(x)+4\varepsilon\), not \(P=\mu_G\).

The target statement is recoverable by a different argument. In the determinant expansion, any nonmatching term whose long-cycle edge set does not touch some vertex \(v\) has zero expectation because those cycle signs lie in \(G-v\) and their product has mean zero under the stated uniformity. Any remaining nonmatching term whose long cycles touch every vertex covers all vertices, has no fixed point, and therefore contributes only to the constant term \(x^0\). Such terms vanish upon differentiation. Thus \(P(x)=\mu_G(x)+C\) for some constant \(C\), and \(P'(x)=\mu_G'(x)\).

FINAL INVALID 3
~~~~
