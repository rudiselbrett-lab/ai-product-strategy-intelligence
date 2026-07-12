"""Tests for the mock data generator.

The generator is the foundation of the whole platform's evaluation story:
it must be deterministic, realistic, and its planted signal must actually
exist in the output at the designed volumes and trends.
"""

from collections import Counter
from datetime import date

import pytest

from app.core.domain import (
    CHANNELS,
    PRODUCT_AREAS,
    SEGMENTS,
    SENTIMENTS,
    SEVERITIES,
    SOURCES,
)
from app.datagen.catalog import THEMES
from app.datagen.generator import ANCHOR_DATE, CSV_COLUMNS, generate_records


@pytest.fixture(scope="module")
def dataset():
    return generate_records(n=1200, seed=42)


@pytest.fixture(scope="module")
def records(dataset):
    return dataset[0]


@pytest.fixture(scope="module")
def ground_truth(dataset):
    return dataset[1]


def test_generates_requested_volume(records):
    assert len(records) == 1200


def test_deterministic_output():
    first, _ = generate_records(n=200, seed=42)
    second, _ = generate_records(n=200, seed=42)
    assert first == second


def test_different_seed_differs():
    a, _ = generate_records(n=200, seed=42)
    b, _ = generate_records(n=200, seed=7)
    assert a != b


def test_all_fields_present_and_valid(records):
    ids = set()
    for r in records:
        assert set(r) == set(CSV_COLUMNS)
        assert r["record_id"] not in ids
        ids.add(r["record_id"])
        assert r["customer_id"].startswith("CUST-")
        assert r["customer_segment"] in SEGMENTS
        assert r["source"] in SOURCES
        assert r["channel"] in CHANNELS
        assert r["product_area"] in PRODUCT_AREAS
        assert r["sentiment"] in SENTIMENTS
        assert len(r["feedback_text"]) > 20
        assert "{" not in r["feedback_text"], "unfilled template slot"


def test_dates_within_trailing_year(records):
    dates = [date.fromisoformat(r["date"]) for r in records]
    assert max(dates) <= ANCHOR_DATE
    assert (ANCHOR_DATE - min(dates)).days <= 366


def test_source_specific_fields(records):
    for r in records:
        if r["source"] == "support_ticket":
            assert r["severity"] in SEVERITIES
        else:
            assert r["severity"] is None
        if r["source"] == "app_review":
            assert 1 <= r["star_rating"] <= 5
        else:
            assert r["star_rating"] is None
        if r["source"] == "survey_response":
            assert 0 <= r["nps_score"] <= 10
        else:
            assert r["nps_score"] is None


def test_star_ratings_track_sentiment(records):
    for r in records:
        if r["star_rating"] is None:
            continue
        if r["sentiment"] == "negative":
            assert r["star_rating"] <= 2
        elif r["sentiment"] == "positive":
            assert r["star_rating"] >= 4


def test_every_product_area_and_source_represented(records):
    assert set(Counter(r["product_area"] for r in records)) == set(PRODUCT_AREAS)
    assert set(Counter(r["source"] for r in records)) == set(SOURCES)


def test_ground_truth_counts_sum_to_total(ground_truth):
    assert sum(t["record_count"] for t in ground_truth["themes"]) == 1200


def test_dominant_theme_is_payment_transparency(ground_truth):
    top = max(ground_truth["themes"], key=lambda t: t["record_count"])
    assert top["key"] == "payment_transparency"
    # The PRD example cites ~143 mentions; the design target is 100+.
    assert top["record_count"] >= 100


def test_rising_themes_actually_rise(ground_truth):
    """Planted 'emerging trend' themes must have real signal in the data:
    the final quarter must clearly outweigh the average earlier quarter."""
    rising = [t for t in ground_truth["themes"] if t["trend"] == "rising"]
    assert rising, "catalog must plant at least one rising theme"
    for t in rising:
        monthly = t["monthly_counts"]
        last_q = sum(monthly[9:])
        earlier_q_avg = sum(monthly[:9]) / 3
        assert last_q > earlier_q_avg * 2, f"{t['key']} does not rise: {monthly}"


def test_positive_and_neutral_signal_exists(ground_truth):
    """The dataset must not be all pain — the engine has to prove it doesn't
    only report negatives."""
    sentiments = {t["sentiment"] for t in ground_truth["themes"]}
    assert {"negative", "neutral", "positive"} <= sentiments


def test_catalog_covers_all_product_areas():
    themed_areas = {t.product_area for t in THEMES if t.key != "noise_misc"}
    assert themed_areas == set(PRODUCT_AREAS)
