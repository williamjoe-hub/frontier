"""Offline checks for the 12-proposition development audit. Standard library only."""
import csv
import re
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = "ABCDEFGHIJKL"
MODELS = ("astra", "deepseek")
if not __debug__:
    raise RuntimeError("Run without -O so assertions are enabled")


def read_csv(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp))


def audit():
    data = read_csv("decisions.csv")
    review = read_csv("reviews.csv")
    decisions = {(r["case"], r["route"], r["side"]): r for r in data}
    ratings = {(r["case"], r["system"]): r for r in review}
    assert len(data) == len(decisions) == 48
    assert set(decisions) == set(product(CASES, ("main", "control"), "AB"))
    assert len(review) == len(ratings) == 24 and set(ratings) == set(product(CASES, MODELS))
    steps = {}
    for c in CASES:
        pair = [int(decisions[c, "main", side]["step"]) for side in "AB"]
        assert min(pair) == 0 and 1 <= max(pair) <= 4
        steps[c] = max(pair)
        for side in "AB":
            assert decisions[c, "control", side]["step"] == "0"
    assert Counter(steps.values()) == {i: 3 for i in range(1, 5)}
    for r in data:
        assert r["stratum"] == ("legacy" if r["case"] in "ABC" else "new")
        assert all(r[m] in "01234" and len(r[m]) == 1 for m in MODELS)
    agreement = Counter()
    for m in MODELS:
        for label, cases in (("all", CASES), ("reused", "ABC"), ("new", CASES[3:])):
            count = Counter()
            for c in cases:
                ok = {}
                for route in ("main", "control"):
                    pair = [decisions[c, route, s] for s in "AB"]
                    ok[route] = all(x["step"] == x[m] for x in pair)
                    count[route] += ok[route]
                    for x in pair:
                        count["verdict"] += (x["step"] == "0") == (x[m] == "0")
                count["block"] += all(ok.values())
                bad, = (x for x in data if x["case"] == c and x["step"] != "0")
                hit = bad[m] == bad["step"]
                count["locate"] += hit
                r = ratings[c, m]
                if label == "all":
                    a, b = [r[k].split("/") for k in ("rater1", "rater2")]
                    assert len(a) == len(b) == 5 and int(a[0]) == int(b[0]) == steps[c]
                    for k, l, h in zip(("step", "reason", "witness", "repair", "extra"), a, b):
                        agreement[k] += l == h
                reason = hit and r["reason"] == "2"
                witness = hit and r["witness"] == "valid"
                clean = reason and r["extra_error"] == "0"
                repair = hit and r["repair"] == "sound"
                count["reason"] += reason
                count["witness"] += witness
                count["clean"] += clean
                count["joint"] += clean and witness
                count["repair"] += repair
                count["joint_and_repair"] += clean and witness and repair
            print(m, label, len(cases), "blocks", dict(count))
            if label == "all":
                assert count["verdict"] == 48 and count["block"] == count["reason"] == 12
                assert count["joint"] == count["witness"] == count["repair"] == (12 if m == "astra" else 11)
                assert count["joint_and_repair"] == (12 if m == "astra" else 10)
    print("Independent AI ratings, exact matches out of 24", dict(agreement))
    assert agreement == dict(step=24, reason=24, witness=24, repair=22, extra=23)
    for c in "BCG":
        text = (ROOT / "examples" / (c + ".md")).read_text(encoding="utf-8")
        parts = re.findall(r"^~~~~text\n(.*?)\n~~~~$", text, re.M | re.S)
        assert len(parts) == 6
        assert "Argument:" in parts[0] and parts[0].split("Argument:")[1] == parts[3].split("Argument:")[1]
        assert parts[0] != parts[3]
        for j, side in enumerate("AB"):
            for i, model in enumerate(MODELS, 1):
                answer = parts[3*j+i].strip().splitlines()
                tags = [line.strip() for line in answer if re.fullmatch(
                    r"FINAL\s+(VALID\s+0|INVALID\s+[1-4])", line.strip(), re.I)]
                assert tags == [answer[-1].strip()]
                assert tags[0][-1] == decisions[c, "main", side][model]
    print("Six prompts and twelve visible answers checked against the table.")


