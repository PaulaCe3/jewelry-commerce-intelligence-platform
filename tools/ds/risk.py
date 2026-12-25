"""Predict cancellation within seven days using creation-time information."""
from datetime import timedelta

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, confusion_matrix, precision_score, recall_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from aurelia_simulation import START, WEEKS


def split(orders, first, second, end):
    groups = []
    for lower, upper in ((START, first), (first, second), (second, end)):
        rows = [o for o in orders if lower <= o["created"] <= upper - timedelta(days=7)]
        x = [[o["amount"], int(o["promo"]), o["quoted_shipping_days"], o["channel"]] for o in rows]
        y = [int(o["cancelled"] is not None and o["cancelled"] <= o["created"] + timedelta(days=7)) for o in rows]
        groups.append((np.asarray(x, dtype=object), np.asarray(y)))
    return groups


def run(orders):
    end = START + timedelta(weeks=WEEKS, days=-1)
    (x, y), (xv, yv), (xt, yt) = split(orders, START + timedelta(weeks=125), START + timedelta(weeks=165), end)
    transform = ColumnTransformer([
        ("numeric", StandardScaler(), [0, 1, 2]),
        ("channel", OneHotEncoder(drop="first", handle_unknown="ignore"), [3]),
    ])
    model = make_pipeline(transform, LogisticRegression()).fit(x, y)
    results = {}
    for name, val, test in (
        ("prevalence", np.full(len(yv), y.mean()), np.full(len(yt), y.mean())),
        ("logistic", model.predict_proba(xv)[:, 1], model.predict_proba(xt)[:, 1]),
    ):
        # Illustration: missing a cancellation costs 4, reviewing a false alarm costs 1.
        def cost(scores, labels, threshold):
            _, fp, fn, _ = confusion_matrix(labels, scores >= threshold, labels=[0, 1]).ravel()
            return int(fp + 4 * fn)

        threshold = min(np.linspace(0, 1, 101), key=lambda t: cost(val, yv, t))
        bands = []
        for lo, hi in zip([0, .04, .08, .12], [.04, .08, .12, 1], strict=True):
            mask = (test >= lo) & (test < hi)
            if mask.any():
                bands.append([int(mask.sum()), float(test[mask].mean()), float(yt[mask].mean())])
        results[name] = {
            "threshold": float(threshold), "precision": precision_score(yt, test >= threshold, zero_division=0),
            "recall": recall_score(yt, test >= threshold, zero_division=0),
            "average_precision": average_precision_score(yt, test), "roc_auc": roc_auc_score(yt, test),
            "brier": brier_score_loss(yt, test), "cost": cost(test, yt, threshold), "calibration": bands,
            "confusion_tn_fp_fn_tp": confusion_matrix(yt, test >= threshold, labels=[0, 1]).ravel().tolist(),
        }
    return {"sizes": [len(y), len(yv), len(yt)], "test_prevalence": float(yt.mean()), "models": results,
            "coefficients": dict(zip(transform.get_feature_names_out(), model[-1].coef_[0], strict=True))}
