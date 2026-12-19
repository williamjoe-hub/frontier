"""Recompute the published tables from coded observations, with no model calls."""

import csv
from collections import Counter, defaultdict
from pathlib import Path

RESULTS = Path(__file__).resolve().parent
MODELS = ("8B", "14B")
MARKS = {"VALID", "I1", "I2", "I3", "I4"}
DOMAINS = ("algebra", "graph", "number", "sets")
ROUTES = ("positive", "switch", "negative")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(name):
    with (RESULTS / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def validate(rows, reviews):
    """Check the full grid, response coverage and human review-to-response join."""
    lookup = {r["id"]: r for r in rows}
    require(len(lookup) == len(rows) == 120, "Expected 120 distinct inputs")
    cells = {(r["card"], r["route"], r["row"]) for r in rows}
    expected = {(f"{d}-{n:02}", route, row) for d in DOMAINS for n in range(1, 6)
                for route in ROUTES for row in ("0", "1")}
    require(cells == expected, "Missing or duplicated cells in the 20 proof grids")
    for r in rows:
        valid = r["route"] == "positive" or (r["route"] == "switch" and r["row"] == "0")
        require(r["step"] in ({"0"} if valid else {"1", "2", "3", "4"}), r["id"])
        for m in MODELS:
            require(r[m] in MARKS, f"Unknown verdict in {r['id']}")
            require(r[m + "_hint"] in ({""} if valid else MARKS), f"Hint coverage in {r['id']}")

    require(len(reviews) == len({s["id"] for s in reviews}) == 20, "Expected 20 unique reviews")
    require({s["review_id"] for s in reviews} == {f"R{i:02}" for i in range(1, 21)}, "Review IDs")
    arms = Counter((s["model"], s["condition"]) for s in reviews)
    require(arms == {(m, c): 5 for m in MODELS for c in ("plain", "hint")}, "Review strata")
    for s in reviews:
        r = lookup[s["id"]]
        require(r["step"] != "0" and s["reviewer_step"] == r["step"], s["review_id"])
        require(s["explanation"] in {"correct", "incorrect", "absent"}, s["review_id"])
        require(s["guided"] in {"0", "1"}, s["review_id"])
    cards = [lookup[s["id"]]["card"] for s in reviews]
    require(len(set(cards)) == 18, "Review coverage")
    require(Counter(c.split("-")[0] for c in cards) == {d: 5 for d in DOMAINS}, "Review domains")


def located(r, column):
    return r["step"] != "0" and r[column] == "I" + r["step"]


def score(rows, model):
    grid = defaultdict(dict)
    for r in rows:
        grid[r["card"]][r["route"], r["row"]] = r
    valid = [r for r in rows if r["step"] == "0"]
    flawed = [r for r in rows if r["step"] != "0"]
    accepted = sum(r[model] == "VALID" for r in valid)
    rejected = sum(r[model] != "VALID" for r in flawed)
    counts = Counter(accepted=accepted, rejected=rejected, verdict=accepted + rejected)

    for g in grid.values():
        # Each matched pair is ordered (valid, flawed), irrespective of query order.
        a, b = g["switch", "0"], g["switch", "1"]
        passed_a, passed_b = a[model] == "VALID", b[model] != "VALID"
        counts["switch_verdict"] += passed_a and passed_b
        counts["switch_located"] += passed_a and located(b, model)
        counts["both_valid"] += passed_a and not passed_b
        counts["both_invalid"] += not passed_a and passed_b
        counts["reversed"] += not passed_a and not passed_b
        for route in ("positive", "negative"):
            left, right = (g[route, i][model] == "VALID" for i in ("0", "1"))
            counts[route + "_changed"] += left != right
        # A has two valid arguments and one flawed one. B has the opposite mix.
        pairs = [(g["positive", "0"], g["negative", "0"]), (a, g["negative", "0"]),
                 (g["positive", "1"], b), (g["positive", "1"], g["negative", "1"])]
        for good, bad in pairs:
            counts["pair_verdict"] += good[model] == "VALID" and bad[model] != "VALID"
            counts["pair_located"] += good[model] == "VALID" and located(bad, model)

    for r in flawed:
        before, after = located(r, model), located(r, model + "_hint")
        counts["plain"] += before
        counts["hint"] += after
        counts[{(True, True): "both", (False, True): "gain",
                (True, False): "loss", (False, False): "neither"}[before, after]] += 1
    return counts


def audit(rows, reviews):
    by_id = {r["id"]: r for r in rows}
    counts = Counter()
    for s in reviews:
        column = s["model"] + ("_hint" if s["condition"] == "hint" else "")
        hit = located(by_id[s["id"]], column)
        counts["located"] += hit
        counts["correct"] += s["explanation"] == "correct"
        if hit:
            counts["hit_" + s["explanation"]] += 1
    return [len(reviews), counts["located"], counts["correct"],
            counts["hit_correct"], counts["hit_incorrect"], counts["hit_absent"]]


def report(rows, reviews):
    validate(rows, reviews)
    scores = [score(rows, m) for m in MODELS]
    lines = [
        "# Pilot study · 20 claims",
        "",
        "[Project](../README.md) · [Worked example](methods.md#worked-example) · [Methods](methods.md) · "
        "[Decisions](decisions.csv) · [Review labels](reviews.csv)",
        "",
        "With the proof fixed and one premise changed, Qwen3-8B passed **2 of 20** pairs "
        "and Qwen3-14B passed **5 of 20**. A pass requires accepting the valid proof and "
        "naming the first unsupported step in the flawed version.",
        "",
        "Each model answered 120 ordinary prompts and 60 more with a hint. The pair scores "
        "reuse the ordinary responses. [Reproduce the tables](methods.md#verification).",
    ]

    def table(title, entries):
        lines.extend(["", "## " + title, "", "| Count | Qwen3-8B | Qwen3-14B |", "|---|---:|---:|"])
        for label, key, n in entries:
            lines.append(f"| {label} | {scores[0][key]}/{n} | {scores[1][key]}/{n} |")

    table("Unhinted judgments", [
        ("Valid proofs accepted", "accepted", 60),
        ("Flawed proofs rejected", "rejected", 60),
        ("Correct verdicts", "verdict", 120),
        ("Same premises, both verdicts correct", "pair_verdict", 80),
        ("Same premises, both verdicts and first error correct", "pair_located", 80),
        ("Changed premise, both verdicts correct", "switch_verdict", 20),
        ("Changed premise, both verdicts and first error correct", "switch_located", 20),
    ])
    table("What changed when the premise changed?", [
        ("Correct change in verdict", "switch_verdict", 20),
        ("Reversed verdicts", "reversed", 20),
        ("Accepted both", "both_valid", 20),
        ("Rejected both", "both_invalid", 20),
        ("Changed verdict on an always-valid argument", "positive_changed", 20),
        ("Changed verdict on an always-invalid argument", "negative_changed", 20),
    ])
    lines += ["", "This exploratory breakdown counts verdicts only. The first four rows partition "
              "the 20 pairs requiring a change. The last two rows describe separate controls."]
    table("First error on the same 60 flawed proofs", [
        ("Located without a hint", "plain", 60),
        ("Located with a hint", "hint", 60),
        ("Correct in both conditions", "both", 60),
        ("Gained with the hint", "gain", 60),
        ("Lost with the hint", "loss", 60),
        ("Missed in both conditions", "neither", 60),
    ])
    lines += ["", "## Human review", "",
              "One reviewer rated a subset of responses. The last three columns divide the step matches "
              "by the quality of the explanation.", "",
              "| Sample | Responses | Step matches | Correct reasons overall | Match + correct | Match + wrong | Match + absent |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for label, sample in [
        ("All", reviews),
        ("Excluding two guided reviews", [s for s in reviews if s["guided"] == "0"]),
        ("Excluding the first five reviews", [s for s in reviews if int(s["review_id"][1:]) > 5]),
    ]:
        lines.append(f"| {label} | " + " | ".join(map(str, audit(rows, sample))) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    actual = report(read_csv("decisions.csv"), read_csv("reviews.csv"))
    print(actual, end="")
    require(actual == (RESULTS / "README.md").read_text(encoding="utf-8"),
            "The recomputed tables differ from pilot/README.md")
    print("\nAll tables match pilot/README.md.")
