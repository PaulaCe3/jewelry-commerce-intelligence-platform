"""Four-week rolling-origin evaluation of category units."""

import json
from statistics import mean, quantiles

from aurelia_simulation import CATEGORIES, START, WEEKS, simulate

HORIZON = 4


def forecasts(history):
    return {
        "naive": [history[-1]] * HORIZON,
        "seasonal": history[-52:-48],
        "mean_8": [mean(history[-8:])] * HORIZON,
    }


def evaluate(series):
    # The first 13 origins select and calibrate; the final 13 evaluate.
    origins = range(104, WEEKS, HORIZON)
    errors = {name: [] for name in forecasts(series[:104])}
    for origin in origins:
        actual = series[origin:origin + HORIZON]
        for name, predictions in forecasts(series[:origin]).items():
            errors[name].append([p - y for p, y in zip(predictions, actual, strict=True)])
    selected = min(errors, key=lambda name: mean(abs(e) for fold in errors[name][:13] for e in fold))
    metrics = {}
    denominator = sum(series[156:])
    for name, folds in errors.items():
        test = [e for fold in folds[13:] for e in fold]
        metrics[name] = {
            "mae": mean(abs(e) for e in test),
            "bias": mean(test),
            "wape": sum(abs(e) for e in test) / denominator if denominator else None,
        }
    radius = quantiles([abs(e) for fold in errors[selected][:13] for e in fold], n=10)[8]
    return {
        "selected": selected,
        "test": metrics,
        "test_interval_coverage": mean(abs(e) <= radius for fold in errors[selected][13:] for e in fold),
        "next_four_weeks": [
            [p, max(0, p - radius), p + radius] for p in forecasts(series)[selected]
        ],
    }


def run(seed, supply):
    daily, orders = simulate(seed, supply)
    demand = {c: [0] * WEEKS for c in CATEGORIES}
    accepted = {c: [0] * WEEKS for c in CATEGORIES}
    for day, category, _, _, capacity, units, placed in daily:
        assert 0 <= placed <= min(capacity, units)
        week = (day - START).days // 7
        demand[category][week] += units
        accepted[category][week] += placed
    assert len(orders) == sum(map(sum, accepted.values()))
    return {
        "seed": seed, "supply": supply, "orders": len(orders),
        "stockout_days": sum(row[4] == 0 for row in daily),
        "promo_days": sum(row[3] for row in daily),
        "unserved_units": sum(row[5] - row[6] for row in daily),
        "zero_demand_sku_days": sum(row[5] == 0 for row in daily),
        "category": {
            c: {"latent_demand": evaluate(demand[c]), "accepted_orders": evaluate(accepted[c])}
            for c in CATEGORIES
        },
    }


if __name__ == "__main__":
    print(json.dumps([run(42, 1), run(42, 0.7), run(73, 1)], indent=2))
