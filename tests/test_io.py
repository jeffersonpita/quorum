import tempfile
import unittest
from pathlib import Path

from quorum_processing.io import read_bills, read_legislators, read_vote_results, read_votes


class IOTests(unittest.TestCase):
    """CSV loaders should skip incomplete rows and return parsed objects."""
    def test_legislators_skip_incomplete_rows(self) -> None:
        """Blank rows are ignored for legislators."""
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "legislators.csv"
            path.write_text("id,name\n1,Leg A\n,\n")
            legislators = read_legislators(path)
            self.assertEqual(len(legislators), 1)
            self.assertEqual(legislators[1].name, "Leg A")

    def test_bills_skip_incomplete_rows(self) -> None:
        """Blank rows are ignored for bills."""
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "bills.csv"
            path.write_text("id,title,sponsor_id\n10,Bill A,1\n,,\n")
            bills = read_bills(path)
            self.assertEqual(len(bills), 1)
            self.assertEqual(bills[10].title, "Bill A")
            self.assertEqual(bills[10].sponsor_id, 1)

    def test_votes_skip_incomplete_rows(self) -> None:
        """Blank rows are ignored for votes mapping."""
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "votes.csv"
            path.write_text("id,bill_id\n20,10\n21,\n")
            votes = read_votes(path)
            self.assertEqual(votes, {20: 10})

    def test_vote_results_skip_incomplete_rows(self) -> None:
        """Blank rows are ignored for vote results."""
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "vote_results.csv"
            path.write_text(
                "id,legislator_id,vote_id,vote_type\n1,1,20,1\n2,,,2\n3,2,21,2\n"
            )
            results = read_vote_results(path)
            self.assertEqual(len(results), 2)
            self.assertEqual(results[0].vote_type, 1)
            self.assertEqual(results[1].vote_type, 2)


if __name__ == "__main__":
    unittest.main()
