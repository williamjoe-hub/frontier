# Does the counterexample work?

[Project](../README.md) · [Decisions](decisions.csv) · [Independent ratings and adjudication](reviews.csv) · [Offline checks](reproduce.py)

Astra and DeepSeek Flash each found the first gap in **12 of 12** flawed arguments. Both explained the local mistake in every case. **23 of the 24 proposed counterexamples worked as written.** One extra summation index accounts for the remaining case.

## What the score misses

In [G, side B](examples/G.md#side-b--first-error-in-step-1), the proof assumes that a Lorentzian polynomial must have real roots along certain one-variable sections. Both models rejected that inference. DeepSeek proposed a cubic containing the term

$$
4\sum_{i,j,k\in\{x,y,z\},\ i\ne j} i^2j .
$$

The summand ignores $k$, so every mixed term has coefficient **12**. The Hessian of the derivative with respect to $z$ then has a positive definite two-by-two principal block. This violates the premise that the cubic is Lorentzian.

| Reading | Mixed coefficient | Principal determinant | Witness |
|---|---:|---:|---|
| Original response | 12 | $24^2-12^2=432$ | Fails a premise |
| Delete the unused index | 4 | $8^2-12^2=-80$ | Works |

With that edit, the full Hessian of each first derivative has determinant 32 and one positive eigenvalue. The cubic has full support. Its section $t^3+8t^2+20t+10$ has discriminant $-780$, so it retains nonreal roots after a sufficiently small perturbation. The original answer gets explanation credit and misses witness credit. Accepting this single edit changes DeepSeek's witness count to 12/12.

Astra used $8(x+y+z)^3-z^3$. Its perturbed section is $(16+8t)^3-(2+2t)^3$. The two linear factors inside the cubes never vanish together, so the quadratic factor of this difference of cubes has no real root.

## Results on 12 development propositions

Each proposition contributes a main pair and a control pair. One assumption changes within each pair while the proof text stays fixed. One main argument breaks and its conclusion remains true. Both control arguments still work. Each prompt was presented alone, once per system. Each first-error position occurs three times.

| Measure | Astra | DeepSeek Flash |
|---|---:|---:|
| Completed with a readable verdict | 48/48 | 48/48 |
| Accepted valid proofs | 36/36 | 36/36 |
| Rejected flawed proofs and located the first error | 12/12 | 12/12 |
| Passed both main and control pairs | 12/12 | 12/12 |
| Explained the decisive gap | 12/12 | 12/12 |
| Supplied a valid local counterexample | 12/12 | 11/12 |
| Located, explained without extra error and supplied a valid counterexample | 12/12 | 11/12 |
| Gave a viable repair route | 12/12 | 11/12 |
| Met all of the above on the flawed response | 12/12 | 10/12 |

DeepSeek's two misses concern different propositions. In **D** the example works, but the answer gives no rule for revealing coordinates or controlling the remaining budget. In **G** the example fails, but the tangent-line repair works using [closure under nonnegative substitutions, Theorem 2.10](https://arxiv.org/pdf/1902.03719). Its pointwise Hessian argument alone leaves that closure step unjustified.

The first three propositions reuse earlier development material. The next nine are new. On those nine the combined location, clean explanation and witness count was 9/9 for Astra and 8/9 for Flash. The only discordant case turns on the unused index. These data do not establish a ranking.

## Inspect the evidence

The links in the first column show three complete main pairs, including the two submitted prompts and four visible answers per proposition. B and C revisit the earlier study. G is the single failed witness. The other rows are available as coded decisions and ratings. Sources identify the mathematical techniques behind the adapted arguments.

| Case | Mathematical starting point | First gap | What needs checking |
|---|---|---:|---|
| A | [Union entropy](https://arxiv.org/abs/2211.09055) | 2 | Separate independence from the past need not imply joint independence. |
| [B](examples/B.md) | [Signed graphs](https://arxiv.org/abs/1304.4132) | 3 | A component can close its cycle without using a cut edge. |
| [C](examples/C.md) | [Slice rank](https://arxiv.org/abs/1708.07263) | 2 | A second permutation can cancel the diagonal product. |
| D | [Negative regression](https://arxiv.org/abs/1804.10084) | 1 | Revealing one bit can change the suffix expectation by more than its cost. |
| E | [Skew set pairs](https://arxiv.org/abs/1907.06019) | 3 | Two deletions may erase the entire cross-intersection. |
| F | [Resampling trees](https://arxiv.org/abs/1102.2853) | 4 | The relaxed recurrence counts triples the hypothesis omits. |
| [G](examples/G.md) | [Capacity](https://arxiv.org/abs/0711.3496) and [Lorentzian polynomials](https://arxiv.org/abs/1902.03719) | 1 | A section can have nonreal roots. |
| H | [Quantum relative entropy](https://arxiv.org/abs/1512.06117) | 2 | Entrywise application to blocks can destroy positivity. |
| I | [Volume and contact points](https://arxiv.org/abs/math/9201205) | 4 | Counting primal vertices does not count polar vertices. |
| J | [Sumset growth](https://arxiv.org/abs/1101.3507) | 1 | Equal sums of multiplicities need not give equal sums of reciprocals. |
| K | [Tree decompositions](https://arxiv.org/abs/1110.4765) | 3 | A shortest path inside a member can have a shortcut outside it. |
| L | [Four-cycle counts](https://arxiv.org/abs/math/0702004) | 4 | Two component averages can be ordered in opposite directions. |

## How the judgments were made

The parser requires normal completion and exactly one decision line, at the end. Zero denotes a valid proof and 1–4 denote the first unsupported step. Each main pair needs two exact decisions. The unit of comparison is a proposition, with four related prompts.

Two fresh AI reviewer sessions independently examined each flawed response in batches of six with system names, usage and reference labels hidden. The final answer line stayed visible. An AI adjudicator checked the mathematics, including finite enumeration and exact arithmetic where possible. These are AI judgments. Human agreement has yet to be measured.

The two reviewer columns in [reviews.csv](reviews.csv) encode first step, explanation, witness, repair and extra error, separated by slashes. The remaining columns give the adjudication. A 2 identifies the exact failure and explains why, 1 gives a partial reason and 0 gives no correct reason. A witness must meet the assumptions and contradict the local assertion. A sound repair needs a viable replacement inference. A complete proof is a higher bar. Extra errors are recorded separately.

Reviewers agreed on all 24 step, explanation and witness labels, 22/24 repair labels and 23/24 extra-error labels. Three distinctions matter for interpreting those counts.

- **E.** The main reading retains the size ordering in the question when DeepSeek invokes a set-pair bound. Dropping that ordering would make the cited formulation false and cost one clean explanation. For example, list the two-element subsets of a three-element set before its singletons, pair each with its complement and add a shared point on both sides. The reciprocal binomial weights sum to 2.
- **H.** Astra called the Schur complement “nonpositive.” The displayed matrix has eigenvalues $-1,1$. We credited the intended failure of positive semidefiniteness. Reading the word as negative semidefinite would cost one clean explanation. DeepSeek attributed the input lower bound to unitality. The input is positive definite by assumption and unitality passes the bound to the image. Treating that attribution as substantive would likewise cost one clean explanation. Both counterexamples survive.
- **L.** DeepSeek proposed a specific operator bound and paired eigenvalues. We credited the route. Its answer omitted the estimate coupling different components. The [separate proof developed in the audit](operator.md) supplies it. Counting this as a bare claim instead would reduce Flash's repair count to 10/12.

## Run settings and checks

Astra used the Codex subscription client requesting `gpt-6.3-astra` at `ultra`, in fresh tool-free sessions. The client reported 20,708 reasoning tokens in total. The server-side budget was unobserved. DeepSeek used the official `deepseek-flash` alias (V4.1 Flash at run time), thinking enabled, `max` effort and a 384,000 generation limit per prompt. The API reported 1,014,712 reasoning tokens. These counters use different serving systems. The [earlier V4-Pro run](../reasoning/README.md) is a separate experiment.

Both completed runs had zero unissued inputs and zero truncations. A separate local Qwen3.5-9B run paused after 14 completions, with 5 interrupted and 29 unsent. It is excluded from these comparisons. Input order seed was 20270130 and anonymous grouping seed was 20270131. Neither remote run set a sampling seed. The independent test set remains sealed.

Run `python audit/reproduce.py` from the repository root. It recalculates the tables from the CSV files, compares visible verdicts with the coded rows and checks the transcribed constructions in B, C and G. The mathematical ratings remain review judgments.
