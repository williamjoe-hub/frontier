"""Regression checks for the public development data and the scoring rule."""

import copy
import math
import unittest

from calibrator import fit, make_prediction, predict, prior
from reproduce import decide, load


class Calibration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (cls.train, cls.labels), (cls.x, cls.truth) = load()
        cls.fits = {a: fit(cls.train["8b"], cls.labels, a) for a in ("joint", "pair")}

    def test_design_prior_and_tie_breaking(self):
        p = make_prediction([prior(i) for i in range(1, 5)])["p"]
        for actual, expected in zip(p, [0.5] + [0.125] * 4, strict=True):
            self.assertAlmostEqual(actual, expected)
        self.assertEqual(decide(p), 0)
        self.assertEqual(decide([0.3, 0.1, 0.25, 0.25, 0.1]), 2)

    def test_chain_rule(self):
        for logits in (
            (1.2, -0.3, 0.1, 2.0),
            (1000.0,) * 4,
            (-1000.0, 1000.0, 1000.0, -1000.0),
        ):
            result = make_prediction(logits)
            self.assertAlmostEqual(sum(result["p"]), 1)
            self.assertTrue(all(map(math.isfinite, result["logp"])))
        self.assertAlmostEqual(make_prediction([math.log(4)] * 4)["p"][0], 0.8**4)

    def test_no_suffix_supervision(self):
        changed = copy.deepcopy(self.train["8b"])
        for u, r in self.labels.items():
            if r["step"]:
                for channel in changed[u].values():
                    for j in range(r["step"], 4):
                        channel[j] += 100
        for a in self.fits:
            self.assertEqual(fit(changed, self.labels, a), self.fits[a])
            self.assertEqual(self.fits[a]["exposures"], 208)
        self.assertEqual(self.fits["pair"]["paired"], 16)

    def test_current_prefix(self):
        x = self.x["14b"]["V118"]
        changed = copy.deepcopy(x)
        changed["G"][3] -= 99
        for f in self.fits.values():
            self.assertEqual(predict(f, x)["z"][:3], predict(f, changed)["z"][:3])

    def test_worked_example(self):
        for u, y, initial, paired in (
            ("V105", 0, 0.465, 0.639),
            ("V118", 3, 0.224, 0.148),
        ):
            self.assertEqual(self.truth[u]["step"], y)
            for a, p, d in (("joint", initial, 3), ("pair", paired, y)):
                result = predict(self.fits[a], self.x["35"][u])
                self.assertAlmostEqual(result["p"][0], p, delta=0.0005)
                self.assertEqual(decide(result["p"]), d)


if __name__ == "__main__":
    unittest.main()
