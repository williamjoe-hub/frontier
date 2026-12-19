import unittest
from reproduce import MODES, by_claim, coverage, read_data, score, validate


class StudyTests(unittest.TestCase):
    def setUp(self):
        self.rows = read_data()
        validate(self.rows)
        self.groups = {m: [r for r in self.rows if r["mode"] == m] for m in MODES}

    def test_pair_outcomes(self):
        outcomes = {"direct": (0, 0, 0, 0, 0, 3, 2),
                    "think": (1, 1, 1, 1, 4, 5, 5),
                    "high": (0, 0, 1, 0, 4, 0, 0),
                    "high_5090": (0, 0, 1, 0, 4, 1, 1),
                    "deepseek_max": (2, 2, 3, 0, 10, 2, 2),
                    "astra": (3, 4, 3, 1, 10, 6, 6)}
        self.assertEqual(set(self.groups), set(outcomes))
        for mode, expected in outcomes.items():
            group = self.groups[mode]
            stats = score(group)
            keys = ("main", "switch", "control", "negative", "accept", "reject", "locate")
            self.assertEqual(tuple(stats[k] for k in keys), expected)
            self.assertEqual(stats, score(group, first=True))

    def test_shortcuts_and_format(self):
        direct, think = self.groups["direct"], self.groups["think"]
        self.assertEqual(score(think, constant=2)["locate"], 5)
        self.assertEqual(score(think, constant=2)["main"], 0)
        self.assertEqual(score(think, constant=0)["verdict"], 10)
        stats = score(direct, field="readable")
        self.assertEqual((stats["main"], stats["accept"], stats["reject"]), (0, 1, 6))

    def test_coverage(self):
        high = self.groups["high"]
        self.assertEqual([sum(r["state"] == s for r in high)
                          for s in ("parsed", "length", "timeout", "unissued")], [4, 4, 2, 6])
        self.assertFalse(any(r["gold"] and r["decision"] >= 0 for r in high))
        self.assertEqual(sum(r["gap"] in {"correct", "partial", "wrong"}
                             for r in self.rows if r["mode"] in ("direct", "think", "high")), 6)

    def test_full_replay(self):
        rows = self.groups["high_5090"]
        self.assertEqual(coverage(rows), dict(received=16, parsed=5, label_only=3,
                         label_with_text=2, length=11, format=0, timeout=0,
                         unissued=0, complete_main=0, tokens=545865))
        self.assertEqual(coverage(self.groups["think"])["complete_main"], 3)
        self.assertTrue(all(r["gold"] == r["decision"] for r in rows if r["state"] == "parsed"))
        flawed = [r for r in rows if r["gold"] and r["state"] == "parsed"]
        self.assertEqual([(r["claim"], r["gap"], r["witness"], r["repair"])
                          for r in flawed], [("B", "partial", "correct", "wrong")])

    def test_deepseek_coverage(self):
        rows = self.groups["deepseek_max"]
        self.assertEqual(coverage(rows), dict(received=16, parsed=12, label_only=0,
                         label_with_text=12, length=4, format=0, timeout=0,
                         unissued=0, complete_main=2, tokens=357444))
        self.assertEqual(score(rows)["verdict"], 12)
        groups = by_claim(rows)
        for claim in "AB":
            self.assertEqual(groups[claim, "valid"], dict(assigned=3, exact=3, length=0))
            self.assertEqual(groups[claim, "flawed"], dict(assigned=1, exact=1, length=0))
        self.assertEqual(groups["C", "valid"], dict(assigned=4, exact=4, length=0))
        self.assertEqual(groups["C", "flawed"], dict(assigned=4, exact=0, length=4))
        self.assertEqual(sum(r["state"] == "length" for r in rows if r["route"] == "main"), 1)

    def test_deepseek_evidence(self):
        rows = self.groups["deepseek_max"]
        for r in rows:
            evidence = (r["gap"], r["witness"], r["repair"])
            if r["gold"] == 0:
                self.assertEqual(evidence, ("NA",) * 3)
            elif r["claim"] == "C":
                self.assertEqual(evidence, ("absent",) * 3)
            else:
                self.assertEqual(evidence, ("correct",) * 3)

    def test_astra(self):
        rows = self.groups["astra"]
        self.assertEqual(coverage(rows), dict(received=16, parsed=16, label_only=0,
                         label_with_text=16, length=None, format=0, timeout=0,
                         unissued=0, complete_main=3, tokens=12859))
        self.assertEqual(by_claim(rows)["C", "flawed"], dict(assigned=4, exact=4, length=None))
        for r in rows:
            self.assertEqual(r["decision"], r["gold"])
            expected = "correct" if r["gold"] else "NA"
            self.assertEqual((r["gap"], r["witness"], r["repair"]), (expected,) * 3)

    def test_token_cap_applies_only_where_configured(self):
        row = self.groups["astra"][0]
        row["tokens"] = 38913
        validate(self.rows)
        row["tokens"] = 0
        with self.assertRaises(ValueError):
            validate(self.rows)
        row["tokens"] = 38912
        self.groups["deepseek_max"][0]["tokens"] = 38913
        with self.assertRaises(ValueError):
            validate(self.rows)

    def test_no_length_inference_for_astra(self):
        row = next(r for r in self.groups["astra"] if not r["gold"])
        row.update(state="length", tokens=38912, decision=-1, readable=-1)
        with self.assertRaises(ValueError):
            validate(self.rows)

    def test_no_credit_for_missing_evidence(self):
        row = next(r for r in self.groups["high_5090"] if r["state"] == "length" and r["gold"])
        row["gap"] = "correct"
        with self.assertRaises(ValueError):
            validate(self.rows)

    def test_malformed_tables(self):
        with self.assertRaises(ValueError):
            validate(self.rows[1:])
        with self.assertRaises(ValueError):
            validate(self.rows + self.rows[:1])
        next(r for r in self.rows if r["state"] == "length")["decision"] = 2
        with self.assertRaises(ValueError):
            validate(self.rows)


if __name__ == "__main__":
    unittest.main()
