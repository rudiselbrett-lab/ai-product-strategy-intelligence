"""Deterministic mock data generator.

Produces a realistic customer-signal dataset for a retail/commercial bank by
sampling from the planted theme catalog (catalog.py). Same seed → identical
output, and the realized per-theme counts are written to
data/ground_truth_themes.json so downstream AI analysis can be evaluated
against known truth.
"""

from __future__ import annotations

import csv
import json
import random
import re
from datetime import date, timedelta
from pathlib import Path

from app.core.domain import PRODUCT_AREAS
from app.datagen.catalog import THEMES, ThemeSpec

SEED = 42
DEFAULT_RECORD_COUNT = 1200
ANCHOR_DATE = date(2026, 6, 30)  # fixed so generation is fully deterministic
MONTHS_BACK = 12

CSV_COLUMNS = [
    "record_id", "customer_id", "customer_segment", "date", "source",
    "channel", "product_area", "feedback_text", "sentiment",
    "severity", "star_rating", "nps_score",
]

# Baseline mix before per-theme skews are applied.
BASE_SOURCE_WEIGHTS = {
    "customer_feedback": 1.5,
    "support_ticket": 1.5,
    "survey_response": 1.0,
    "app_review": 1.0,
    "feature_request": 0.6,
}
BASE_SEGMENT_WEIGHTS = {
    "retail": 2.2,
    "small_business": 0.9,
    "commercial": 0.5,
    "wealth_management": 0.4,
}
CHANNEL_WEIGHTS_BY_SOURCE = {
    "customer_feedback": {"web": 2, "email": 2, "mobile_app": 2, "branch": 1, "phone": 1},
    "support_ticket": {"phone": 3, "web": 2, "email": 2, "mobile_app": 1},
    "survey_response": {"email": 3, "web": 2},
    "app_review": {"mobile_app": 1},
    "feature_request": {"web": 2, "mobile_app": 2, "email": 1},
}

# Month index 0 = oldest, 11 = most recent. Rising themes ramp hard in the
# final quarter so "emerging trend" detection has real signal to find.
TREND_MULTIPLIERS = {
    "flat": [1.0] * 12,
    "rising": [0.35] * 8 + [1.2, 1.8, 2.4, 3.0],
    "declining": [2.5, 2.2, 1.9, 1.6, 1.2, 0.9, 0.7, 0.5, 0.4, 0.35, 0.3, 0.3],
}

_SLOT_RE = re.compile(r"\{(\w+)\}")


def _slot_fillers(rng: random.Random) -> dict[str, callable]:
    return {
        "days": lambda: str(rng.choice([2, 3, 3, 4, 5, 5, 6, 7, 10])),
        "weeks": lambda: str(rng.choice([2, 3, 3, 4, 6])),
        "hours": lambda: str(rng.choice([2, 3, 4, 5, 6])),
        "minutes": lambda: str(rng.choice([15, 20, 25, 30, 40, 45, 50, 90])),
        "times": lambda: str(rng.choice([2, 3, 3, 4, 5])),
        "amount": lambda: f"${rng.choice([40, 75, 120, 250, 400, 800, 1200, 2500]):,}",
        "competitor": lambda: rng.choice(
            ["Chase", "Wise", "Revolut", "my old bank", "another bank I use"]
        ),
        "phone_os": lambda: rng.choice(["iPhone", "Android", "Pixel", "Samsung"]),
        "version": lambda: f"{rng.choice([7, 8])}.{rng.randint(0, 9)}",
        "city": lambda: rng.choice(
            ["Lisbon", "Toronto", "Mexico City", "London", "Singapore", "Denver"]
        ),
        "month_word": lambda: rng.choice(["January", "March", "April", "May"]),
        "year": lambda: str(ANCHOR_DATE.year),
        "rate": lambda: f"{rng.choice([5.9, 6.2, 6.5])}",
        "rate2": lambda: f"{rng.choice([7.1, 7.4, 7.9])}",
    }


def _weighted_choice(rng: random.Random, weights: dict[str, float]) -> str:
    keys = list(weights)
    return rng.choices(keys, weights=[weights[k] for k in keys], k=1)[0]


def _merge_weights(base: dict[str, float], skew: dict[str, float]) -> dict[str, float]:
    return {k: v * skew.get(k, 1.0) for k, v in base.items()}


def _month_starts() -> list[date]:
    """First day of each of the trailing MONTHS_BACK months, oldest first."""
    months: list[date] = []
    y, m = ANCHOR_DATE.year, ANCHOR_DATE.month
    for _ in range(MONTHS_BACK):
        months.append(date(y, m, 1))
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return list(reversed(months))


def _random_day_in_month(rng: random.Random, month_start: date) -> date:
    if month_start.month == 12:
        next_start = date(month_start.year + 1, 1, 1)
    else:
        next_start = date(month_start.year, month_start.month + 1, 1)
    span = (min(next_start, ANCHOR_DATE + timedelta(days=1)) - month_start).days
    return month_start + timedelta(days=rng.randrange(max(span, 1)))


def _record_sentiment(rng: random.Random, theme: ThemeSpec) -> str:
    """Dominant theme sentiment with realistic jitter."""
    r = rng.random()
    if theme.sentiment == "negative":
        return "negative" if r < 0.85 else "neutral"
    if theme.sentiment == "positive":
        return "positive" if r < 0.85 else "neutral"
    if r < 0.80:
        return "neutral"
    return "negative" if r < 0.90 else "positive"


