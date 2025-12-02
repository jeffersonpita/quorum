import csv
from pathlib import Path
from typing import Dict, List

from .domain import Bill, Legislator, VoteResult


def read_legislators(path: Path) -> Dict[int, Legislator]:
    """Load legislators keyed by id from CSV."""
    legislators: Dict[int, Legislator] = {}
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            if not row.get("id") or not row.get("name"):
                continue
            legislators[int(row["id"])] = Legislator(id=int(row["id"]), name=row["name"])
    return legislators


def read_bills(path: Path) -> Dict[int, Bill]:
    """Load bills keyed by id from CSV."""
    bills: Dict[int, Bill] = {}
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            if not row.get("id") or not row.get("title"):
                continue
            sponsor_id = int(row["sponsor_id"]) if row.get("sponsor_id") else None
            bills[int(row["id"])] = Bill(
                id=int(row["id"]),
                title=row["title"],
                sponsor_id=sponsor_id,
            )
    return bills


def read_votes(path: Path) -> Dict[int, int]:
    """Load vote_id -> bill_id mapping from CSV."""
    votes: Dict[int, int] = {}
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            if not row.get("id") or not row.get("bill_id"):
                continue
            votes[int(row["id"])] = int(row["bill_id"])
    return votes


def read_vote_results(path: Path) -> List[VoteResult]:
    """Load individual vote results from CSV."""
    results: List[VoteResult] = []
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            if not row.get("legislator_id") or not row.get("vote_id") or not row.get("vote_type"):
                continue
            results.append(
                VoteResult(
                    legislator_id=int(row["legislator_id"]),
                    vote_id=int(row["vote_id"]),
                    vote_type=int(row["vote_type"]),
                )
            )
    return results
