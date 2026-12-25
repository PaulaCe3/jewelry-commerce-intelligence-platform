from datetime import timedelta

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, brier_score_loss, confusion_matrix,
                             f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from aurelia_simulation import START, WEEKS
from risk import split

COSTS = (2, 4, 10)


def partitions(orders):
    return split(orders, START + timedelta(weeks=125), START + timedelta(weeks=165),
                 START + timedelta(weeks=WEEKS, days=-1))


def estimators():
    return {
        "logistic": LogisticRegression(C=1),
        "forest": RandomForestClassifier(n_estimators=80, max_depth=5, min_samples_leaf=50, random_state=42),
        "boosting": GradientBoostingClassifier(n_estimators=60, max_depth=2, random_state=42),
    }


def fit(development):
    splits = [partitions(orders) for orders in development]
    x, y = [np.concatenate([s[0][i] for s in splits]) for i in range(2)]
    xv, yv = [np.concatenate([s[1][i] for s in splits]) for i in range(2)]
    models = {}
    for name, model in estimators().items():
        encode = ColumnTransformer([("numeric", StandardScaler(), [0, 1, 2]),
                                     ("channel", OneHotEncoder(handle_unknown="ignore"), [3])])
        models[name] = make_pipeline(encode, model).fit(x, y)
    quoted = x[:, 2].astype(int) >= 7
    rules = {"prevalence": float(y.mean()),
             "rule": [float(y[~quoted].mean()), float(y[quoted].mean())]}
    val = predict(models, rules, xv)
    aps = {name: float(average_precision_score(yv, scores)) for name, scores in val.items()}
    winner = max(aps, key=aps.get)
    thresholds = {name: {str(c): threshold(yv, scores, c) for c in COSTS} for name, scores in val.items()}
    return models, rules, {"winner": winner, "validation_ap": aps, "thresholds": thresholds}


def predict(models, rules, x):
    return {"prevalence": np.full(len(x), rules["prevalence"]),
            "rule": np.asarray(rules["rule"])[(x[:, 2].astype(int) >= 7).astype(int)],
            **{name: model.predict_proba(x)[:, 1] for name, model in models.items()}}


def threshold(y, scores, ratio):
    grid = np.r_[np.linspace(0, 1, 101), np.nextafter(1., 2.)]
    return float(min(grid, key=lambda t: (np.sum((scores >= t) & (y == 0))
                                         + ratio * np.sum((scores < t) & (y == 1)), -t)))


def evaluate(orders, models, rules, frozen):
    x, y = partitions(orders)[2]
    result = {}
    for name, scores in predict(models, rules, x).items():
        actions = {}
        bands = []
        for lo, hi in zip((0, .04, .08, .12), (.04, .08, .12, 1.01), strict=True):
            mask = (scores >= lo) & (scores < hi)
            if mask.any():
                bands.append([int(mask.sum()), float(scores[mask].mean()), float(y[mask].mean())])
        for cost, t in frozen["thresholds"][name].items():
            pred = scores >= t
            tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel().tolist()
            actions[cost] = {"precision": float(precision_score(y, pred, zero_division=0)),
                             "recall": float(recall_score(y, pred, zero_division=0)),
                             "f1": float(f1_score(y, pred, zero_division=0)),
                             "matrix": [tn, fp, fn, tp], "cost": fp + int(cost) * fn}
        result[name] = {"ap": float(average_precision_score(y, scores)), "roc": float(roc_auc_score(y, scores)),
                        "brier": float(brier_score_loss(y, scores)), "calibration": bands, "actions": actions}
    return {"n": len(y), "rate": float(y.mean()), "models": result}


def importance(models):
    return {name: dict(zip(model[0].get_feature_names_out(),
                           (model[1].coef_[0] if name == "logistic" else model[1].feature_importances_).tolist(), strict=True))
            for name, model in models.items()}
