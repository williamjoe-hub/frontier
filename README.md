# When does a proof stop working?

**Zijia Qiao** · Computer Science, University of Science and Technology of China

Independent student project inspired by [MathDB Frontier](https://announcements.surf.caltech.edu/index.cfm?event=ViewAODetail&formType=AO_CIT&id=3020&inFrame=&type=SURF)

[**Two-page brief**](docs/proof-checking.pdf) · [**Interactive examples**](https://williamjoe-hub.github.io/frontier/) · [中文简报](docs/proof-checking-zh.pdf) · [中文演示](https://williamjoe-hub.github.io/frontier/#zh)

I changed one assumption while keeping the theorem true and the proof text identical. Can a model identify the first step that breaks and give a counterexample that satisfies the new assumptions?

**Astra and DeepSeek Flash both located and explained the first error in all 12 flawed proofs. Of the 24 counterexamples they gave, 23 worked as written.**

## One index changes the result

In [a proof about Lorentzian polynomials](audit/examples/G.md), DeepSeek correctly challenged a claim about real roots. Its proposed counterexample contained this sum.

$$
4\sum_{i,j,k\in\{x,y,z\},\ i\ne j} i^2j
$$

The summand never uses $k$. Each term appears three times, so the coefficient of $x^2z$ is 12. The resulting cubic fails the Lorentzian assumption. [Checking the Hessian](audit/README.md#what-the-score-misses) shows that **deleting just $k$ makes the counterexample work**. That edit would bring both models to 12/12. The table scores each answer as submitted.

| Development results | Astra | DeepSeek Flash |
|---|---:|---:|
| Accepted a valid proof | 36/36 | 36/36 |
| Located and explained the first error | 12/12 | 12/12 |
| Supplied a valid counterexample | 12/12 | 11/12 |
| Proposed a viable proof repair | 12/12 | 11/12 |

Each model received 48 arguments separately. The 12 propositions each contribute a pair where one proof fails and a control pair where both work. The first error occurs three times at each of steps 1–4. DeepSeek's incomplete repair was in a different case, D.

AI assisted with construction. Two AI reviewers assessed each response to a flawed proof with model names hidden, followed by AI adjudication and exact checks. Human agreement is unmeasured. The [audit](audit/README.md) documents the grading decisions, ambiguous cases and run settings.

## Inspect the evidence

The [interactive demo](https://williamjoe-hub.github.io/frontier/) includes six complete prompts and twelve original answers. Each link below opens the corresponding transcript.

- [Signed graphs](audit/examples/B.md) · Can two triangles cover every vertex without using the bridge?
- [Lorentzian cubics](audit/examples/G.md) · Does the proposed polynomial satisfy the premise?
- [Slice rank](audit/examples/C.md) · Which index must be smaller for the determinant argument to work?

**A next experiment for MathDB Frontier.** Start with a formerly open problem and isolate one inference from its published proof. Change a single assumption and ask for a counterexample to the failed inference that a short program can verify.

## Reproduce the checks

Run `python audit/reproduce.py` from the repository root with Python 3.11 or newer. It recomputes the tables from [decisions](audit/decisions.csv) and [ratings](audit/reviews.csv), checks the public verdicts and verifies the constructions in B, C and G. It runs offline. The independent test set remains sealed.

<details>
<summary>Earlier studies and their reproduction commands</summary>

These studies used different tasks or model settings. Their scores are reported separately.

| Study | Finding |
|---|---|
| [Earlier reasoning study](reasoning/README.md) | Qwen3-14B with thinking located 5/6 errors, the same count as always guessing step 2. |
| [Calibration across five models](calibration/README.md) | In 10 of 11 new passes, the model had already flagged the right step. The change was accepting the valid proof. |
| [Original pilot](pilot/README.md) · [Pilot demo](https://williamjoe-hub.github.io/frontier/pilot.html) | Qwen3-8B passed 2/20 changed-premise pairs and Qwen3-14B passed 5/20. |

```bash
python reasoning/reproduce.py
python reasoning/verify_graph.py
python calibration/reproduce.py
python pilot/reproduce.py
```

</details>
