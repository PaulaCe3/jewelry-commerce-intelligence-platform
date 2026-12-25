"""Expanding-origin forecasts with a disjoint development interval."""
import numpy as np
from sklearn.linear_model import Ridge

from aurelia_simulation import CATEGORIES, START

BASELINES = ("naive", "seasonal", "mean8")


def candidates(y):
    n = len(y)
    level = y[0]
    for value in y[1:]:
        level = .2 * value + .8 * level

    def calendar(t):
        a = 2 * np.pi * t / 52
        return np.column_stack((t / 52, np.sin(a), np.cos(a)))

    harmonic = Ridge(alpha=1).fit(calendar(np.arange(n)), y)
    return {
        "naive": np.repeat(y[-1], 4), "seasonal": y[-52:-48],
        "mean8": np.repeat(np.mean(y[-8:]), 4), "ses": np.repeat(level, 4),
        "harmonic": np.maximum(0, harmonic.predict(calendar(np.arange(n, n + 4)))),
    }


def series(rows):
    result = {}
    for target, column in (("latent", 5), ("accepted", 6)):
        for category in CATEGORIES:
            y = np.zeros(208)
            for row in rows:
                if row[1] == category:
                    y[(row[0] - START).days // 7] += row[column]
            result[f"{target}/{category}"] = y
    return result


def errors(y, start, stop):
    result = {}
    for origin in range(start, stop, 4):
        for name, forecast in candidates(y[:origin]).items():
            result.setdefault(name, []).extend(forecast - y[origin:origin + 4])
    return result


def select(development):
    pooled = {}
    for rows in development:
        for key, y in series(rows).items():
            for method, error in errors(y, 104, 156).items():
                pooled.setdefault(key, {}).setdefault(method, []).extend(error)
    return {
        key: {
            "method": min(methods, key=lambda m: np.mean(np.abs(methods[m]))),
            "baseline": min(BASELINES, key=lambda m: np.mean(np.abs(methods[m]))),
            "radii": {m: float(np.quantile(np.abs(e), .9)) for m, e in methods.items()},
        }
        for key, methods in pooled.items()
    }


def evaluate(rows, frozen):
    result = {}
    for key, y in series(rows).items():
        rule = frozen[key]
        metrics = {}
        for method, raw in errors(y, 156, 208).items():
            e = np.asarray(raw)
            radius = rule["radii"][method]
            prediction = e + y[156:]
            lower = np.maximum(0, prediction - radius)
            upper = prediction + radius
            metrics[method] = {
                "mae": float(np.abs(e).mean()), "rmse": float(np.sqrt((e ** 2).mean())),
                "bias": float(e.mean()), "wape": float(np.abs(e).sum() / y[156:].sum()) if y[156:].sum() else None,
                "coverage": float(((lower <= y[156:]) & (y[156:] <= upper)).mean()),
                "interval_width": float((upper - lower).mean()),
                "residual_lag1": correlation(e[:-1], e[1:]),
            }
        next_values = candidates(y)[rule["method"]]
        radius = rule["radii"][rule["method"]]
        result[key] = {"metrics": metrics, "forecast": [
            [float(v), float(max(0, v - radius)), float(v + radius)] for v in next_values
        ]}
    return result


def correlation(a, b):
    return float(np.corrcoef(a, b)[0, 1]) if np.std(a) and np.std(b) else None
