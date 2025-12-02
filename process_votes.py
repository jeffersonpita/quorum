#!/usr/bin/env python3
from pathlib import Path
import argparse

from quorum_processing.process import process_votes


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Summarize legislative voting data.",
        add_help=False,
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--data-dir", type=Path, default=Path("."), help="Directory containing the input CSVs.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("output_data"),
        help="Directory for output CSVs (used when per-file outputs are not provided).",
    )
    parser.add_argument(
        "-h",
        "--help",
        action="help",
        help="Show this help message and exit.",
    )
    parser.add_argument(
        "--legislator-id",
        action="append",
        type=int,
        default=None,
        help="Filter output to these legislator IDs (can be repeated).",
    )
    parser.add_argument(
        "--bill-id",
        action="append",
        type=int,
        default=None,
        help="Filter output to these bill IDs (can be repeated).",
    )
    return parser.parse_args()


def main() -> None:
    """CLI entrypoint."""
    args = parse_args()
    data_dir = args.data_dir
    # If no data-dir specified and default ".", fall back to input_data/ when present.
    if args.data_dir == Path("."):
        candidate = Path("input_data")
        if candidate.exists():
            data_dir = candidate
    legislators_out = args.out_dir / "legislators-support-oppose-count.csv"
    bills_out = args.out_dir / "bills-with-support.csv"
    process_votes(
        data_dir=data_dir,
        legislators_out=legislators_out,
        bills_out=bills_out,
        legislator_filter=set(args.legislator_id) if args.legislator_id else None,
        bill_filter=set(args.bill_id) if args.bill_id else None,
    )


if __name__ == "__main__":
    main()
