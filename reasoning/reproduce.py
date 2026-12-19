"""Recount the reasoning study from the coded development data, offline."""
import csv
from collections import Counter, defaultdict
from pathlib import Path

MODES = ("direct", "think", "high", "high_5090", "deepseek_max", "astra")
TOKEN_CAP = {mode: 38912 for mode in MODES if mode != "astra"}
STATES = ("parsed", "format", "length", "timeout", "unissued")
ROUTES = ("main", "reverse", "control", "negative")


def read_data():
    with Path(__file__).with_name("decisions.csv").open(encoding="ascii", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ("gold", "decision", "readable", "tokens", "label_only", "initial_loss"):
            r[k] = int(r[k])
    return rows


def validate(rows):
    design = {(c, route, side) for c in "ABC" for side in "AB"
              for route in (ROUTES if c == "C" else ("main", "control"))}
    expected = {(mode, *key) for mode in MODES for key in design}
    gold = {}
    for r in rows:
        key = r["claim"], r["route"], r["side"]
        entry = (r["mode"], *key)
        if entry not in expected:
            raise ValueError("Duplicate or unknown assignment", entry)
        expected.remove(entry)
        target, ans, alt = r["gold"], r["decision"], r["readable"]
        if target not in range(5) or gold.setdefault(key, target) != target:
            raise ValueError("Inconsistent reference", key)
        state = r["state"]
        received = state in ("parsed", "format", "length")
        cap = TOKEN_CAP.get(r["mode"])
        if (state not in STATES or ans not in range(-1, 5) or alt not in range(-1, 5)
                or (ans >= 0) != (state == "parsed")
                or (ans != alt) != (state == "format")
                or r["tokens"] < 0 or (r["tokens"] > 0) != received
                or (cap is not None and r["tokens"] > cap)
                or (state == "length" and (cap is None or r["tokens"] != cap))
                or r["label_only"] not in (0, 1) or r["initial_loss"] not in (0, 1)
                or (r["label_only"] and state != "parsed")):
            raise ValueError("Inconsistent response", key)
        for field in ("gap", "witness", "repair"):
            levels = {"correct", "partial", "wrong", "absent"} if target and received else {"NA"}
            if target and (r["label_only"] or state == "length"):
                levels = {"absent"}
            if r[field] not in levels:
                raise ValueError("Invalid review", key, field)
    if expected:
        raise ValueError("Missing assignments", expected)
    for c, route, _ in design:
        valid = sum(gold[c, route, side] == 0 for side in "AB")
        if valid != {"main": 1, "reverse": 1, "control": 2, "negative": 0}[route]:
            raise ValueError("Pair design", c, route)


def coverage(rows):
    """Distinguish returned responses from pairs with two usable decisions."""
    states = Counter(r["state"] for r in rows)
    complete = Counter(r["claim"] for r in rows
                       if r["route"] == "main" and r["state"] == "parsed")
    labels = sum(r["label_only"] for r in rows)
    return dict(received=len(rows) - states["timeout"] - states["unissued"],
                parsed=states["parsed"], label_only=labels,
                label_with_text=states["parsed"] - labels,
                length=states["length"] if rows[0]["mode"] in TOKEN_CAP else None,
                format=states["format"],
                timeout=states["timeout"], unissued=states["unissued"],
                complete_main=sum(n == 2 for n in complete.values()),
                tokens=sum(r["tokens"] for r in rows))


def by_claim(rows):
    """Count outcomes separately for valid and flawed inputs of each proposition."""
    groups = defaultdict(Counter)
    for row in rows:
        kind = "valid" if row["gold"] == 0 else "flawed"
        counts = groups[row["claim"], kind]
        counts["assigned"] += 1
        counts["exact"] += row["decision"] == row["gold"]
        if row["mode"] in TOKEN_CAP:
            counts["length"] += row["state"] == "length"
        else:
            counts["length"] = None
    return {key: dict(groups[key]) for key in sorted(groups)}


def score(rows, field="decision", first=False, constant=None):
    """One configuration. Keep every assigned input in its denominator."""
    totals = Counter()
    pairs = defaultdict(list)
    for row in rows:
        y = row["gold"]
        z = constant if constant is not None else row[field]
        if first and row["initial_loss"]:
            z = -1
        totals["accept"] += y == 0 and z == 0
        totals["reject"] += y > 0 and z > 0
        totals["locate"] += y > 0 and y == z
        pairs[row["claim"], row["route"]].append(y == z)
    for (_, route), hits in pairs.items():
        if len(hits) != 2:
            raise ValueError("Expected exactly two sides per pair")
        totals[route] += all(hits)
    totals["switch"] = totals["main"] + totals["reverse"]
    totals["verdict"] = totals["accept"] + totals["reject"]
    return dict(totals)


def main():
    rows = read_data()
    validate(rows)
    for mode in MODES:
        group = [r for r in rows if r["mode"] == mode]
        print(mode, coverage(group))
        print("  frozen", score(group))
        for (claim, kind), counts in by_claim(group).items():
            print(" ", claim, kind, counts)
        if any(r["initial_loss"] for r in group):
            print("  first attempts", score(group, first=True))
        if any(r["state"] == "format" for r in group):
            print("  markup diagnostic", score(group, field="readable"))
        for field in ("gap", "witness", "repair"):
            print(" ", field, dict(Counter(r[field] for r in group if r["gold"])))
    reference = [r for r in rows if r["mode"] == "direct"]
    print("Always valid", score(reference, constant=0))
    print("Always step 2", score(reference, constant=2))


if __name__ == "__main__":
    main()
