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
        "--legislators-out",
        type=Path,
        default=Path("legislators-support-oppose-count.csv"),
        help="Path for the legislators summary CSV.",
    )
    parser.add_argument(
        "--bills-out",
        type=Path,
        default=Path("bills-with-support.csv"),
        help="Path for the bills summary CSV.",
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
    process_votes(
        data_dir=args.data_dir,
        legislators_out=args.legislators_out,
        bills_out=args.bills_out,
        legislator_filter=set(args.legislator_id) if args.legislator_id else None,
        bill_filter=set(args.bill_id) if args.bill_id else None,
    )


if __name__ == "__main__":
    main()
