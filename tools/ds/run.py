"""Run the three experiments in order and save private aggregate results."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt

from aurelia_simulation import simulate
from demand import run as demand
from customers import run as customers
from risk import run as risk


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    private = (Path(__file__).resolve().parents[2] / "data" / "aurelia" / "ds").resolve()
    if private not in output.parents:
        parser.error("output must be a new directory under data/aurelia/ds")
    output.mkdir(parents=True, exist_ok=False)
    for name, experiment in (
        ("demand", lambda: [demand(42, 1), demand(42, .7), demand(73, 1)]),
        ("customers", lambda: [customers(simulate(seed, 1)[1]) for seed in (42, 73)]),
        ("risk", lambda: [risk(simulate(seed, 1)[1]) for seed in (42, 73)]),
    ):
        result = experiment()
        (output / f"{name}.json").write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
        fig, ax = plt.subplots(figsize=(7.5, 3.6))
        if name == "demand":
            rows = result[0]["category"]
            for method in ("naive", "seasonal", "mean_8"):
                ax.plot(list(rows), [r["latent_demand"]["test"][method]["mae"] for r in rows.values()], marker="o", label=method)
            ax.legend()
            ax.set_ylabel("MAE · unidades semanales")
        elif name == "customers":
            for scale in ("StandardScaler", "RobustScaler"):
                rows = [r for r in result[0]["alternatives"] if r["scale"] == scale]
                ax.scatter([r["median_ari"] for r in rows], [r["silhouette"] for r in rows], label=scale)
            ax.legend()
            ax.set(xlabel="Estabilidad · ARI", ylabel="Separación · silhouette")
        else:
            ax.plot([0, .16], [0, .16], color="#3E5862")
            bands = result[0]["models"]["logistic"]["calibration"]
            ax.scatter([r[1] for r in bands], [r[2] for r in bands], color="#657B56")
            ax.set(xlabel="Probabilidad estimada", ylabel="Frecuencia observada")
        fig.tight_layout()
        fig.savefig(output / f"{name}.png", dpi=180)
        plt.close(fig)
        print(name, flush=True)


if __name__ == "__main__":
    main()
