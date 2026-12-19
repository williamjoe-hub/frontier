import unittest
from reproduce import MODES, read_data, score, validate


class StudyTests(unittest.TestCase):
    def setUp(self):
        self.rows = read_data()
        validate(self.rows)
        self.groups = [[r for r in self.rows if r["mode"] == m] for m in MODES]

    def test_pair_outcomes(self):
        for group, expected in zip(self.groups, [(0, 0, 0, 0, 0, 3, 2),
                                                  (1, 1, 1, 1, 4, 5, 5),
                                                  (0, 0, 1, 0, 4, 0, 0)]):
            stats = score(group)
            keys = ("main", "switch", "control", "negative", "accept", "reject", "locate")
            self.assertEqual(tuple(stats[k] for k in keys), expected)
            self.assertEqual(stats, score(group, first=True))

    def test_shortcuts_and_format(self):
        direct, think, _ = self.groups
        self.assertEqual(score(think, constant=2)["locate"], 5)
        self.assertEqual(score(think, constant=2)["main"], 0)
        self.assertEqual(score(think, constant=0)["verdict"], 10)
        stats = score(direct, field="readable")
        self.assertEqual((stats["main"], stats["accept"], stats["reject"]), (0, 1, 6))

    def test_coverage(self):
        high = self.groups[2]
        self.assertEqual([sum(r["state"] == s for r in high)
                          for s in ("parsed", "length", "timeout", "unissued")], [4, 4, 2, 6])
        self.assertFalse(any(r["gold"] and r["decision"] >= 0 for r in high))
        self.assertEqual(sum(r["gap"] in {"correct", "partial", "wrong"} for r in self.rows), 6)

    def test_malformed_tables(self):
        with self.assertRaises(ValueError):
            validate(self.rows[1:])
        with self.assertRaises(KeyError):
            validate(self.rows + self.rows[:1])
        next(r for r in self.rows if r["state"] == "length")["decision"] = 2
        with self.assertRaises(ValueError):
            validate(self.rows)


if __name__ == "__main__":
    unittest.main()
