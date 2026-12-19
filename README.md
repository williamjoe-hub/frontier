# When does a proof stop working?

**Zijia Qiao** · Computer Science, University of Science and Technology of China

Independent student project inspired by [MathDB Frontier](https://announcements.surf.caltech.edu/index.cfm?event=ViewAODetail&formType=AO_CIT&id=3020&inFrame=&type=SURF)

One assumption changes. The theorem stays true and the proof text stays identical. **Can a model accept the valid version and pinpoint the first unsupported step in the other?**

## When did DeepSeek reach the token limit?

DeepSeek-V4-Pro passed **2 of 3 main pairs**. It spotted the first error in the entropy and signed-graph proofs, gave counterexamples and repaired both arguments.

All four missing verdicts came from **one slice-rank proposition**. DeepSeek accepted all four valid proofs. On all four flawed versions it used the entire 38,912-token budget before giving a verdict.

[See the paired results](reasoning/README.md) · [Inspect the coded decisions](reasoning/decisions.csv)

### Two models found the same gap. Could they fix it?

Both DeepSeek and GPT-OSS-20B flagged step 3 of the signed-graph proof. GPT-OSS assumed extra independence to make two polynomials equal. DeepSeek showed why the polynomials can differ by a constant while their derivatives still agree.

[Work through the graph example](reasoning/graph.md) · [Verify all 4,096 assignments](reasoning/verify_graph.py)

## Studies

| Study | What it tests | Finding |
|---|---|---|
| [Reasoning and explanations](reasoning/README.md) | 3 propositions, 8 pairs | Qwen3-14B with thinking located 5/6 errors, the same count as always guessing step 2. |
| [Calibration across five models](calibration/README.md) | 128 model–pair evaluations on four transfer targets | In 10 of 11 new passes, the model had already flagged the right step. The change was accepting the valid proof. |
| [Original pilot](pilot/README.md) | 20 claims across four domains | Qwen3-8B passed 2/20 changed-premise pairs and Qwen3-14B passed 5/20. |

**Explore the pilot** · [Interactive demo](https://williamjoe-hub.github.io/frontier/) · [中文演示](https://williamjoe-hub.github.io/frontier/#zh) · [Two-page brief](docs/proof-checking.pdf) · [中文简报](docs/proof-checking-zh.pdf) · [Offline demo](demo/index.html)

## Reproduce the results

Run from the repository root with Python 3.11 or newer. All checks use the standard library and work offline.

```bash
python reasoning/reproduce.py
python reasoning/verify_graph.py
python calibration/reproduce.py
python pilot/reproduce.py
```

The public data cover development examples and coded decisions. The scripts recompute scores without calling a model. The independent test set remains sealed.
