import csv
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

from .domain import Bill, Legislator, VoteResult, SUPPORTED_VOTE, OPPOSED_VOTE


def aggregate_vote_counts(
    vote_results: Iterable[VoteResult],
    vote_to_bill: Dict[int, int],
) -> Tuple[Dict[int, Dict[str, int]], Dict[int, Dict[str, int]]]:
    """Aggregate support/oppose counts per legislator and per bill."""
    legislator_counts: Dict[int, Dict[str, int]] = defaultdict(lambda: {"support": 0, "oppose": 0})
    bill_counts: Dict[int, Dict[str, int]] = defaultdict(lambda: {"support": 0, "oppose": 0})

    for result in vote_results:
        if result.vote_id not in vote_to_bill:
            raise ValueError(f"vote_id {result.vote_id} not found in votes mapping")
        bill_id = vote_to_bill[result.vote_id]
        if result.vote_type == SUPPORTED_VOTE:
            legislator_counts[result.legislator_id]["support"] += 1
            bill_counts[bill_id]["support"] += 1
        elif result.vote_type == OPPOSED_VOTE:
            legislator_counts[result.legislator_id]["oppose"] += 1
            bill_counts[bill_id]["oppose"] += 1
        else:
            raise ValueError(f"Unexpected vote_type {result.vote_type} for vote_id {result.vote_id}")

    return legislator_counts, bill_counts


def build_legislator_rows(
    legislators: Dict[int, Legislator],
    legislator_counts: Dict[int, Dict[str, int]],
    allowed_ids: set[int] | None = None,
) -> List[Dict[str, object]]:
    """Shape legislator rows for CSV output, optionally filtering by ID."""
    rows: List[Dict[str, object]] = []
    for legislator_id, legislator in sorted(legislators.items()):
        if allowed_ids is not None and legislator_id not in allowed_ids:
            continue
        counts = legislator_counts.get(legislator_id, {"support": 0, "oppose": 0})
        rows.append(
            {
                "id": legislator_id,
                "name": legislator.name,
                "num_supported_bills": counts["support"],
                "num_opposed_bills": counts["oppose"],
            }
        )
    return rows


def build_bill_rows(
    bills: Dict[int, Bill],
    bill_counts: Dict[int, Dict[str, int]],
    legislators: Dict[int, Legislator],
    allowed_ids: set[int] | None = None,
) -> List[Dict[str, object]]:
    """Shape bill rows for CSV output, optionally filtering by ID."""
    rows: List[Dict[str, object]] = []
    for bill_id, bill in sorted(bills.items()):
        if allowed_ids is not None and bill_id not in allowed_ids:
            continue
        counts = bill_counts.get(bill_id, {"support": 0, "oppose": 0})
        sponsor_name = legislators.get(bill.sponsor_id, Legislator(0, "Unknown")).name if bill.sponsor_id else "Unknown"
        rows.append(
            {
                "id": bill_id,
                "title": bill.title,
                "supporter_count": counts["support"],
                "opposer_count": counts["oppose"],
                "primary_sponsor": sponsor_name,
            }
        )
    return rows


def write_csv(path: Path, fieldnames: List[str], rows: Iterable[Dict[str, object]]) -> None:
    """Write rows to CSV with the provided header."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
