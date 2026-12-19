"""Refit from anonymous prefix scores and audit the development results. Standard library only."""

import csv
import math
import random
from collections import Counter
from pathlib import Path
from statistics import fmean, quantiles

import alignment
from calibrator import ARMS, fit, predict

HERE = Path(__file__).resolve().parent
MODELS = ("8b", "14b", "35", "phi", "mistral")
TARGETS = MODELS[1:]
MAIN = ("joint", "pair", "platt")


def read(name):
    with (HERE / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def load():
    scores = {m: {} for m in MODELS}
    for r in read("scores.csv"):
        store = scores[r["model"]]
        assert r["item"] not in store
        store[r["item"]] = {
            k: [float(r[k + str(i)]) for i in range(1, 5)] for k in "FGB"
        }
    for s in scores.values():
        assert len(s) == 192 and s.keys() == scores["8b"].keys()
    rows = read("design.csv")
    keys = {r["item"]: dict(r, step=int(r["step"])) for r in rows}
    assert len(rows) == len(keys) == 192 and keys.keys() == scores["8b"].keys()

    def split(prefix, n):
        key = {u: r for u, r in keys.items() if u.startswith(prefix)}
        assert len(key) == 8 * n and all(
            r["group"].startswith(prefix) for r in key.values()
        )
        assert Counter(r["step"] for r in key.values()) == {
            0: 4 * n,
            1: n,
            2: n,
            3: n,
            4: n,
        }
        assert len(grids(key)) == n
        x = {m: {u: scores[m][u] for u in key} for m in MODELS}
        return x, key

    return split("F", 8), split("V", 16)


def grids(key):
    grid = {}
    for u, r in key.items():
        g = grid.setdefault(r["group"], {})
        slot = r["role"] + r["side"]
        assert slot not in g and (r["step"] == 0) == (slot in ("PA", "PB", "RA", "TB"))
        g[slot] = u
    assert all(set(g) == {a + b for a in "RTPN" for b in "AB"} for g in grid.values())
    return grid


def predict_all(train, labels, x):
    fitted = {(s, a): fit(train[s], labels, a) for s in MODELS for a in ARMS}
    predictions = {}
    for target in MODELS:
        # The core comparison transfers frozen source parameters only.
        for s in MODELS:
            for a in ARMS if s in ("8b", target) else MAIN:
                predictions[s, target, a, "none"] = {
                    u: predict(fitted[s, a], v)["p"] for u, v in x[target].items()
                }
        for a in MAIN:
            other = [predictions[s, target, a, "none"] for s in MODELS if s != target]
            predictions["pool", target, a, "none"] = {
                u: [fmean(col) for col in zip(*(p[u] for p in other), strict=True)]
                for u in x[target]
            }
    # Separate post-hoc diagnostic. The moment estimates use all 256 fitting prefixes.
    for t in TARGETS:
        params = alignment.estimate(
            alignment.columns(train["8b"]), alignment.columns(train[t])
        )
        for a in MAIN:
            for mode in ("center", "align"):
                predictions["8b", t, a, mode] = {
                    u: alignment.predict_one(v, fitted["8b", a], params, mode)["p"]
                    for u, v in x[t].items()
                }
    return predictions, fitted


def decide(p):
    assert len(p) == 5 and min(p) >= 0 and abs(sum(p) - 1) < 1e-10
    if p[0] >= 0.5 - 1e-12:
        return 0
    return next(i for i in range(1, 5) if max(p[1:]) - p[i] <= 1e-12)


def evaluate(probs, key, grid):
    assert probs.keys() == key.keys()
    decisions = {u: decide(p) for u, p in probs.items()}
    gold = {u: r["step"] for u, r in key.items()}
    correct = {u: (decisions[u] == 0) == (gold[u] == 0) for u in key}
    exact = {u: decisions[u] == gold[u] for u in key}

    def both(row, role, which):
        return all(which[row[role + side]] for side in "AB")

    losses = {u: -math.log(p[gold[u]]) for u, p in probs.items()}
    stats = {}
    for g, row in grid.items():
        stats[g] = dict(
            nll=fmean(losses[u] for u in row.values()),
            strict=sum(both(row, a, exact) for a in "RT"),
        )
    bad = [u for u, y in gold.items() if y]
    fail = {u: math.fsum(probs[u][1:]) for u in bad}
    scores = dict(
        nll=fmean(losses.values()),
        valid_nll=fmean(-math.log(fail[u] if gold[u] else probs[u][0]) for u in key),
        location_nll=fmean(-math.log(probs[u][gold[u]] / fail[u]) for u in bad),
        brier=fmean(
            sum((v - (j == gold[u])) ** 2 for j, v in enumerate(p))
            for u, p in probs.items()
        ),
        valid_brier=fmean((p[0] - (gold[u] == 0)) ** 2 for u, p in probs.items()),
        verdict=sum(correct.values()),
        accept=sum(correct[u] for u in key if not gold[u]),
        reject=sum(correct[u] for u in bad),
        locate=sum(exact[u] for u in bad),
        strict=sum(x["strict"] for x in stats.values()),
        rt=sum(both(g, a, correct) for g in grid.values() for a in "RT"),
        P=sum(both(g, "P", correct) for g in grid.values()),
        N=sum(both(g, "N", correct) for g in grid.values()),
    )
    assert abs(scores["nll"] - scores["valid_nll"] - scores["location_nll"] / 2) < 1e-10
    return scores, stats, decisions


def audit_pairs(pred, grid, key, x, fits):
    """Count changes in the two sides separately, and verify the local ranking invariant."""
    n = Counter()
    for t in TARGETS:
        for g, row in sorted(grid.items()):
            for route in "RT":
                u, v = sorted(
                    [row[route + h] for h in "AB"], key=lambda i: key[i]["step"]
                )
                k = key[v]["step"]
                assert x[t][u]["B"] == x[t][v]["B"]
                delta = sum(x[t][u][a][k - 1] - x[t][v][a][k - 1] for a in "FG") / 2
                positions = []
                for a in ("joint", "pair"):
                    f = fits["8b", a]
                    z1, z2 = (predict(f, x[t][i])["z"][k - 1] for i in (u, v))
                    assert (
                        f["beta_A"] > 0 and abs(z1 - z2 - f["beta_A"] * delta) < 1e-10
                    )
                    assert (z1 - z2) * delta > 0
                    p = pred["8b", t, a, "none"]
                    positions.append((decide(p[u]) == 0, decide(p[v]) == k))
                before, after = positions
                n["before"] += all(before)
                n["after"] += all(after)
                if all(after) and not all(before):
                    change = (
                        "valid" if before[1] else ("flawed" if before[0] else "both")
                    )
                    print(f"  {t:8} {g} {route} gained by correcting {change}")
                    n[change] += 1
                if all(before) and not all(after):
                    print(f"  {t:8} {g} {route} lost")
                    n["lost"] += 1
    assert n == Counter(before=5, after=15, valid=10, flawed=1, lost=1)
    print(
        "Strict successes 5 -> 15 of 128. Gained 11 (10 valid sides, 1 flawed side), lost 1."
    )


def interval(grouped, grid, left, right, metric, mode):
    # Resample a proposition with all its routes, sides and model scores together.
    scale = 50 if metric == "strict" else 1
    differences = [
        scale
        * fmean(
            grouped["8b", t, left, mode][g][metric]
            - grouped["8b", t, right, mode][g][metric]
            for t in TARGETS
        )
        for g in sorted(grid)
    ]
    rng = random.Random(20270106)
    draws = [
        fmean(differences[rng.randrange(16)] for _ in range(16)) for _ in range(10000)
    ]
    q = quantiles(draws, n=40, method="inclusive")
    values = (fmean(differences), q[0], q[-1])
    print(
        mode,
        left,
        "minus",
        right,
        metric,
        "mean and 95% interval",
        *[round(v, 6) for v in values],
    )
    return values


def refit_sensitivity(train, fit_key, x, key):
    """Delete each fitting proposition in turn and recompute the primary contrast."""
    deltas = []
    for group in sorted(grids(fit_key)):
        labels = {u: r for u, r in fit_key.items() if r["group"] != group}
        subset = {u: train["8b"][u] for u in labels}
        losses = {}
        for arm in ("joint", "pair"):
            rule = fit(subset, labels, arm)
            losses[arm] = fmean(
                -predict(rule, x[t][u])["logp"][r["step"]]
                for t in TARGETS
                for u, r in key.items()
            )
        deltas.append(losses["pair"] - losses["joint"])
    lo, hi = min(deltas), max(deltas)
    print(f"Leave-one-fitting-proposition-out NLL range [{lo:+.6f}, {hi:+.6f}]")
    assert abs(lo + 0.00637375) < 1e-7 and abs(hi - 0.11529000) < 1e-7


def main():
    (train, fit_key), (x, key) = load()
    pred, fits = predict_all(train, fit_key, x)
    grid = grids(key)
    reference = read("results.csv")
    assert len(reference) == len(pred) == 186
    grouped = {}
    results = {}
    for row in reference:
        index = tuple(row[c] for c in ("source", "target", "arm", "alignment"))
        assert index not in results
        result, groups, _ = evaluate(pred[index], key, grid)
        for field, value in result.items():
            assert abs(float(row[field]) - value) < 1e-7, (
                index,
                field,
                row[field],
                value,
            )
        results[index] = result
        grouped[index] = groups
    print("Checked 186 configurations. Four-target means (NLL, strict pairs /32)")
    for mode in ("none", "center", "align"):
        for a in ARMS if mode == "none" else MAIN:
            rows = [results["8b", t, a, mode] for t in TARGETS]
            print(
                f"{mode:7} {a:10} {fmean(r['nll'] for r in rows):.5f} {fmean(r['strict'] for r in rows):.2f}"
            )
    audit_pairs(pred, grid, key, x, fits)
    refit_sensitivity(train, fit_key, x, key)
    for mode, right, metric, ref in [
        ("none", "joint", "nll", (0.077459, 0.029214, 0.130813)),
        ("none", "joint", "strict", (7.8125, 2.34375, 13.28125)),
        ("align", "platt", "nll", (-0.002007, -0.015921, 0.012067)),
    ]:
        result = interval(grouped, grid, "pair", right, metric, mode)
        assert all(abs(a - b) < 1e-6 for a, b in zip(result, ref, strict=True))
    print("All checks passed. Strict interval units are percentage points.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to retain the audit checks.")
    main()
