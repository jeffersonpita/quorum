from pathlib import Path
from typing import Optional, Set

from .aggregator import (
    aggregate_vote_counts,
    build_bill_rows,
    build_legislator_rows,
    write_csv,
)
from .io import read_bills, read_legislators, read_vote_results, read_votes


def process_votes(
    data_dir: Path,
    legislators_out: Path,
    bills_out: Path,
    legislator_filter: Optional[Set[int]] = None,
    bill_filter: Optional[Set[int]] = None,
) -> None:
    """End-to-end orchestration: load data, tally, and write output CSVs."""
    legislators = read_legislators(data_dir / "legislators.csv")
    bills = read_bills(data_dir / "bills.csv")
    vote_to_bill = read_votes(data_dir / "votes.csv")
    vote_results = read_vote_results(data_dir / "vote_results.csv")

    legislator_counts, bill_counts = aggregate_vote_counts(vote_results, vote_to_bill)

    legislator_rows = build_legislator_rows(legislators, legislator_counts, legislator_filter)
    bill_rows = build_bill_rows(bills, bill_counts, legislators, bill_filter)

    write_csv(
        legislators_out,
        ["id", "name", "num_supported_bills", "num_opposed_bills"],
        legislator_rows,
    )
    write_csv(
        bills_out,
        ["id", "title", "supporter_count", "opposer_count", "primary_sponsor"],
        bill_rows,
    )
