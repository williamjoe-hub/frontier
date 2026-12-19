# Can a model explain the first error?

[Project](../README.md) · [Worked graph example](graph.md) · [Coded decisions](decisions.csv) · [Reproduce](#reproduce)

In the full GPT-OSS-20B run, the model gave a verdict on **5 of 16 inputs**. All five labels were correct. Three answers contained only the label. One explained a valid entropy argument, and one identified the error in a graph argument. That last answer supplied a working counterexample and then [tried to repair the proof with an extra assumption](graph.md).

## Why 0/3 needs context

A model sees one argument per request. In a main pair, changing one premise breaks a step in an otherwise identical proof. The conclusion stays true. Passing requires accepting the valid version and identifying the first unsupported step in the flawed one.

| Proposition and source of the proof technique | Valid side of main pair | Flawed side of main pair | Verdicts across all inputs |
|---|---|---|---:|
| A · [Gilmer, union entropy](https://arxiv.org/abs/2211.09055) | Label only | Token limit | 3/4 |
| B · [Marcus, Spielman and Srivastava, signed graphs](https://arxiv.org/abs/1304.4132) | Token limit | Step 3 with explanation | 2/4 |
| C · [Kim and Oum, tricolored sum-free sets](https://arxiv.org/abs/1708.07263) | Token limit | Token limit | 0/8 |

**Every main pair lacked at least one verdict.** The strict score was 0/3, and there were no complete main pairs on which to assess a change in judgment. All 11 truncated responses had empty final text.

Each proposition also has a control pair valid on both sides. C adds a reversed pair and a control flawed on both sides. These eight pairs reuse three development propositions. The last column includes the controls and the reversed pair.

## Response coverage

Each run contains 16 assignments. “Parsed” requires one unique verdict on the last line. A label with text may still contain mathematical errors.

| Run | Received | Parsed | Label only | Label with text | Format error | Token limit | Timeout | Unissued |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-OSS-20B high · 5090 | 16 | 5 | 3 | 2 | 0 | 11 | 0 | 0 |
| GPT-OSS-20B high · 5080 | 8 | 4 | 2 | 2 | 0 | 4 | 2 | 6 |
| Qwen3-14B thinking · 5080 | 16 | 16 | 15 | 1 | 0 | 0 | 0 | 0 |
| Qwen3-14B direct · 5080 | 16 | 7 | 0 | 7 | 9 | 0 | 0 | 0 |

The 5090 run started from the first input and used the same order, prompts, sampling parameters and seed as the 5080 GPT-OSS run. The two runs are scored separately. Hardware, backend and time limits changed together.

## Strict scores

A missing, truncated or malformed decision counts as a miss. “Both parsed” counts main pairs with two readable decisions under the original parser. A control passes only if both decisions match the reference, including the step on flawed inputs.

| Run | Both parsed /3 | Main passed /3 | Main + reverse /4 | Valid controls /3 | Flawed control /1 | Accepted valid /10 | Rejected flawed /6 | First error /6 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-OSS high · 5090 | 0 | 0 | 0 | 1 | 0 | 4 | 1 | 1 |
| GPT-OSS high · 5080 | 0 | 0 | 0 | 1 | 0 | 4 | 0 | 0 |
| Qwen thinking · 5080 | 3 | 1 | 1 | 1 | 1 | 4 | 5 | 5 |
| Qwen direct · 5080 | 2 | 0 | 0 | 0 | 0 | 0 | 3 | 2 |

Always accepting gives 10/16 correct verdicts. Always predicting step 2 gives 5/6 correct locations, matching the Qwen thinking count. Both constant rules pass zero main pairs.

## How explanations were checked

The review separates the reason for the gap, the proposed counterexample and the repair. AI reviewers examined flawed inputs with final verdict labels removed. These are qualitative judgments without a human agreement estimate.

- **5090 replay.** Only one of six flawed inputs produced visible text. Its graph and cycle cover refute step 3. We credited the witness, gave partial credit for the explanation because of an incorrect edge count, and marked the repair wrong. The [worked example](graph.md) derives the missing argument.
- **Original 5080 runs.** Six of 18 flawed-input assignments contained explanations, all in direct mode. One correctly explained the gap, one was partial and four were wrong. None supplied a complete witness or repair. On A, main, side A, Qwen named the correct step but proposed a probability of 100% where the union bound gives at most 2%.

<details>
<summary>Run settings and sensitivity checks</summary>

All runs used llama.cpp b13360 with a 40,960-token context, up to 38,912 new tokens shared by reasoning and final text, and no separate reasoning cap. Each request had a fresh context. Generation seed 20270125, order seed 20270126, main pairs first. GPT-OSS-20B MXFP4 used high effort, temperature 1, top-p 1 and top-k 0. Qwen3-14B Q4_K_M used temperature 0.6, top-p 0.95 and top-k 20.

The RTX 5090 CUDA replay generated 545,865 tokens in a 49-minute, 13-second allocation. No request timed out or was retried. The wall-time limit was 100 minutes.

The original RTX 5080 Laptop GPU runs shared 90 minutes. Two early thermal interruptions were retried before any response was available for those inputs. Scoring those initial losses as misses leaves the strict scores unchanged. Unused Qwen time went to previously unissued GPT-OSS controls. Two later timeouts were not retried. Returned generations totaled 246,023 tokens for GPT-OSS, 59,842 for Qwen thinking and 16,905 for Qwen direct.

The original parser required an unadorned terminal label. Removing Markdown headings and bold markers afterward gives 15 rejections in 16 direct answers, two correct error locations and still zero main pairs. This diagnostic does not change the reported scores.

</details>

## Reproduce

Use Python 3.11 or newer at the repository root. The first script recomputes both tables and the baselines. The last verifies the graph counterexample independently.

```bash
python reasoning/reproduce.py
python reasoning/test_reproduce.py
python reasoning/verify_graph.py
```

[decisions.csv](decisions.csv) contains 64 coded rows. Full prompts, verbatim replies and runtime logs are excluded.

| Field | Meaning |
|---|---|
| mode | `direct` and `think` for Qwen, `high` for the original GPT-OSS run, `high_5090` for the full replay |
| claim, route, side | Proposition A–C, argument within the proposition, and premise version |
| gold, decision, readable | Reference, strict decision and Markdown diagnostic. 0 means valid, 1–4 mark the first error, −1 denotes no usable decision. |
| state, tokens | Parsed, format, length, timeout or unissued, and returned generation tokens |
| label_only, initial_loss | Flags for a parsed label without explanation and an interrupted first attempt |
| gap, witness, repair | Review of the explanation, counterexample and repair. NA covers valid inputs and missing responses. Absent means the response supplied no such evidence. |
