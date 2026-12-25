from collections import defaultdict
from datetime import timedelta

import numpy as np
from sklearn.cluster import AgglomerativeClustering, DBSCAN, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, davies_bouldin_score, silhouette_score
from sklearn.preprocessing import RobustScaler, StandardScaler

from aurelia_simulation import START, WEEKS


def window(orders, end):
    groups = defaultdict(list)
    for o in orders:
        if end - timedelta(days=365) <= o["created"] < end and o["cancelled"] is None:
            groups[o["buyer"]].append(o)
    ids = sorted(groups)
    return ids, np.array([
        [(end - max(o["created"] for o in groups[i])).days, len(groups[i]),
         sum(o["amount"] for o in groups[i]) / 100, np.mean([o["promo"] for o in groups[i]])]
        for i in ids
    ])


def alternatives():
    for scale in ("standard", "robust"):
        for method in ("kmeans", "ward"):
            for k in range(2, 6):
                yield (scale, method, k, "log")
        for variant in ("raw", "clip", "no_promo"):
            yield (scale, "kmeans", 3, variant)
        yield (scale, "dbscan", 0, "log")


def fit(raw, config):
    scale, method, k, variant = config
    x = raw.copy()
    if variant != "raw":
        x[:, :3] = np.log1p(x[:, :3])
    if variant == "clip":
        x = np.clip(x, *np.quantile(x, [.01, .99], axis=0))
    if variant == "no_promo":
        x = x[:, :3]
    x = (RobustScaler() if scale == "robust" else StandardScaler()).fit_transform(x)
    model = {"kmeans": lambda: KMeans(k, n_init=5, random_state=42),
             "ward": lambda: AgglomerativeClustering(n_clusters=k),
             "dbscan": lambda: DBSCAN(eps=.45, min_samples=12)}[method]()
    return x, model.fit_predict(x)


def score(raw, config, *, detailed=False):
    x, labels = fit(raw, config)
    mask = labels >= 0
    groups = np.unique(labels[mask])
    valid = 1 < len(groups) < mask.sum()
    rng = np.random.default_rng(42)
    ari = []
    for _ in range(3):
        sample = rng.choice(len(x), int(.8 * len(x)), replace=False)
        ari.append(adjusted_rand_score(labels[sample], fit(raw[sample], config)[1]))
    result = {
        "silhouette": float(silhouette_score(x[mask], labels[mask], sample_size=min(1000, mask.sum()), random_state=42)) if valid else None,
        "davies_bouldin": float(davies_bouldin_score(x[mask], labels[mask])) if valid else None,
        "ari": float(np.median(ari)), "coverage": float(mask.mean()),
    }
    if detailed:
        pca = PCA(n_components=2).fit(x)
        result.update(
            profiles=[{"n": int(sum(labels == k)), "median_rfm_promo": np.median(raw[labels == k], axis=0).tolist()} for k in groups],
            pca_variance=pca.explained_variance_ratio_.tolist(), pca_loadings=pca.components_.tolist(),
        )
    return result, labels


def windows(orders):
    end = START + timedelta(weeks=WEEKS, days=-10)
    return window(orders, end - timedelta(days=365)), window(orders, end)


def select(development):
    matrices = [raw for orders in development for _, raw in windows(orders)]
    trials = []
    for config in alternatives():
        scores = [score(raw, config)[0] for raw in matrices]
        eligible = all(s["coverage"] >= .9 and s["ari"] >= .7 and s["silhouette"] is not None for s in scores)
        trials.append({"config": config, "scores": scores, "eligible": eligible})
    eligible = [r for r in trials if r["eligible"]]
    winner = max(eligible, key=lambda r: np.mean([s["silhouette"] for s in r["scores"]])) if eligible else None
    return {"config": winner["config"] if winner else None, "trials": trials}


def evaluate(orders, frozen):
    config = frozen["config"]
    if config is None:
        return {"status": "no_eligible_model"}
    (ids0, raw0), (ids1, raw1) = windows(orders)
    a, la = score(raw0, config, detailed=True)
    b, lb = score(raw1, config, detailed=True)
    common, i, j = np.intersect1d(ids0, ids1, return_indices=True)
    return {"earlier": a, "later": b, "common": len(common),
            "temporal_ari": adjusted_rand_score(la[i], lb[j]) if len(common) >= 2 else None}
