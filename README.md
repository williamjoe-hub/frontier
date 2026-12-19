# When does a proof stop working?

**Zijia Qiao** · Computer Science, University of Science and Technology of China

Independent student project inspired by [MathDB Frontier](https://announcements.surf.caltech.edu/index.cfm?event=ViewAODetail&formType=AO_CIT&id=3020&inFrame=&type=SURF)

One assumption changes. The theorem stays true and the proof text stays identical. **Can a model accept the valid version and pinpoint the first unsupported step in the other?**

## A model found the gap. Could it fix the proof?

GPT-OSS-20B correctly flagged step 3 and constructed a graph that refuted it. To repair the proof, the model assumed that all edge signs were independent. The problem guaranteed independence only after deleting a vertex.

We tested the repair on the model’s own graph. The two polynomials it claimed were equal can differ by **+4 or −4**. Their derivatives still agree, exactly as the theorem requires.

[See the counterexample and repair](reasoning/graph.md) · [Verify all 4,096 assignments](reasoning/verify_graph.py)

In the [full GPT-OSS-20B run](reasoning/README.md), **11 of 16 responses reached the token limit before giving a verdict**. The other five gave the right labels, but only two included explanations. None of the three main pairs had a verdict on both sides.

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
