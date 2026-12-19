# When does a proof stop working?

**Zijia Qiao** · Computer Science, University of Science and Technology of China

Independent student project inspired by [MathDB Frontier](https://announcements.surf.caltech.edu/index.cfm?event=ViewAODetail&formType=AO_CIT&id=3020&inFrame=&type=SURF)

One assumption changes. The theorem stays true and the proof text stays identical. **Can a model accept the valid version and pinpoint the first unsupported step in the other?**

## Both models found every gap. Did their counterexamples work?

**Astra and DeepSeek Flash each identified the first error in 12/12 flawed proofs and accepted all 36 valid proofs.** The errors were evenly distributed across steps 1–4. The models also explained every gap. On closer inspection, 23 of their 24 counterexamples worked as written.

In [one polynomial example](audit/examples/G.md), DeepSeek summed over three indices but used only two in the summand. That tripled a coefficient and broke a premise of its own counterexample. Deleting the extra index fixes the example and brings both witness counts to 12/12.

[Read the 12-proposition audit](audit/README.md) · [Compare the signed-graph answers](audit/examples/B.md) · [Inspect the slice-rank pair](audit/examples/C.md) · [Reproduce the counts](audit/reproduce.py)

## Studies

| Study | What it tests | Finding |
|---|---|---|
| [Counterexample audit](audit/README.md) | 12 development propositions, 24 pairs, 2 completed runs | Both models located every error. Astra supplied 12 valid counterexamples and DeepSeek Flash supplied 11. |
| [Earlier reasoning study](reasoning/README.md) | 3 propositions, 8 pairs | Qwen3-14B with thinking located 5/6 errors, the same count as always guessing step 2. |
| [Calibration across five models](calibration/README.md) | 128 model–pair evaluations on four transfer targets | In 10 of 11 new passes, the model had already flagged the right step. The change was accepting the valid proof. |
| [Original pilot](pilot/README.md) | 20 claims across four domains | Qwen3-8B passed 2/20 changed-premise pairs and Qwen3-14B passed 5/20. |

**Explore the pilot** · [Interactive demo](https://williamjoe-hub.github.io/frontier/) · [中文演示](https://williamjoe-hub.github.io/frontier/#zh) · [Two-page brief](docs/proof-checking.pdf) · [中文简报](docs/proof-checking-zh.pdf) · [Offline demo](demo/index.html)

## Reproduce the results

Run from the repository root with Python 3.11 or newer. All checks use the standard library and work offline.

```bash
python audit/reproduce.py
python reasoning/reproduce.py
python reasoning/verify_graph.py
python calibration/reproduce.py
python pilot/reproduce.py
```

The audit includes six complete development prompts, twelve visible answers and coded results for both completed runs. The scripts recompute scores without calling a model. The independent test set remains sealed.
