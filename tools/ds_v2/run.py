"""Run v2. Freeze model selection before generating reserved scenarios."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/ds"))

import matplotlib.pyplot as plt
import numpy as np

from aurelia_simulation import simulate
import cancellation
import forecast
import profiles

DEVELOPMENT = (42, 73)
RESERVED = (137, 293)


def describe(values):
    x = np.asarray(values, dtype=float)
    valid = x[np.isfinite(x)]
    sd = valid.std()
    return {"n": len(x), "missing": len(x) - len(valid), "mean": float(valid.mean()),
            "sd": float(sd), "skew": float(np.mean(((valid - valid.mean()) / sd)**3)) if sd else None,
            "quantiles_0_25_50_75_99_100": np.quantile(valid, [0, .25, .5, .75, .99, 1]).tolist()}


def eda(rows, orders):
    data = np.array([row[3:] for row in rows])
    sku = {}
    for row in rows:
        sku.setdefault(row[2], []).append(row[5])
    weekly = forecast.series(rows)
    x, y = cancellation.partitions(orders)[0]
    return {
        "sku_days": len(rows), "orders": len(orders), "days_zero_capacity": int(sum(data[:, 1] == 0)),
        "no_demand_sku_day_rate": {k: float(np.mean(np.asarray(v) == 0)) for k, v in sku.items()},
        "daily": {k: describe(data[:, i]) for i, k in enumerate(("promo", "capacity", "latent", "accepted"))},
        "promo_latent_correlation": forecast.correlation(data[:, 0], data[:, 2]),
        "stock_accepted_correlation": forecast.correlation(data[:, 1], data[:, 3]),
        "weekly": {k: {"stats": describe(v), "lag1": forecast.correlation(v[:-1], v[1:]),
                       "lag52": forecast.correlation(v[:-52], v[52:]),
                       "linear_units_per_week": float(np.polyfit(np.arange(len(v)), v, 1)[0])}
                   for k, v in weekly.items()},
        "risk_training": {"rate": float(y.mean()), "amount_cents": describe(x[:, 0]),
                          "quoted_days": describe(x[:, 2]),
                          "quoted_target_correlation": forecast.correlation(x[:, 2].astype(float), y)},
    }


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf-8")


def plots(output, results, choices):
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
    for name, title in (("demand", "Demanda latente · mejora de MAE (%)"),
                        ("profiles", "Clientes · ARI temporal"), ("risk", "Cancelación · costo evitado (4:1)")):
        values = []
        for result in results:
            if name == "demand":
                selected = baseline = 0
                for k, metric in result[name].items():
                    if k.startswith("latent/"):
                        rule = choices[name][k]
                        selected += metric["metrics"][rule["method"]]["mae"]
                        baseline += metric["metrics"][rule["baseline"]]["mae"]
                values.append(100 * (1 - selected / baseline))
            elif name == "profiles":
                values.append(result[name].get("temporal_ari") or 0)
            else:
                models = result[name]["models"]
                values.append(models["prevalence"]["actions"]["4"]["cost"] -
                              models[choices[name]["winner"]]["actions"]["4"]["cost"])
        fig, ax = plt.subplots(figsize=(7.5, 3.6))
        ax.bar([f'{r["seed"]} / {r["supply"]}' for r in results], values, color="#3E5862")
        ax.axhline({"demand": 5, "profiles": .6, "risk": 0}[name], color="#657B56", linestyle="--")
        ax.set(title=title, xlabel="Semilla / factor de capacidad")
        fig.tight_layout()
        fig.savefig(output / f"{name}.png", dpi=160)
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if (ROOT / "data/aurelia/ds").resolve() not in output.parents:
        parser.error("use a new private directory under data/aurelia/ds")
    output.mkdir(parents=True, exist_ok=False)
    development = [simulate(seed) for seed in DEVELOPMENT]
    dump(output / "eda_development.json", {seed: eda(*data) for seed, data in zip(DEVELOPMENT, development, strict=True)})
    print("EDA complete", flush=True)
    demand = forecast.select([rows for rows, _ in development])
    customers = profiles.select([orders for _, orders in development])
    models, rules, risk = cancellation.fit([orders for _, orders in development])
    choices = {"demand": demand, "profiles": customers, "risk": risk,
               "importance": cancellation.importance(models),
               "protocol_sha256": hashlib.sha256((ROOT / "docs/AURELIA_DS_V2_PROTOCOL.md").read_bytes()).hexdigest(),
               "development": DEVELOPMENT, "reserved": RESERVED}
    dump(output / "frozen.json", choices)
    print("Development selections frozen", flush=True)
    results = []
    for seed in RESERVED:
        for supply in (1, .7):
            rows, orders = simulate(seed, supply)
            results.append({"seed": seed, "supply": supply, "eda": eda(rows, orders),
                            "demand": forecast.evaluate(rows, demand), "profiles": profiles.evaluate(orders, customers),
                            "risk": cancellation.evaluate(orders, models, rules, risk)})
            print(seed, supply, flush=True)
    dump(output / "evaluation.json", results)
    plots(output, results, choices)


if __name__ == "__main__":
    main()
