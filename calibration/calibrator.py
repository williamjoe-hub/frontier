"""Discrete first-error calibration. Pure standard library. No file I/O."""

import math

from statistics import fmean

ARMS = {
    "prior": (),
    "raw": (),
    "shift": (),
    "platt": ("F",),
    "position": ("F",),
    "mean": ("A",),
    "delta": ("D",),
    "anchor": ("F", "U"),
    "invariant": ("R",),
    "joint": ("A", "D"),
    "pair": ("A", "D"),
}


def softplus(x):
    return max(0.0, x) + math.log1p(math.exp(-abs(x)))


def sigmoid(x):
    return math.exp(-softplus(-x))


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def prior(i):
    return math.log(8 - i)


def features(raw):
    assert set(raw) == set("FBG") and all(len(x) == 4 for x in raw.values())
    xs = []
    ss = 0.0
    for i, (f, b, g) in enumerate(zip(raw["F"], raw["B"], raw["G"], strict=True), 1):
        assert all(math.isfinite(x) for x in (f, b, g))
        a = (f + g) / 2
        d = a - b
        ss += d * d
        xs.append(dict(F=f, A=a, D=d, U=f - b, R=d / math.sqrt(ss / i) if ss else 0.0))
    return xs


def log_distribution(z):
    assert len(z) == 4
    acc = 0.0
    failed = []
    for t in z:
        failed.append(acc - softplus(t))
        acc -= softplus(-t)
    return [acc] + failed


def make_prediction(z):
    lp = log_distribution(z)
    p = [math.exp(x) for x in lp]
    assert abs(sum(p) - 1) < 1e-11

    def best(classes):
        top = max(p[i] for i in classes)
        return next(i for i in classes if top - p[i] <= 1e-12)

    return dict(
        z=z,
        logp=lp,
        p=p,
        decision=0 if p[0] >= 0.5 - 1e-12 else best(range(1, 5)),
        map5=best(range(5)),
        first=next((i for i, v in enumerate(z, 1) if v < 0), 0),
    )


def design(model, x, i):
    m = model["arm"]
    offset = 0 if m == "platt" else (x["F"] if m == "shift" else prior(i))
    return offset, [1.0] + [
        (x[k] - model["center"][k]) / model["scale"][k] for k in ARMS[m]
    ]


def predict(model, raw):
    xs = features(raw)
    if model["arm"] == "raw":
        return make_prediction([x["F"] for x in xs])
    if model["arm"] == "prior":
        return make_prediction([prior(i) for i in range(1, 5)])
    z = []
    for i, x in enumerate(xs, 1):
        o, row = design(model, x, i)
        z.append(o + dot(row, model["theta"]))
    return make_prediction(z)


def training_rows(data, key, arm):
    """One exposure per at-risk prefix. The bad side contributes up to and including k."""
    raw = {uid: features(x) for uid, x in data.items()}
    assert set(key) == set(raw) and arm in ARMS
    risk = []
    pairs = []
    for uid, k in key.items():
        assert k["step"] in range(5)
        for i in range(1, (k["step"] or 4) + 1):
            risk.append((i, raw[uid][i - 1], int(k["step"] != i)))
        if arm == "pair" and k["step"] and k["role"] in ("R", "T"):
            same = [
                j
                for j, t in key.items()
                if k["group"] == t["group"] and k["role"] == t["role"] and not t["step"]
            ]
            assert len(same) == 1
            j = k["step"] - 1
            pairs.append((k["step"], raw[same[0]][j], raw[uid][j]))
    model = dict(arm=arm, center={}, scale={}, exposures=len(risk), paired=len(pairs))
    for name in ARMS[arm]:
        v = [r[name] for i, r, y in risk]
        mu = fmean(v)
        std = math.sqrt(fmean((x - mu) ** 2 for x in v))
        model["center"][name] = mu
        model["scale"][name] = std if std >= 1e-8 else 1.0
    rows = [(*design(model, x, i), y) for i, x, y in risk]
    for i, g, b in pairs:
        og, tx = design(model, g, i)
        ob, ty = design(model, b, i)
        rows.append((og - ob, [x - y for x, y in zip(tx, ty, strict=True)], 1))
    return model, rows


def loss(w, rows):
    return 0.5 * dot(w, w) + math.fsum(
        softplus((1 - 2 * y) * (o + dot(w, x))) for o, x, y in rows
    )


def deriv(w, rows):
    n = len(w)
    grad = list(w)
    H = [[float(i == j) for j in range(n)] for i in range(n)]
    for o, x, y in rows:
        t = o + dot(w, x)
        q = sigmoid(t)
        weight = q * sigmoid(-t)
        for i in range(n):
            grad[i] += (q - y) * x[i]
            for j in range(n):
                H[i][j] += weight * x[i] * x[j]
    return grad, H


def solve(H, b):
    # Strictly positive definite from identity ridge. Cholesky plus two triangular solves.
    n = len(b)
    L = [[0.0] * n for _ in b]
    for i in range(n):
        for j in range(i + 1):
            x = H[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(x) if i == j else x / L[j][j]
    y = [0.0] * n
    v = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(L[i][j] * y[j] for j in range(i))) / L[i][i]
    for i in reversed(range(n)):
        v[i] = (y[i] - sum(L[j][i] * v[j] for j in range(i + 1, n))) / L[i][i]
    return v


def fit(data, key, arm):
    if arm in ("prior", "raw"):
        return dict(arm=arm)
    model, rows = training_rows(data, key, arm)
    w = [0.0] * (1 + len(ARMS[arm]))
    for it in range(60):
        g, H = deriv(w, rows)
        norm = max(map(abs, g))
        if norm <= 1e-8:
            break
        step = solve(H, g)
        change = dot(g, step)
        before = loss(w, rows)
        a = 1.0
        for _ in range(40):
            cand = [x - a * d for x, d in zip(w, step, strict=True)]
            if loss(cand, rows) <= before - 1e-4 * a * change + 1.0e-12:
                break
            a *= 0.5
        else:
            raise ArithmeticError("line search")
        w = cand
    else:
        raise ArithmeticError("Newton did not converge")
    model.update(theta=w, iterations=it, grad_inf=norm, objective=loss(w, rows))
    if arm in ("pair", "joint"):
        model["beta_A"] = w[1] / model["scale"]["A"] + w[2] / model["scale"]["D"]
        model["beta_B"] = -w[2] / model["scale"]["D"]
    return model
