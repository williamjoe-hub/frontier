# A correct step number can hide a faulty explanation

[Project overview](../README.md) · [Coded decisions](decisions.csv) · [Reproduce the tables](#reproduce)

Qwen3-14B with thinking identified the first error in **5 of 6** flawed proofs. Five errors were at step 2, so always predicting step 2 would achieve the same count. The model did get the step 3 case right. But when asked separately about the two versions of each main argument, it passed **1 of 3 pairs**. It accepted both versions of one argument and rejected both versions of another.

The distinction also shows up in a direct answer. Qwen identified the right step and proposed a probability of 100% in its counterexample. The union bound under the stated conditions gives an upper bound of 2%. The proposed repair introduced an extra independence assumption. This is the row coded A, main, side A, direct.

## What changes within a pair?

The model sees a single four-step argument in each request. The two versions have the same conclusion and proof text, with one change to the assumptions. The conclusion stays true. A strict pass requires accepting the valid version and naming the first unsupported step in the flawed one.

Three development propositions adapt techniques from [Gilmer on union entropy](https://arxiv.org/abs/2211.09055), [Marcus, Spielman and Srivastava on signed graphs](https://arxiv.org/abs/1304.4132) and [Kim and Oum on tricolored sum-free sets](https://arxiv.org/abs/1708.07263). One proposition builds on earlier development work. Each contributes a main pair and a control pair valid under both assumptions. One also contributes a reversed argument and a control flawed on both sides. These eight pairs reuse the same three propositions.

## What the models returned

| Configuration | Assigned | Parsed | Formatting failures | Token limit | Timed out | Unissued | Only a label | Generated tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen3-14B direct | 16 | 7 | 9 | 0 | 0 | 0 | 0 | 16,905 |
| Qwen3-14B thinking | 16 | 16 | 0 | 0 | 0 | 0 | 15 | 59,842 |
| GPT-OSS-20B high | 16 | 4 | 0 | 4 | 2 | 6 | 2 | 246,023 |

Only a label is a subset of parsed responses. Token totals include reasoning and final text on returned requests, including length stops. The four GPT-OSS final answers were all on valid inputs. **It returned no scoreable verdict on a flawed proof.** Its coverage prevents a comparison of error detection.

| Configuration | Main /3 | Main + reverse /4 | Valid controls /3 | Flawed control /1 | Valid accepted /10 | Flawed rejected /6 | First error /6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen direct | 0 | 0 | 0 | 0 | 0 | 3 | 2 |
| Qwen thinking | 1 | 1 | 1 | 1 | 4 | 5 | 5 |
| GPT-OSS high, incomplete | 0 | 0 | 1 | 0 | 4 | 0 | 0 |

All assigned inputs stay in the denominator. Missing, cut-off and malformed answers count as misses. Each control pair requires both decisions to match the reference exactly, including step numbers. The GPT-OSS zero for first error describes delivery under the budget. None of the six flawed inputs received a final answer.

**Formatting check.** The original parser required one unadorned terminal label. Reading the nine direct answers with Markdown headings or bold markers removed gives 15 rejections in 16 inputs, two correct error locations and still zero main pairs. This diagnostic was added after seeing the direct answers.

**Visible explanations.** Of 18 flawed-input assignments, four had no response, two reached the token limit and six returned just a label. Six had explanations, all in direct mode. AI reviewers saw the flawed arguments and anonymized text without final labels. One explanation justified the gap, one was partial and four were incorrect. None supplied a complete counterexample or repair. These judgments have no independent human agreement estimate.

## Run settings

One local RTX 5080 Laptop GPU, llama.cpp b13360, 40,960 context tokens, and a limit of 38,912 new tokens shared between thinking and the final answer. No separate reasoning cap. Qwen3-14B Q4_K_M used temperature 0.6, top-p 0.95 and top-k 20 in both modes. GPT-OSS-20B MXFP4 used high effort, temperature 1, top-p 1 and top-k 0. Generation seed 20270125, within-block order seed 20270126. The main block ran first. Each call had a fresh context.

Two early thermal stops yielded no response. The affected requests were reissued with identical parameters under additional cooling. Treating each first interruption as a miss leaves the seven outcome counts unchanged. Part of the unused Qwen time went to previously unissued GPT-OSS controls within the 90-minute total local inference allowance. Neither of the later timeouts was retried. No returned answer was regenerated.

## Reproduce

From the repository root with Python 3.11 or later, run

~~~bash
python reasoning/reproduce.py
python reasoning/test_reproduce.py
~~~

The [CSV](decisions.csv) has one row per configuration and assigned input. The script checks the design, recomputes strict scores, prints the two constant baselines and shows both sensitivity checks. The release starts from coded judgments. Prompts, model prose and raw logs remain local. The independent test set stayed sealed.

| Field | Meaning |
|---|---|
| mode, claim, route, side | Configuration, anonymous proposition, argument within that proposition, and assumption version |
| gold, decision | 0 for valid, 1–4 for the first error, −1 for an unavailable decision |
| readable | Same coding after the descriptive Markdown check |
| state | parsed, format, length, timeout or unissued |
| tokens, label_only | Returned generation count and whether the final text consisted of a single accepted label |
| initial_loss | 1 if the first request was interrupted before a response |
| gap, witness, repair | AI review of the visible gap explanation, counterexample and repair. NA covers valid inputs and missing responses. Absent means a response supplied no such evidence. |
