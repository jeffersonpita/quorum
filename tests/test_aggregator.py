import tempfile
import unittest
from pathlib import Path

from quorum_processing.aggregator import (
    aggregate_vote_counts,
    build_bill_rows,
    build_legislator_rows,
)
from quorum_processing.io import read_bills, read_legislators, read_vote_results, read_votes
from tests.utils import write_sample_dataset


class AggregatorTests(unittest.TestCase):
    """Aggregator-level behaviors using the shared sample dataset."""
    def setUp(self) -> None:
        """Create a temp dataset for each test."""
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)
        write_sample_dataset(self.tmp_path)
        self.legislators = read_legislators(self.tmp_path / "legislators.csv")
        self.bills = read_bills(self.tmp_path / "bills.csv")
        vote_to_bill = read_votes(self.tmp_path / "votes.csv")
        vote_results = read_vote_results(self.tmp_path / "vote_results.csv")
        self.legislator_counts, self.bill_counts = aggregate_vote_counts(vote_results, vote_to_bill)

    def tearDown(self) -> None:
        """Clean up temp data."""
        self._tmpdir.cleanup()

    def test_tally_counts_and_filters(self) -> None:
        """Counts aggregate correctly and can be filtered by ID."""
        rows = build_legislator_rows(self.legislators, self.legislator_counts, allowed_ids={1, 2})
        self.assertEqual(len(rows), 2)
        by_id = {r["id"]: r for r in rows}
        self.assertEqual(by_id[1]["num_supported_bills"], 1)
        self.assertEqual(by_id[2]["num_opposed_bills"], 1)

        bill_rows = build_bill_rows(self.bills, self.bill_counts, self.legislators, allowed_ids={10})
        self.assertEqual(len(bill_rows), 1)
        self.assertEqual(bill_rows[0]["supporter_count"], 1)
        self.assertEqual(bill_rows[0]["opposer_count"], 1)

    def test_bill_rows_include_sponsor_names(self) -> None:
        """Sponsor names resolve from the legislators table."""
        rows = build_bill_rows(self.bills, self.bill_counts, self.legislators)
        by_id = {r["id"]: r for r in rows}
        self.assertEqual(by_id[10]["primary_sponsor"], "Leg A")
        self.assertEqual(by_id[11]["primary_sponsor"], "Leg B")

    def test_invalid_vote_type_raises(self) -> None:
        """Guard against unexpected vote_type values."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            (tmp_path / "legislators.csv").write_text("id,name\n1,Leg A\n")
            (tmp_path / "bills.csv").write_text("id,title,sponsor_id\n10,Bill A,1\n")
            (tmp_path / "votes.csv").write_text("id,bill_id\n20,10\n")
            (tmp_path / "vote_results.csv").write_text("id,legislator_id,vote_id,vote_type\n1,1,20,3\n")

            vote_to_bill = read_votes(tmp_path / "votes.csv")
            vote_results = read_vote_results(tmp_path / "vote_results.csv")
            with self.assertRaises(ValueError):
                aggregate_vote_counts(vote_results, vote_to_bill)

    def test_missing_vote_mapping_raises(self) -> None:
        """Guard against vote_results referencing nonexistent votes."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            (tmp_path / "legislators.csv").write_text("id,name\n1,Leg A\n")
            (tmp_path / "bills.csv").write_text("id,title,sponsor_id\n10,Bill A,1\n")
            (tmp_path / "votes.csv").write_text("id,bill_id\n20,10\n")
            (tmp_path / "vote_results.csv").write_text("id,legislator_id,vote_id,vote_type\n1,1,21,1\n")

            vote_to_bill = read_votes(tmp_path / "votes.csv")
            vote_results = read_vote_results(tmp_path / "vote_results.csv")
            with self.assertRaises(ValueError):
                aggregate_vote_counts(vote_results, vote_to_bill)

    def test_empty_inputs_return_zero_rows(self) -> None:
        """Empty CSVs produce only headers in outputs."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            (tmp_path / "legislators.csv").write_text("id,name\n")
            (tmp_path / "bills.csv").write_text("id,title,sponsor_id\n")
            (tmp_path / "votes.csv").write_text("id,bill_id\n")
            (tmp_path / "vote_results.csv").write_text("id,legislator_id,vote_id,vote_type\n")

            legislators = read_legislators(tmp_path / "legislators.csv")
            bills = read_bills(tmp_path / "bills.csv")
            vote_to_bill = read_votes(tmp_path / "votes.csv")
            vote_results = read_vote_results(tmp_path / "vote_results.csv")

            legislator_counts, bill_counts = aggregate_vote_counts(vote_results, vote_to_bill)

            self.assertEqual(build_legislator_rows(legislators, legislator_counts), [])
            self.assertEqual(build_bill_rows(bills, bill_counts, legislators), [])


if __name__ == "__main__":
    unittest.main()