def triangles():
    # Two triangles, with the bridge in position 3. For all eps in [0,1],
    # probabilities are (1 + eps * parity)/128. Check constant and linear terms.
    edges = [(0, 1), (1, 2), (0, 2), (2, 3), (3, 4), (4, 5), (3, 5)]
    for power in (0, 1):
        weights = {s: Fraction((prod(s) * s[3]) ** power, 128)
                   for s in product((-1, 1), repeat=7)}
        assert sum(weights.values()) == 1-power
        for v in range(6):
            hist = Counter()
            for s, weight in weights.items():
                hist[tuple(t for e, t in zip(edges, s) if v not in e)] += weight
            assert set(hist.values()) == {Fraction(1-power, len(hist))}
        diff = Counter()
        for p in permutations(range(6)):
            used = [tuple(sorted((i, j))) for i, j in enumerate(p) if i != j]
            if not all(e in edges for e in used):
                continue
            sign = (-1) ** sum(p[i] > p[j] for i, j in combinations(range(6), 2))
            diff[6-len(used)] += sign * sum(
                w * prod(-s[edges.index(e)] for e in used) for s, w in weights.items())
        if power == 0:
            for k in range(4):
                match = sum(len(set().union(*es)) == 2*k for es in combinations(edges, k))
                diff[6-2*k] -= (-1)**k * match
        assert [diff[i] for i in range(7)] == [4*power, 0, 0, 0, 0, 0, 0]
    print("B: P minus the matching polynomial is 4 times epsilon, including epsilon = 1.")


def slice_rank():
    def check(a, b, h):
        def add(x, y):
            return tuple((u+v) % 3 for u, v in zip(x, y))
        hits = {(i, j, k) for i, j, k in product(range(4), repeat=3)
                if add(a[i], b[j]) == add(a[k], b[k])}
        off = hits - {(i, i, i) for i in range(4)}
        assert off == {(2, 0, 3), (3, 0, 2)}  # zero-based
        assert all(i+j < 2*k and 3*j < 2*i+k for i, j, k in off)
        minor = [[sum(h[j] for j in range(4) if (i, j, k) in hits) % 3
                  for k in (2, 3)] for i in (2, 3)]
        assert minor == [[1, 1], [1, 1]] and h[2]*h[3] == 1
    check([(1,0,0),(2,0,0),(0,0,0),(0,1,0)],
          [(0,0,0),(0,0,1),(0,1,0),(0,2,0)], [1,1,1,1])
    def e(i):
        return tuple(int(i == k) for k in range(1, 7))
    check([e(4), e(5), e(2), (-1,1,1,0,0,0)],
          [e(1), e(6), e(3), (-1,0,-1,0,0,0)], [1,0,1,1])
    print("C: both principal minors have determinant 0 and diagonal product 1.")


def cubic():
    # Astra: the Hessian of the z derivative has two identical rows,
    # a negative principal minor and hence signature (+,-,0). A,B have no common zero.
    assert 48*42-48**2 < 0 and 16*2-8*2 != 0
    # DeepSeek: enumerate the printed sum, then the single-index deletion.
    for keep_k in (True, False):
        mon = Counter({(i, i, i): 1 for i in range(3)})
        mon[0, 1, 2] = 12
        for i, j, k in product(range(3), range(3), range(3) if keep_k else [0]):
            if i != j:
                mon[tuple(sorted((i, i, j)))] += 4
        section = [sum(v for t, v in mon.items() if t.count(2) == d) for d in (3,2,1,0)]
        a, b, c, d = section
        disc = b*b*c*c - 4*a*c**3 - 4*b**3*d - 27*a*a*d*d + 18*a*b*c*d
        def entry(i, j):
            t = tuple(sorted((2,i,j)))
            return mon[t] * {1:6, 2:2, 3:1}[len(set(t))]
        h = [[entry(i,j) for j in range(3)] for i in range(3)]
        minor = h[0][0]*h[1][1]-h[0][1]**2
        det = sum(h[0][i]*(h[1][(i+1)%3]*h[2][(i+2)%3] - h[1][(i+2)%3]*h[2][(i+1)%3])
                  for i in range(3))
        if keep_k:
            assert section == [1,24,36,26] and minor == 432 and h[0][0] > 0
        else:
            assert section == [1,8,20,10] and (minor, det, disc) == (-80,32,-780)
        print("G:", "printed" if keep_k else "edited", section, "principal minor", minor)


if __name__ == "__main__":
    audit()
    triangles()
    slice_rank()
    cubic()
    print("PASS")
