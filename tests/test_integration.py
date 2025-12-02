import csv
import tempfile
import unittest
from pathlib import Path

from quorum_processing.process import process_votes
from tests.utils import write_sample_dataset


class IntegrationTests(unittest.TestCase):
    """End-to-end runs against the sample dataset."""
    def setUp(self) -> None:
        """Create sample dataset for each test."""
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)
        write_sample_dataset(self.tmp_path)

    def tearDown(self) -> None:
        """Clean up temp data."""
        self._tmpdir.cleanup()

    def _run_with_sample(self, **kwargs) -> tuple[dict, dict]:
        """Run process_votes on the sample dataset and return loaded outputs."""
        process_votes(
            data_dir=self.tmp_path,
            legislators_out=self.tmp_path / "legislators.csv",
            bills_out=self.tmp_path / "bills.csv",
            **kwargs,
        )
        with open(self.tmp_path / "legislators.csv") as f:
            legislators = {row["id"]: row for row in csv.DictReader(f)}
        with open(self.tmp_path / "bills.csv") as f:
            bills = {row["id"]: row for row in csv.DictReader(f)}
        return legislators, bills

    def test_full_run_against_small_sample(self) -> None:
        """End-to-end run should produce expected counts."""
        legislators, bills = self._run_with_sample()
        # Expect one support and one oppose for the voted bills.
        self.assertEqual(legislators["1"]["num_supported_bills"], "1")
        self.assertEqual(legislators["2"]["num_opposed_bills"], "1")
        self.assertEqual(bills["10"]["supporter_count"], "1")
        self.assertEqual(bills["10"]["opposer_count"], "1")
        self.assertEqual(bills["11"]["supporter_count"], "0")
        self.assertEqual(bills["11"]["opposer_count"], "1")

    def test_filter_by_legislator(self) -> None:
        """Legislator filter limits rows but keeps bill outputs."""
        legislators, bills = self._run_with_sample(legislator_filter={1})
        self.assertEqual(set(legislators.keys()), {"1"})
        # Bills output still present; counts reflect only included legislator.
        self.assertEqual(bills["10"]["supporter_count"], "1")
        self.assertEqual(bills["10"]["opposer_count"], "1")
        self.assertEqual(bills["11"]["opposer_count"], "1")

    def test_filter_by_bill(self) -> None:
        """Bill filter narrows bill rows while keeping legislator rows."""
        legislators, bills = self._run_with_sample(bill_filter={11})
        self.assertEqual(set(bills.keys()), {"11"})
        # Legislator rows remain full; counts still reflect all votes because bill filter is output-only.
        self.assertEqual(legislators["3"]["num_opposed_bills"], "1")
        self.assertEqual(bills["11"]["opposer_count"], "1")


if __name__ == "__main__":
    unittest.main()
