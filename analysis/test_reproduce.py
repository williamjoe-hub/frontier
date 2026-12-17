"""Checks for the scoring rules and the tables in the study brief."""

import unittest

from reproduce import RESULTS, audit, read_csv, report, score, validate


def perfect_grid():
    rows = []
    for route in ("positive", "switch", "negative"):
        for row in ("0", "1"):
            valid = route == "positive" or (route == "switch" and row == "0")
            rows.append({"card": "test", "route": route, "row": row,
                         "step": "0" if valid else "2", "8B": "VALID" if valid else "I2",
                         "8B_hint": "" if valid else "I2"})
    return rows


class Scoring(unittest.TestCase):
    def test_one_grid(self):
        result = score(perfect_grid(), "8B")
        self.assertEqual(result["pair_located"], 4)
        self.assertEqual(result["switch_located"], 1)
        self.assertEqual(result["both"], 3)

    def test_validity_and_location_are_separate(self):
        rows = perfect_grid()
        next(r for r in rows if r["route"] == "switch" and r["row"] == "1")["8B"] = "I3"
        result = score(rows, "8B")
        self.assertEqual(result["switch_verdict"], 1)
        self.assertEqual(result["switch_located"], 0)
        self.assertEqual(result["pair_located"], 3)
        self.assertEqual(result["gain"], 1)

    def test_same_verdict_never_passes_a_switch(self):
        for verdict in ("VALID", "I2"):
            rows = perfect_grid()
            for r in rows:
                r["8B"] = verdict
            result = score(rows, "8B")
            self.assertEqual(result["verdict"], 3)
            self.assertEqual(result["switch_located"], 0)
            self.assertEqual(result["pair_verdict"], 0)

    def test_review_uses_the_selected_response(self):
        rows = [{"id": "test", "step": "1", "14B": "I2", "14B_hint": "I1"}]
        item = {"id": "test", "model": "14B", "condition": "plain", "explanation": "correct"}
        self.assertEqual(audit(rows, [item]), [1, 0, 1, 0, 0, 0])
        self.assertEqual(audit(rows, [dict(item, condition="hint")]), [1, 1, 1, 1, 0, 0])

    def test_invalid_grid_and_missing_decision(self):
        reviews, rows = read_csv("reviews.csv"), read_csv("decisions.csv")
        with self.assertRaises(ValueError):
            validate(rows[:-1] + [rows[0]], reviews)
        next(r for r in rows if r["step"] != "0")["14B_hint"] = ""
        with self.assertRaises(ValueError):
            validate(rows, reviews)

    def test_published_counts(self):
        rows, reviews = read_csv("decisions.csv"), read_csv("reviews.csv")
        self.assertEqual(report(rows, reviews), (RESULTS / "README.md").read_text(encoding="utf-8"))
        keys = ("verdict", "pair_verdict", "pair_located", "switch_located", "plain", "hint", "gain", "loss")
        for model, expected in [("8B", (61, 10, 5, 2, 26, 26, 7, 7)),
                                ("14B", (84, 34, 24, 5, 28, 30, 7, 5))]:
            values = score(rows, model)
            self.assertEqual(tuple(values[k] for k in keys), expected)
        self.assertEqual(audit(rows, reviews), [20, 9, 6, 6, 2, 1])


if __name__ == "__main__":
    unittest.main()
