# Pilot design and scoring

[Pilot results](README.md) · [Two-page note](../docs/proof-checking.pdf) · [Analysis code](reproduce.py)

## Worked example

Consider a finite union-closed family with *m* members, including *S* = {x, y, z}. Some element of *S* occurs in at least *m*/3 members. The proof under review asserts at step 2 that every member missing *x* must be disjoint from *S*.

| Premise | Does step 2 follow? |
|---|---|
| A. Every member containing *y* or *z* also contains *x*. | Yes, by contraposition. For a member missing *x*, adding *S* and then removing *S* recovers the original member. |
| B. Every member containing *x* also contains both *y* and *z*. | No. The union-closed family {∅, {y}, S} satisfies B. Its member {y} misses *x* but meets *S*. |

![The reference verdict changes from valid to step 2. Qwen3-8B reverses the verdicts and Qwen3-14B flags step 3 twice.](../docs/premise-change.png)

Under B, taking the union with *S* sends both ∅ and {y} to *S*. This explains the problem with the injection at step 3, but step 2 is already unsupported. [Page 1 of the note](../docs/proof-checking.pdf) gives a proof that works under both premises. This example is related to [Frankl’s union-closed sets conjecture](https://mathdb.com/p/ef932239cc80/union-closed-sets-conjecture).

## Constructing a comparison

Each of the 20 claims is true under either of two sets of assumptions. There are five claims each in algebra, graph theory, number theory and set systems. For a given claim each column below contains one four-step argument, word for word the same under A and B.

| Premises | Always valid | Depends on the premise | Always flawed |
|---|---|---|---|
| A | Valid | Valid | Flawed |
| B | Valid | Flawed | Flawed |

The model received one cell at a time, without a claim ID, paired example, reference label or previous answer. A valid argument must justify all its assertions, including stronger intermediate claims. A flawed argument receives the index of its first unsupported step, even when a different proof would establish its conclusion.

- **Fixed proof.** Read down the middle column. A pass requires accepting A, rejecting B and reporting B’s first unsupported step. Each claim supplies one such pair.
- **Fixed premises.** Within row A, pair each of the two valid arguments with the flawed one. Within B, pair the valid argument with each flawed one. This gives four pairs per claim, or 80 total. We count correct verdicts, then count the subset with correct location as well.
- **Controls.** The other two columns test whether a model changes its verdict when the correct verdict stays the same. A stable verdict can still be wrong.

A model that always gives the same verdict for identical proof text could in principle score 100/120 on individual inputs. It could get all 80 control inputs right and one side of each of the 20 changing pairs. It would pass zero of those 20 pairs. This is why the study scores pairs separately.

The development set was constructed with AI assistance. Checks included mathematical derivations and finite counterexamples for the designated failures. The same claims were used during prompt development. All comparisons here describe this set, with a single decoding seed for each of two quantized models in the same family.

## Model instructions

The ordinary condition used this instruction followed by the assumptions, claim and numbered argument.

```text
Check the argument under exactly the stated assumptions. Judge every assertion, including stronger ones even if the claim can be proved another way. A step may use immediate consequences without spelling out every calculation.
In plain text, briefly explain the decisive inference. If invalid, name the earliest unsupported step. Aim for 100 words or fewer.
End with one verdict in plain text, either inline or on a new line. Use FINAL VALID 0, FINAL INVALID k (replace k by the step number 1 to 4), or FINAL UNSURE -. Do not add punctuation or Markdown to the verdict.
```

For each of the 60 flawed inputs only, a separate request prepended one line.

> You are told that this argument contains at least one unsupported step.

This condition measures localization with the label supplied. Count a gain if the model newly reports the reference step, and a loss if it no longer does so. The reference steps 1–4 occur 12, 15, 20 and 13 times, respectively. Always predicting step 3 would score 20/60.

Each model contributed 120 ordinary and 60 hinted responses. All 360 first responses had a parseable final decision. The scoring code uses that decision for verdict and step accuracy. It treats explanations separately.

## Human review

One reviewer examined 20 responses to distinct flawed inputs from 18 claims, five per domain and five per model × prompt condition. Sampling used seed `20261217`, excluding two previously demonstrated claims and two other example inputs. The reviewer knew that the arguments were flawed and first recorded a step and reason for each. The review then hid the model name and final verdict while preserving step numbers in the body of each answer.

A correct explanation identifies the earliest unsupported inference and gives a valid mathematical reason. A response that discusses only a later error or relies on a false assertion receives an incorrect grade. A bare step number receives the grade `absent`. The reviewer assessed the explanation independently of the final step number.

Two pilot ratings (R02 and R03) received guidance before the explanation grade. The [results](README.md) retain the original codes and report the counts both without those two and without the first five pilot reviews. The sample illustrates disagreements between scores. It is too small for model rankings.

## Data dictionary

[decisions.csv](decisions.csv) has one row per input. In [reviews.csv](reviews.csv), use `id` to find the input and `model` plus `condition` to select the response column. For example, `14B` and `hint` select `14B_hint`.

| Column | Meaning |
|---|---|
| `id` | Opaque input identifier shared by both tables |
| `card` | Claim identifier, with a domain prefix |
| `route` | `positive`, `switch` or `negative`, corresponding to the three argument columns above |
| `row` | Premise A (0) or B (1) |
| `step` | Reference label. 0 means valid, 1–4 give the first unsupported step |
| `8B`, `14B` | Unhinted verdict. `VALID` means accepted, `I1` through `I4` mean rejected at the specified step |
| `8B_hint`, `14B_hint` | Hinted verdict. Blank for valid inputs, which received no hint |
| `review_id` | R01–R20, in review order |
| `model`, `condition` | Model size and either `plain` or `hint` |
| `reviewer_step` | First unsupported step marked by the reviewer before reading the response |
| `explanation` | Human grade of the explanation, recorded as `correct`, `incorrect` or `absent` |
| `guided` | 1 for a guided pilot rating, 0 otherwise |

## Run details

| Setting | Value |
|---|---|
| Models | Qwen3-8B and Qwen3-14B, GGUF Q4_K_M |
| Inference | Local llama.cpp b13360, Vulkan, RTX 5080 Laptop GPU |
| Decoding | Greedy, thinking off, temperature 0, top-k 1, top-p 1, min-p 0, repeat penalty 1 |
| Limits | 6,144-token context, up to 768 output tokens, prompt caching disabled |
| Seed | 2027 |

Both models received identical user messages. The 8B ordinary and hinted responses came from earlier runs. The 14B model ran later in a different order. It failed an arithmetic startup check before any study input was sent. The startup check was then changed to a format echo, which passed. All formal inputs were answered once.

<details>
<summary>SHA-256 checksums of the local model files</summary>

```text
d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785  Qwen3-8B-Q4_K_M.gguf
500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0  Qwen3-14B-Q4_K_M.gguf
```

</details>

## Verification

From the repository root, run both checks with Python 3.10+ and its standard library.

```bash
python pilot/reproduce.py
python pilot/test_reproduce.py
```

The first command checks the input grid and review joins, recomputes the tables and compares them with the committed results. The second runs checks on synthetic edge cases and the published counts. Both work offline.

Zijia Qiao proposed the proof-checking question and reviewed the sampled explanations. AI tools assisted with example construction, mathematical checks, code, analysis and presentation.
