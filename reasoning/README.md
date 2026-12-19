# Can a model explain the first error?

[Project](../README.md) · [Worked graph example](graph.md) · [Coded decisions](decisions.csv) · [Reproduce](#reproduce)

**Astra passed all three main pairs.** It accepted all 10 valid arguments and located the first error in all 6 flawed ones. DeepSeek-V4-Pro returned 12 correct verdicts with explanations. Its four missing verdicts were all flawed versions of one slice-rank proposition, where it reached the token limit during reasoning.

## What changed between the two proofs?

A model sees one argument per request. In a main pair, changing one premise breaks a step in an otherwise identical proof. The conclusion stays true. Passing requires accepting the valid version and identifying the first unsupported step in the flawed one.

| Proposition and source of the proof technique | First error in main pair | Astra valid | Astra flawed | DeepSeek valid | DeepSeek flawed |
|---|---|---:|---:|---:|---:|
| A · [Gilmer, union entropy](https://arxiv.org/abs/2211.09055) | Step 2 | 3/3 | 1/1 | 3/3 | 1/1 |
| B · [Marcus, Spielman and Srivastava, signed graphs](https://arxiv.org/abs/1304.4132) | Step 3 | 3/3 | 1/1 | 3/3 | 1/1 |
| C · [Kim and Oum, tricolored sum-free sets](https://arxiv.org/abs/1708.07263) | Step 2 | 4/4 | 4/4 | 4/4 | 0/4 |

The counts show exact decisions across all eight pairs. Each proposition has a control pair valid on both sides. C also has a reversed pair and a control flawed on both sides.

**Why the index matters in C.** The proof sums over $j$ and needs an upper triangular matrix with rows indexed by $i$ and columns by $k$. Both versions assume $i+j<2k$ for off-diagonal nonzero entries. With $3i<2j+k$, doubling the common inequality and adding the second gives $5i<5k$. Swapping $i$ and $j$ in just the second inequality gives $5j<5k$ instead. That controls the index the proof sums away. DeepSeek explained the valid inference. Its truncated response leaves open whether it detected the gap on the other side.

**Astra’s counterexample.** In the flawed version, Astra constructed vectors over the field of three elements that satisfy the order constraints. They give a two-by-two principal submatrix with all four entries equal to 1. The diagonal product is 1, but the second permutation contributes −1, so the determinant is 0. Summing over $i$ instead leaves $j$ and $k$ as the matrix indices. Now $j<k$ puts every nonzero off-diagonal entry above the diagonal, restoring the proof.

## Response coverage

Each run contains 16 assignments. “Parsed” requires one unique verdict on the last line. A label with text may still contain mathematical errors.

| Run | Received | Parsed | Label only | Label with text | Format error | Token limit | Timeout | Unissued |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Astra | 16 | 16 | 0 | 16 | 0 | — | 0 | 0 |
| DeepSeek-V4-Pro max · API | 16 | 12 | 0 | 12 | 0 | 4 | 0 | 0 |
| GPT-OSS-20B high · 5090 | 16 | 5 | 3 | 2 | 0 | 11 | 0 | 0 |
| GPT-OSS-20B high · 5080 | 8 | 4 | 2 | 2 | 0 | 4 | 2 | 6 |
| Qwen3-14B thinking · 5080 | 16 | 16 | 15 | 1 | 0 | 0 | 0 | 0 |
| Qwen3-14B direct · 5080 | 16 | 7 | 0 | 7 | 9 | 0 | 0 | 0 |

The dash indicates that Astra did not report a token-limit status. All 16 turns completed with a final answer. The 5090 run restarted from the first input and used the same order, prompts, sampling parameters and seed as the 5080 GPT-OSS run. Hardware, backend and time limits changed together. All five verdicts in the 5090 run were correct, but each main pair lacked at least one verdict.

## Strict scores

A missing, truncated or malformed decision counts as a miss. “Both parsed” counts main pairs with two readable decisions under the original parser. A control passes only if both decisions match the reference, including the step on flawed inputs.

| Run | Both parsed /3 | Main passed /3 | Main + reverse /4 | Valid controls /3 | Flawed control /1 | Accepted valid /10 | Rejected flawed /6 | First error /6 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Astra | 3 | 3 | 4 | 3 | 1 | 10 | 6 | 6 |
| DeepSeek-V4-Pro max · API | 2 | 2 | 2 | 3 | 0 | 10 | 2 | 2 |
| GPT-OSS high · 5090 | 0 | 0 | 0 | 1 | 0 | 4 | 1 | 1 |
| GPT-OSS high · 5080 | 0 | 0 | 0 | 1 | 0 | 4 | 0 | 0 |
| Qwen thinking · 5080 | 3 | 1 | 1 | 1 | 1 | 4 | 5 | 5 |
| Qwen direct · 5080 | 2 | 0 | 0 | 0 | 0 | 0 | 3 | 2 |

Always accepting gives 10/16 correct verdicts. Always predicting step 2 gives 5/6 correct locations, matching the Qwen thinking count. Both constant rules pass zero main pairs.

## How explanations were checked

The review separates the reason for the gap, the proposed counterexample and the repair. AI reviewers examined flawed inputs with final verdict labels removed. These are qualitative judgments without a human agreement estimate.

- **Astra.** Reviewers credited the explanation, counterexample and repair on all six flawed inputs. We checked all 378 index triples across the four slice-rank constructions, enumerated 64 sign assignments for the graph and checked the entropy example with exact fractions for $n=2,3,4$. Two slice-rank answers used the same construction. The graph repair implicitly restricts its cancellation argument to permutations with at least one long cycle. Matchings are counted separately.
- **DeepSeek, entropy.** A four-bit distribution preserved independence of every three bits while changing the conditional probability in step 2. The repair bounded that probability using the individual marginals. Exact enumeration confirmed the counterexample.
- **DeepSeek, signed graph.** Two triangles joined by a bridge refute step 3. The repair shows that terms covering every vertex contribute only a constant, which disappears on differentiation. The witness score credits the cycle cover. In a separate check of the optional sign construction, reviewers made the uniform starting law and the fair independent bridge sign explicit. A [worked example](graph.md) of this proposition was public before the API run.
- **GPT-OSS, 5090 replay.** Only one of six flawed inputs produced visible text. Its graph and cycle cover refute step 3. We credited the witness, gave partial credit for the explanation because of an incorrect edge count, and marked the repair wrong. The [worked example](graph.md) derives the missing argument.
- **Original 5080 runs.** Six of 18 flawed-input assignments contained explanations, all in direct mode. One correctly explained the gap, one was partial and four were wrong. None supplied a complete witness or repair. On A, main, side A, Qwen named the correct step but proposed a probability of 100% where the union bound gives at most 2%.

<details>
<summary>Run settings and sensitivity checks</summary>

Each input used a fresh context. The input order used seed 20270126, main pairs first. The DeepSeek, GPT-OSS and Qwen runs shared a cap of 38,912 new tokens for reasoning and final text. Astra used a different generation budget. These are descriptive results on the same development inputs. Parts of the graph and slice-rank arguments were already public before the Astra run.

On 19 December 2026, we requested `gpt-6.3-astra` with `ultra` effort through Codex CLI in 16 distinct ephemeral sessions, one attempt per input. Each session used an empty working directory with project instructions, memory and search disabled. No tool calls were observed. We set a 15-minute timeout per input, with no explicit output-token cap or generation seed. The CLI reported 12,859 output tokens including 5,287 reasoning tokens. It supplied no independently verified server revision or API finish reason. We applied the same strict last-line parser after a clean turn with one final answer.

DeepSeek Chat Completions returned the model ID `deepseek-v4-pro` on 19 December 2026. Thinking was enabled with `reasoning_effort=max`, default sampling, no tools and no generation seed. The service supplied no separate pinned revision. Each input was sent once. Of 357,444 generated tokens, the API reported 351,464 reasoning tokens. All four truncated responses used their full allowance on reasoning.

Local runs used llama.cpp b13360 with a 40,960-token context, no separate reasoning cap and generation seed 20270125. GPT-OSS-20B MXFP4 used high effort, temperature 1, top-p 1 and top-k 0. Qwen3-14B Q4_K_M used temperature 0.6, top-p 0.95 and top-k 20.

The RTX 5090 CUDA replay generated 545,865 tokens in a 49-minute, 13-second allocation. No request timed out or was retried. The wall-time limit was 100 minutes.

The original RTX 5080 Laptop GPU runs shared 90 minutes. Two early thermal interruptions were retried before any response was available for those inputs. Scoring those initial losses as misses leaves the strict scores unchanged. Unused Qwen time went to previously unissued GPT-OSS controls. Two later timeouts were not retried. Returned generations totaled 246,023 tokens for GPT-OSS, 59,842 for Qwen thinking and 16,905 for Qwen direct.

The original parser required an unadorned terminal label. Removing Markdown headings and bold markers afterward gives 15 rejections in 16 direct answers, two correct error locations and still zero main pairs. This diagnostic does not change the reported scores.

</details>

## Reproduce

Use Python 3.11 or newer at the repository root. The first script recomputes the scores, coverage, per-proposition counts and baselines. The last verifies the GPT-OSS graph counterexample independently.

```bash
python reasoning/reproduce.py
python reasoning/test_reproduce.py
python reasoning/verify_graph.py
```

[decisions.csv](decisions.csv) contains 96 coded rows across six runs. Full prompts, verbatim replies and runtime logs are excluded.

| Field | Meaning |
|---|---|
| mode | `astra` for Astra, `deepseek_max` for DeepSeek, `direct` and `think` for Qwen, `high` for the original GPT-OSS run, `high_5090` for the full replay |
| claim, route, side | Proposition A–C, argument within the proposition, and premise version |
| gold, decision, readable | Reference, strict decision and Markdown diagnostic. 0 means valid, 1–4 mark the first error, −1 denotes no usable decision. |
| state, tokens | Parsed, format, length, timeout or unissued, and returned generation tokens |
| label_only, initial_loss | Flags for a parsed label without explanation and an interrupted first attempt |
| gap, witness, repair | Review of the explanation, counterexample and repair. NA covers valid inputs and missing responses. Absent means the response supplied no such evidence. |
