# When does a proof stop working?

**Zijia Qiao** · Computer Science, University of Science and Technology of China

Independent pilot for [MathDB Frontier](https://announcements.surf.caltech.edu/index.cfm?event=ViewAODetail&formType=AO_CIT&id=3020&inFrame=&type=SURF) · December 2026

[Reasoning study](reasoning/README.md) · [Five-model study](calibration/README.md) · [Interactive demo](https://williamjoe-hub.github.io/frontier/) · [Two-page research note](docs/proof-checking.pdf) · [中文简报](docs/proof-checking-zh.pdf) · [Pilot results](results/README.md) · [Pilot methods](docs/methods.md)

A theorem can remain true after a change in assumptions even when its proof breaks. **Can a model tell which step lost its justification?**

## Does a correct step number mean the model understood the gap?

In a small study of three propositions, Qwen3-14B with thinking located the first error in **5 of 6 flawed arguments**. Always guessing step 2 would also score 5/6. The model passed **1 of 3 main pairs** when it also had to accept the valid proof. In direct mode, one answer identified the right step and then proposed a counterexample that violated a probability bound.

GPT-OSS-20B at high reasoning effort returned four final answers, all on valid inputs. No flawed input received a scoreable verdict. The [reasoning study](reasoning/README.md) separates missing answers, formatting failures and mathematical errors, with [coded decisions](reasoning/decisions.csv) and [offline scoring](reasoning/README.md#reproduce).

## Five-model follow-up · Which side of the pair improved?

In a follow-up, I fitted a calibration rule to Qwen3-8B scores, then applied it to four other models. Each target was evaluated on 32 pairs that required a change of verdict across 16 development propositions. A strict success means accepting the valid proof and locating the first error in its flawed counterpart. Adding a paired loss raised strict successes from **5 to 15 out of 128 model–pair evaluations**. Eleven cases improved and one regressed.

**In 10 of those 11 gains, the verifier had already found the gap.** The change was that it accepted the valid proof. The primary five-class log loss worsened from 1.803 to 1.881. A higher pair count can hide a decline in first-error localization.

[Read the study and worked example](calibration/README.md) · [Methods](calibration/methods.md) · [Reproduce the comparison](calibration/README.md#reproduce)

## Original 20-claim pilot

I tested 20 pairs of arguments. In each pair, the conclusion and all four steps were identical. I changed one assumption and showed the two versions separately. To pass, a model had to accept the valid version, reject the flawed one and identify the first unsupported step. **Qwen3-8B passed 2 of 20 pairs. Qwen3-14B passed 5 of 20.**

### A proof that depends on one implication

The example comes from a result related to [Frankl’s union-closed sets conjecture](https://mathdb.com/p/ef932239cc80/union-closed-sets-conjecture). Let a union-closed family have *m* members, one of which is *S* = {x, y, z}. Some element of *S* occurs in at least *m*/3 members.

The proof makes a crucial assertion at step 2. **Every member missing *x* is disjoint from *S*.** Does the assumption justify that step?

| Assumption | What follows |
|---|---|
| **A.** Every member containing *y* or *z* also contains *x*. | Step 2 follows by contraposition. After taking the union with *S*, removing *S* recovers the original member. |
| **B.** Every member containing *x* also contains both *y* and *z*. | Step 2 fails. The family {∅, {y}, S} satisfies B. Its member {y} misses *x* but meets *S*. |

![Reference and model verdicts under assumptions A and B. Qwen3-8B reversed both verdicts. Qwen3-14B marked step 3 in both versions.](docs/premise-change.png)

The 14B model flagged step 3 both times. Under B, taking the union with *S* does send both ∅ and {y} to *S*, but the first error is one step earlier. [Page 1 of the note](docs/proof-checking.pdf) gives the complete argument and a proof of the claim that works under either assumption.

### What the scores capture

| Test | Qwen3-8B | Qwen3-14B |
|---|---:|---:|
| One proof, correct verdict | 61/120 | 84/120 |
| Same assumptions, both verdicts correct | 10/80 | 34/80 |
| Same assumptions, both verdicts and first error correct | 5/80 | 24/80 |
| Same proof, changed assumption, both verdicts and first error correct | **2/20** | **5/20** |

Each claim contributes six inputs, four pairs with fixed assumptions and one pair that requires a change in verdict. The rows reuse responses from the same 20 claims.

**What happened in the other 15 pairs?** Qwen3-14B accepted both versions in four pairs and rejected both in eleven. The [full breakdown](results/README.md) also shows how often models changed their verdict when the proof should have kept its status.

**Did a correct step number come with a correct explanation?** I reviewed 20 responses to flawed proofs with the model name and final verdict hidden. Nine named the correct step. Six of those explained the flaw correctly, two gave an incorrect reason and one gave no reason. The [review protocol](docs/methods.md#human-review) describes the sample and two guided pilot ratings.

### Explore the pilot data

- Open the demo in [English](https://williamjoe-hub.github.io/frontier/) or [中文](https://williamjoe-hub.github.io/frontier/#zh). Explore the union-closed family example, compare the two pairing rules and see how a hint changes the errors each model finds. An [offline HTML copy](demo/index.html) is also available.
- Inspect the [120 coded inputs](results/decisions.csv) and [20 review labels](results/reviews.csv). The [data dictionary](docs/methods.md#data-dictionary) explains each column.

To recompute and check [the pilot tables](results/README.md), run the following command from the repository root with Python 3.10 or newer. It uses only the standard library.

```bash
python analysis/reproduce.py
```

The original pilot release contains the worked example, decision labels and human ratings. The full question bank and verbatim model outputs remain local, so the script reproduces the scoring from recorded decisions.

## A next test for Frontier

Can a verifier identify the assumption each inference needs? I plan to compare explicit assumption checks with direct judgments under the same query budget, including control pairs where the proof should keep its status.

The next development round should balance the first-error positions and check that a model can give a verdict, a counterexample and a repair within its generation budget.
