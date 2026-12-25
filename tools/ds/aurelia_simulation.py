"""Aurelia DS v1: standalone synthetic experiment, with no external inputs."""

from datetime import date, timedelta
import math
from random import Random

VERSION = "aurelia-ds-v1"
START = date(2022, 1, 3)
WEEKS = 208
CATEGORIES = ("anillos", "collares", "aros", "pulseras")


def simulate(seed: int = 42, supply: float = 1.0):
    """Return daily SKU observations and created orders with outcome events.

    Each demand event requests one unit. Supply caps accepted orders before
    cancellations. The oracle count is visible only in the simulation.
    """
    rng = Random(seed)
    order_rng = Random(seed + 1)
    buyers = list(range(2500))
    weights = [rng.lognormvariate(0, 1) for _ in buyers]
    prices = [30 + rng.randrange(170) for _ in range(24)]
    observations, orders = [], []
    for day in range(WEEKS * 7):
        current = START + timedelta(days=day)
        for sku, price in enumerate(prices):
            category = CATEGORIES[sku // 6]
            promo = rng.random() < 0.12
            trend = 1 + 0.18 * day / (WEEKS * 7)
            seasonal = 1 + 0.2 * math.cos(2 * math.pi * (day + 24) / 365.25)
            rate = (0.15 + 0.45 * (sku % 6)) * trend * seasonal
            rate *= 1.3 if current.weekday() >= 5 else 1
            rate *= 1.45 if promo else 1
            arrivals = 0
            elapsed = rng.expovariate(rate)
            while elapsed < 1:
                arrivals += 1
                elapsed += rng.expovariate(rate)
            capacity = int(supply * rng.randrange(0, 9))
            placed = min(arrivals, capacity)
            observations.append((current, category, sku, promo, capacity, arrivals, placed))
            for buyer in order_rng.choices(buyers, weights=weights, k=placed):
                channel = order_rng.choice(("web", "app", "social"))
                shipping_days = order_rng.randint(2, 9)
                probability = 0.025 + 0.011 * shipping_days + 0.025 * (channel == "social")
                cancel_days = order_rng.randint(1, 10) if order_rng.random() < probability else None
                orders.append({
                    "id": len(orders) + 1, "buyer": buyer, "sku": sku,
                    "created": current, "channel": channel, "promo": promo,
                    "amount": price * (80 if promo else 100),
                    "quoted_shipping_days": shipping_days,
                    "cancelled": current + timedelta(days=cancel_days) if cancel_days else None,
                })
    return observations, orders
