import unittest
from datetime import timedelta

from aurelia_simulation import START, simulate
from demand import evaluate
from risk import split


class Experiments(unittest.TestCase):
    def test_supply_does_not_change_demand(self):
        rows, orders = simulate()
        reduced, _ = simulate(supply=.7)
        self.assertEqual([r[5] for r in rows], [r[5] for r in reduced])
        self.assertEqual(len(orders), sum(r[6] for r in rows))
        self.assertTrue(all(b[6] <= a[6] for a, b in zip(rows, reduced, strict=True)))

    def test_zero_denominator_and_no_future_selection(self):
        zero = evaluate([0] * 208)
        shifted = evaluate([0] * 156 + [10] * 52)
        self.assertIsNone(zero["test"]["naive"]["wape"])
        self.assertEqual(zero["selected"], shifted["selected"])

    def test_risk_censoring_and_horizon(self):
        order = dict(created=START, cancelled=START + timedelta(days=8), amount=100,
                     promo=False, quoted_shipping_days=2, channel="web")
        first, second, end = [START + timedelta(days=d) for d in (14, 28, 42)]
        late = dict(order, created=end - timedelta(days=2), cancelled=None)
        train, _, test = split([order, late], first, second, end)
        self.assertEqual(train[1].tolist(), [0])
        self.assertEqual(len(test[1]), 0)


if __name__ == "__main__":
    unittest.main()
