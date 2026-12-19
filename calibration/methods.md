# From step support to first-error probabilities

[Study and results](README.md) · [Calibration code](calibrator.py) · [Alignment](alignment.py) · [Reproduction](reproduce.py)

## Measurement and fitting

Each model receives a proof prefix through step $i$, with no later steps and no paired argument. Its score is the natural log probability of Y minus that of N. F and G use two full-context wordings. B uses the first wording with the additional assumption removed. We use $A=(F+G)/2$ and $D=A-B$. D includes wording effects as well as the effect of removing the assumption.

All five systems used local Q4_K_M weights with llama.cpp b13360. Scores use temperature 1 and equal logit bias for Y and N. The single-token identities were checked per template. The 8B validation measurements reuse an earlier Y/N-constrained run. There were 9,984 new scores and 1,536 reused scores. Only the three feature streams enter the calibrator. Model and prompt-template effects cannot be separated here.

Let $q_i$ denote the estimated probability of passing step $i$ given that all previous steps passed. With $s_0=1$ and $s_i=\prod_{j=1}^{i}q_j$, the five outcome probabilities are

$$
P_0=s_4,\qquad P_k=s_{k-1}(1-q_k)=s_{k-1}-s_k,\quad k=1,\dots,4.
$$

Summing telescopes to 1. This uses the chain rule for nested events. The predictor restricts each conditional estimate to the current prefix. An argument failing first at step 2 supplies one positive and one negative observation. Later steps have no local labels. Fitting uses 64, 56, 48 and 40 observations respectively, for 208 total. All four steps are scored at inference.

The joint model uses the following logit, with features standardized on the source fitting observations at risk.

$$
z_i=\log(8-i)+c+w_A A'_i+w_D D'_i,\qquad q_i=\sigma(z_i).
$$

The offset corresponds to the design prior $(1/2,1/8,1/8,1/8,1/8)$. The loss sums negative log probability of each observed outcome and adds half the squared Euclidean norm of the coefficients, including the intercept. This is equivalent to summing binary losses through the first failure or the end. The paired version also adds the following term on the 16 switching pairs from the fitting set.

$$
\sum_r \log\left(1+\exp(z^-_{r,k}-z^+_{r,k})\right)
$$

Here $k$ is the flawed side's first unsupported step. The term reweights existing supervision. Both objectives are strongly convex because their logistic losses are convex and the penalty adds the identity to the Hessian. The code uses a deterministic Newton solver with backtracking.

## What the paired loss can change

The masked score B is identical on both sides of a pair at the same step. Thus the intercept, position and B contributions cancel.

$$
z^+_k-z^-_k=\left(\frac{w_A}{\sigma_A}+\frac{w_D}{\sigma_D}\right)(A^+_k-A^-_k).
$$

The frozen Qwen3-8B coefficients in parentheses were 0.33089 and 0.67083. Both preserve the ordering of the full-context means at the affected step. This is a property of these fitted linear rules. It does not constrain the proof-level threshold decision.

## Scoring and uncertainty

Accept when $P_0\geq 0.5$. Otherwise select the most likely of the four error classes, breaking ties toward the earliest step. The replay uses a numerical tolerance of $10^{-12}$. The prior accepts every argument at the boundary. On the balanced validation design,

$$
\mathrm{NLL}=\mathrm{NLL}_{\mathrm{validity}}+\tfrac12\mathrm{NLL}_{\mathrm{location}\mid\mathrm{flawed}}.
$$

For a flawed item with label $k$, the second loss uses $P_k/(1-P_0)$. Paired training increased binary validity NLL by 0.00050 and conditional location NLL by 0.15392. NLL reflects both discrimination and calibration.

The primary contrast is paired minus joint with fixed 8B parameters, equally weighting the four other models. The code samples 16 whole propositions with replacement 10,000 times using seed 20270106, keeping models and paired arguments together. Bounds are the 2.5th and 97.5th percentiles. They describe variation in this validation set conditional on the fitted models.

The post-hoc diagnostic estimates feature moments from all 256 fitting prefixes per system, including positions after the first error. For mean matching, subtract the target mean and add the source mean. For scale matching, also multiply the centered value by the source-to-target population standard deviation ratio. The source calibrator stays frozen.

## Data dictionary

- [design.csv](design.csv) has one row per argument. F groups are the eight fitting propositions and V groups are the 16 validation propositions. Each group has four routes with two sides. R is valid on A and flawed on B. T switches the other way. P stays valid and N stays flawed. Step 0 denotes validity and steps 1–4 denote the first error. IDs are local to this release. The predictor sees no labels, groups, sides or route codes.
- [scores.csv](scores.csv) contains 192 arguments × 5 models. Columns F1–F4, G1–G4 and B1–B4 give prefix scores in proof order. Model codes 8b, 14b, 35, phi and mistral denote Qwen3-8B, Qwen3-14B, Qwen3.5-9B, Phi-4-mini-instruct and Mistral-7B-Instruct-v0.3.
- [results.csv](results.csv) has one row per source, target, arm and alignment setting. The source supplies the fitted parameters. Each target supplies its own evaluation scores. Diagonal rows use target-specific fitting. Pool rows average the five-class probability vectors from the other four sources on the same target inputs.
- The 162 unadapted settings include the full 5×5 matrices for joint, pair and Platt, their pooled versions, plus extra reference arms for 8B transfer and within-model fits. The 24 additional settings apply mean matching (`center`) or mean and scale matching (`align`) to the three main arms on four targets.
- `nll`, `valid_nll` and `location_nll` are mean losses in natural log units. `brier` sums squared errors across the five classes before averaging and `valid_brier` uses the validity probability alone. `verdict` counts correct binary decisions out of 128. `accept`, `reject` and `locate` count correct acceptances, correct rejections and exact first errors, each out of 64 eligible arguments.
- `rt` counts switching pairs with both verdicts correct. `strict` additionally requires the correct first error, each out of 32. `P` and `N` count stable pairs with both verdicts correct, each out of 16. No free-text explanation score enters this experiment.

Reference arms include the fixed prior, raw F, F with a fitted shift, Platt with a free intercept and slope on F, and position-offset regressions on F, A, D, or F together with F−B. The invariant arm divides D by its root mean square through the current step, using zero when all differences vanish.
