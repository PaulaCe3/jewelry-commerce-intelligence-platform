import unittest
from datetime import timedelta

import numpy as np

from run import DEVELOPMENT, RESERVED
from aurelia_simulation import START, simulate
import cancellation
import forecast
import profiles


class V2Tests(unittest.TestCase):
    def test_seeds_disjoint_and_supply_preserves_oracle(self):
        self.assertFalse(set(DEVELOPMENT) & set(RESERVED))
        a, _ = simulate()
        b, _ = simulate(supply=.7)
        self.assertEqual([r[:4] + (r[5],) for r in a], [r[:4] + (r[5],) for r in b])

    def test_forecast_selection_window_and_constant_series(self):
        y = np.ones(208)
        other = y.copy()
        other[156:] = 100
        self.assertEqual(forecast.errors(y, 104, 156), forecast.errors(other, 104, 156))
        self.assertIsNone(forecast.correlation(y, y))

    def test_segment_determinism(self):
        data = np.random.default_rng(42).uniform(1, 10, (80, 4))
        config = ("robust", "kmeans", 3, "log")
        np.testing.assert_array_equal(profiles.fit(data, config)[1], profiles.fit(data, config)[1])

    def test_censoring_and_creation_time_allowlist(self):
        first = START + timedelta(weeks=125)
        second = START + timedelta(weeks=165)
        base = dict(amount=100, promo=False, quoted_shipping_days=7, channel="web")
        orders = [
            dict(base, created=first - timedelta(days=6), cancelled=None),
            dict(base, created=first, cancelled=first + timedelta(days=7)),
            dict(base, created=second, cancelled=second + timedelta(days=8)),
        ]
        train, valid, test = cancellation.partitions(orders)
        self.assertEqual(len(train[1]), 0)
        self.assertEqual(valid[1].tolist(), [1])
        self.assertEqual(test[1].tolist(), [0])
        self.assertEqual(valid[0].tolist(), [[100, 0, 7, "web"]])

    def test_threshold_validation_cost(self):
        self.assertGreater(cancellation.threshold(np.array([0, 0]), np.array([1., 1.]), 4), 1)


if __name__ == "__main__":
    unittest.main()
