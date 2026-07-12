#!/usr/bin/env python3
"""Regenerate data/mock_feedback.csv and data/ground_truth_themes.json.

Deterministic: the same seed always produces the same dataset.

Usage (from backend/):
    python scripts/generate_mock_data.py [--records N] [--seed S]
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.datagen.generator import DEFAULT_RECORD_COUNT, SEED, write_outputs  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", type=int, default=DEFAULT_RECORD_COUNT)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    data_dir = REPO_ROOT / "data"
    ground_truth = write_outputs(data_dir, n=args.records, seed=args.seed)

    print(f"Wrote {args.records} records to {data_dir / 'mock_feedback.csv'}")
    print(f"Ground truth: {data_dir / 'ground_truth_themes.json'}\n")
    print(f"{'theme':<38} {'area':<18} {'sent':<9} {'trend':<10} count")
    for t in sorted(ground_truth["themes"], key=lambda x: -x["record_count"]):
        print(
            f"{t['name'][:37]:<38} {t['product_area']:<18} "
            f"{t['sentiment']:<9} {t['trend']:<10} {t['record_count']}"
        )


if __name__ == "__main__":
    main()
