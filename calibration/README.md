# When a verifier improves, which side of the proof pair changed?

[Project overview](../README.md) · [Methods and data dictionary](methods.md) · [Results CSV](results.csv) · [Reproduce](#reproduce)

A change in one hypothesis can invalidate a proof while leaving its conclusion true. A verifier sees each version separately. To succeed on a pair it must accept the valid version **and** identify the first unsupported step in the flawed version.

**In 10 of 11 newly successful cases, the verifier had already located the gap.** What changed was its decision to accept the valid proof. Training the calibrator with a paired loss increased strict successes from 5 to 15 across 128 model–pair evaluations. It also worsened the primary measure of probability quality.

## One pair, two decisions

Consider Qwen3.5-9B on development proposition V08, route R. The same four steps are valid under assumption A. Under B, step 3 lacks support. The verifier accepts a proof when its estimated probability of being valid reaches 0.5. Otherwise it reports the most likely first error.

| Input | Joint calibration | With paired loss |
|---|---|---|
| A · valid | 0.465 → rejects at step 3 | **0.639 → accepts** |
| B · flawed | 0.224 → rejects at step 3 | 0.148 → rejects at step 3 |

Both columns use the same language model scores. Only the first decision changes. The two inputs are V105 and V118 in [the coded design](design.csv).

## Transfer from one model to four others

A small logistic calibrator was fitted on Qwen3-8B scores for 64 arguments from eight development propositions. Its parameters and threshold were frozen. Each target model then supplied its own scores on 16 other development propositions. Each proposition contributes two pairs that require a verdict change and two control pairs that should keep their verdicts.

The **joint** model learns the probabilities of five outcomes, validity or a first error at steps 1–4. The **paired** model adds a loss that rewards assigning higher support to the valid side at the affected step. No language model weights changed.

| Target model | Joint strict /32 | Paired strict /32 | Joint NLL ↓ | Paired NLL ↓ |
|---|---:|---:|---:|---:|
| Qwen3-14B | 3 | 5 | 2.093 | 2.222 |
| Qwen3.5-9B | 2 | 9 | 1.134 | 1.097 |
| Phi-4-mini-instruct | 0 | 1 | 1.915 | 1.891 |
| Mistral-7B-Instruct-v0.3 | 0 | 0 | 2.071 | 2.313 |
| **Mean** | **1.25** | **3.75** | **1.803** | **1.881** |

- **Strict pairs.** Eleven gains and one loss give a net increase of 7.81 percentage points. The descriptive 95% bootstrap interval is [+2.34, +13.28]. Of the 11 gains, ten corrected only the valid side and one corrected only the flawed side.
- **Probability quality.** The primary five-class negative log likelihood (NLL) increased by 0.0775 [+0.0292, +0.1308]. Lower is better. A constant predictor using the designed class proportions scores 1.386 and passes zero pairs.
- **Error localization.** On all 64 flawed arguments per target, including controls, the mean number of exact first-error hits fell from 15.50 to 13.75. This explains why pair counts alone can give a misleading impression of localization ability.

The 128 model–pair evaluations reuse the same 16 propositions. Bootstrap draws keep each proposition intact across models. Removing one **training** proposition at a time and refitting gives primary differences ranging from −0.0064 to +0.1153. The estimate is sensitive to the small fitting set.

## Did the verifier learn to rank the two sides better?

For these linear calibrators, the answer at the affected step is **no**. The two versions have the same score when the extra assumption is hidden. Their calibrated logit difference therefore equals a single coefficient times the difference in full-context scores. Both fitted coefficients are positive. All 128 orderings stay fixed, even though the acceptance decisions can move across 0.5. The [derivation](methods.md#what-the-paired-loss-can-change) gives the precise conditions.

## Follow-up after seeing the primary results

The score scales varied markedly by model. A separate diagnostic matched feature means and standard deviations using each target's outputs on the eight shared fitting propositions. Estimating this transformation uses no labels, but it does require extra target queries.

| After alignment | Mean NLL ↓ | Mean strict /32 | Queries per argument |
|---|---:|---:|---:|
| Joint | 1.367 | 0.75 | 12 |
| Paired | 1.346 | 3.25 | 12 |
| Single-prompt Platt | 1.348 | 4.75 | 4 |

The paired-minus-Platt NLL difference was −0.0020 [−0.0159, +0.0121]. The cheaper baseline solved more pairs on average. The next question is whether asking a verifier to identify the assumption that licenses each step improves localization under a matched query budget.

## Reproduce

Run from the repository root with Python 3.11 or later. Only the standard library is needed.

```bash
python calibration/reproduce.py
python calibration/test_calibration.py
```

The first command refits the calibrators, checks all 186 configurations against the published table, prints every gained and lost pair and reruns three proposition-level bootstrap comparisons. The second checks the probability identities, training boundaries and example above.

This development study uses separate scoring rules from the [original 20-claim pilot](../results/README.md). Some development items had been examined previously. The independent test set remains untouched. The release starts from anonymous numeric scores and coded labels. Question text, free-form model outputs and raw inference logs stay local. AI agents assisted with implementation and computational checks.
