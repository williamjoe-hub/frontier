# Pilot study · 20 claims

[Project](../README.md) · [Worked example](methods.md#worked-example) · [Methods](methods.md) · [Decisions](decisions.csv) · [Review labels](reviews.csv)

With the proof fixed and one premise changed, Qwen3-8B passed **2 of 20** pairs and Qwen3-14B passed **5 of 20**. A pass requires accepting the valid proof and naming the first unsupported step in the flawed version.

Each model answered 120 ordinary prompts and 60 more with a hint. The pair scores reuse the ordinary responses. [Reproduce the tables](methods.md#verification).

## Unhinted judgments

| Count | Qwen3-8B | Qwen3-14B |
|---|---:|---:|
| Valid proofs accepted | 8/60 | 40/60 |
| Flawed proofs rejected | 53/60 | 44/60 |
| Correct verdicts | 61/120 | 84/120 |
| Same premises, both verdicts correct | 10/80 | 34/80 |
| Same premises, both verdicts and first error correct | 5/80 | 24/80 |
| Changed premise, both verdicts correct | 2/20 | 5/20 |
| Changed premise, both verdicts and first error correct | 2/20 | 5/20 |

## What changed when the premise changed?

| Count | Qwen3-8B | Qwen3-14B |
|---|---:|---:|
| Correct change in verdict | 2/20 | 5/20 |
| Reversed verdicts | 2/20 | 0/20 |
| Accepted both | 1/20 | 4/20 |
| Rejected both | 15/20 | 11/20 |
| Changed verdict on an always-valid argument | 1/20 | 3/20 |
| Changed verdict on an always-invalid argument | 2/20 | 2/20 |

This exploratory breakdown counts verdicts only. The first four rows partition the 20 pairs requiring a change. The last two rows describe separate controls.

## First error on the same 60 flawed proofs

| Count | Qwen3-8B | Qwen3-14B |
|---|---:|---:|
| Located without a hint | 26/60 | 28/60 |
| Located with a hint | 26/60 | 30/60 |
| Correct in both conditions | 19/60 | 23/60 |
| Gained with the hint | 7/60 | 7/60 |
| Lost with the hint | 7/60 | 5/60 |
| Missed in both conditions | 27/60 | 25/60 |

## Human review

One reviewer rated a subset of responses. The last three columns divide the step matches by the quality of the explanation.

| Sample | Responses | Step matches | Correct reasons overall | Match + correct | Match + wrong | Match + absent |
|---|---:|---:|---:|---:|---:|---:|
| All | 20 | 9 | 6 | 6 | 2 | 1 |
| Excluding two guided reviews | 18 | 9 | 6 | 6 | 2 | 1 |
| Excluding the first five reviews | 15 | 7 | 5 | 5 | 2 | 0 |