def _source_specific_fields(
    rng: random.Random, source: str, sentiment: str
) -> dict[str, int | str | None]:
    severity = star = nps = None
    if source == "support_ticket":
        severity = _weighted_choice(
            rng,
            {"low": 1, "medium": 3, "high": 3, "critical": 1}
            if sentiment == "negative"
            else {"low": 3, "medium": 2, "high": 0.5},
        )
    elif source == "app_review":
        star = rng.choice(
            {"negative": [1, 1, 2, 2], "neutral": [3, 3, 4], "positive": [4, 5, 5, 5]}[
                sentiment
            ]
        )
    elif source == "survey_response":
        nps = rng.choice(
            {"negative": [0, 1, 2, 3, 4, 5, 6], "neutral": [7, 7, 8, 8], "positive": [9, 9, 10, 10]}[
                sentiment
            ]
        )
    return {"severity": severity, "star_rating": star, "nps_score": nps}


def _build_customer_pool(rng: random.Random, n_customers: int = 420) -> dict[str, list[str]]:
    """Customers grouped by segment; segment fixed per customer."""
    pool: dict[str, list[str]] = {s: [] for s in BASE_SEGMENT_WEIGHTS}
    for i in range(1, n_customers + 1):
        segment = _weighted_choice(rng, BASE_SEGMENT_WEIGHTS)
        pool[segment].append(f"CUST-{i:04d}")
    return pool


def _fill_template(rng: random.Random, template: str) -> str:
    fillers = _slot_fillers(rng)
    return _SLOT_RE.sub(lambda m: fillers[m.group(1)]() if m.group(1) in fillers else m.group(0), template)


def generate_records(
    n: int = DEFAULT_RECORD_COUNT, seed: int = SEED
) -> tuple[list[dict], dict]:
    """Generate `n` records plus the ground-truth summary. Deterministic per seed."""
    rng = random.Random(seed)
    months = _month_starts()
    customers = _build_customer_pool(rng)

    # Joint (theme, month) sampling distribution: theme volume × trend shape.
    cells: list[tuple[ThemeSpec, int]] = []
    cell_weights: list[float] = []
    for theme in THEMES:
        for month_idx, mult in enumerate(TREND_MULTIPLIERS[theme.trend]):
            cells.append((theme, month_idx))
            cell_weights.append(theme.weight * mult)

    theme_counts: dict[str, int] = {t.key: 0 for t in THEMES}
    theme_monthly: dict[str, list[int]] = {t.key: [0] * MONTHS_BACK for t in THEMES}
    records: list[dict] = []

    for i in range(1, n + 1):
        theme, month_idx = rng.choices(cells, weights=cell_weights, k=1)[0]
        theme_counts[theme.key] += 1
        theme_monthly[theme.key][month_idx] += 1

        product_area = (
            rng.choice(PRODUCT_AREAS) if theme.key == "noise_misc" else theme.product_area
        )
        source = _weighted_choice(
            rng, _merge_weights(BASE_SOURCE_WEIGHTS, theme.source_weights)
        )
        segment = _weighted_choice(
            rng, _merge_weights(BASE_SEGMENT_WEIGHTS, theme.segment_weights)
        )
        sentiment = _record_sentiment(rng, theme)

        records.append(
            {
                "record_id": f"FB-{i:06d}",
                "customer_id": rng.choice(customers[segment]),
                "customer_segment": segment,
                "date": _random_day_in_month(rng, months[month_idx]).isoformat(),
                "source": source,
                "channel": _weighted_choice(rng, CHANNEL_WEIGHTS_BY_SOURCE[source]),
                "product_area": product_area,
                "feedback_text": _fill_template(rng, rng.choice(theme.templates)),
                "sentiment": sentiment,
                **_source_specific_fields(rng, source, sentiment),
            }
        )

    records.sort(key=lambda r: (r["date"], r["record_id"]))

    ground_truth = {
        "seed": seed,
        "anchor_date": ANCHOR_DATE.isoformat(),
        "total_records": n,
        "months": [m.isoformat()[:7] for m in months],
        "themes": [
            {
                "key": t.key,
                "name": t.name,
                "product_area": "various" if t.key == "noise_misc" else t.product_area,
                "sentiment": t.sentiment,
                "trend": t.trend,
                "description": t.description,
                "record_count": theme_counts[t.key],
                "monthly_counts": theme_monthly[t.key],
            }
            for t in THEMES
        ],
    }
    return records, ground_truth


def write_outputs(data_dir: Path, n: int = DEFAULT_RECORD_COUNT, seed: int = SEED) -> dict:
    """Write mock_feedback.csv and ground_truth_themes.json; return ground truth."""
    records, ground_truth = generate_records(n=n, seed=seed)
    data_dir.mkdir(parents=True, exist_ok=True)

    with (data_dir / "mock_feedback.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for rec in records:
            writer.writerow({k: ("" if rec[k] is None else rec[k]) for k in CSV_COLUMNS})

    with (data_dir / "ground_truth_themes.json").open("w") as f:
        json.dump(ground_truth, f, indent=2)

    return ground_truth
