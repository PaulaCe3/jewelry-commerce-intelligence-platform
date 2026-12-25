"""Explore customer structure using completed synthetic orders."""
from collections import defaultdict
from datetime import timedelta
from statistics import median

import numpy as np
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import RobustScaler, StandardScaler

from aurelia_simulation import START, WEEKS


def run(orders):
    cutoff = START + timedelta(weeks=WEEKS, days=-10)
    profiles = defaultdict(list)
    for order in orders:
        if cutoff - timedelta(days=365) <= order["created"] < cutoff and order["cancelled"] is None:
            profiles[order["buyer"]].append(order)
    raw = np.array([
        [(cutoff - max(o["created"] for o in rows)).days, len(rows),
         sum(o["amount"] for o in rows) / 100,
         sum(o["promo"] for o in rows) / len(rows)]
        for rows in profiles.values()
    ])
    features = raw.copy()
    features[:, :3] = np.log1p(features[:, :3])
    rng = np.random.default_rng(42)
    results = []
    for scaler_type in (StandardScaler, RobustScaler):
        x = scaler_type().fit_transform(features)
        for k in range(2, 6):
            for method in ("kmeans", "ward"):
                def fit(data):
                    model = KMeans(k, n_init=10, random_state=42) if method == "kmeans" else AgglomerativeClustering(n_clusters=k)
                    return model.fit_predict(data)

                labels = fit(x)
                stability = []
                for _ in range(5):
                    sample = rng.choice(len(x), int(0.8 * len(x)), replace=False)
                    subset = scaler_type().fit_transform(features[sample])
                    stability.append(adjusted_rand_score(labels[sample], fit(subset)))
                results.append({
                    "method": method, "scale": scaler_type.__name__, "k": k,
                    "silhouette": silhouette_score(x, labels), "median_ari": median(stability),
                    "profiles": [
                        {"size": int(sum(labels == group)), "medians_r_f_m_promo": np.median(raw[labels == group], axis=0).tolist()}
                        for group in range(k)
                    ],
                })
    return {"buyers": len(raw), "alternatives": results}
