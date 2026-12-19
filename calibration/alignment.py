"""Post-hoc alignment of target score distributions on the shared fitting items."""

from statistics import fmean, pstdev
from calibrator import features, design, dot, make_prediction

MODES = ("raw", "center", "align")


def columns(raw):
    assert len(raw) == 64
    allrows = [x for r in raw.values() for x in features(r)]
    assert len(allrows) == 256
    return {k: [r[k] for r in allrows] for k in ["A", "D", "F"]}


def estimate(source, target):
    out = {}
    for k, src in source.items():
        tgt = target[k]
        ms, mt = fmean(src), fmean(tgt)
        ss, st = pstdev(src), pstdev(tgt)
        low = min(ss, st) < 1e-8
        out[k] = dict(
            source=ms,
            target=mt,
            ratio=1 if low else ss / st,
            small=low,
            source_sd=ss,
            target_sd=st,
        )
    return out


def transform(x, params, mode):
    assert mode in MODES
    if mode == "raw":
        return x
    return {
        k: v["source"] + (x[k] - v["target"]) * (v["ratio"] if mode == "align" else 1.0)
        for k, v in params.items()
    }


def predict_one(record, model, params, mode):
    z = []
    for i, x in enumerate(features(record), 1):
        o, r = design(model, transform(x, params, mode), i)
        z.append(o + dot(model["theta"], r))
    return make_prediction(z)
