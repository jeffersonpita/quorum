import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.utils import write_sample_dataset


class E2ETests(unittest.TestCase):
    """End-to-end CLI checks using the sample dataset."""

    def setUp(self) -> None:
        """Create sample dataset for each test."""
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)
        write_sample_dataset(self.tmp_path)

    def tearDown(self) -> None:
        """Clean up temp data."""
        self._tmpdir.cleanup()

    def _run_cli(self, extra_args: list[str]) -> subprocess.CompletedProcess:
        """Run the CLI with the sample dataset and provided extra args."""
        base_args = [
            sys.executable,
            str(Path(__file__).parent.parent / "process_votes.py"),
            "--data-dir",
            str(self.tmp_path),
            "--legislators-out",
            str(self.tmp_path / "legislators.csv"),
            "--bills-out",
            str(self.tmp_path / "bills.csv"),
        ]
        return subprocess.run(
            base_args + extra_args,
            capture_output=True,
            text=True,
            check=True,
        )

    def test_cli_filters_legislators(self) -> None:
        """CLI filter emits only the requested legislator row."""
        result = self._run_cli(["--legislator-id", "1"])
        self.assertEqual(result.returncode, 0)
        with open(self.tmp_path / "legislators.csv") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], "1")

    def test_cli_filters_bills(self) -> None:
        """CLI bill filter emits only the requested bill row."""
        result = self._run_cli(["--bill-id", "11"])
        self.assertEqual(result.returncode, 0)
        with open(self.tmp_path / "bills.csv") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], "11")

    def test_cli_no_filters_outputs_all(self) -> None:
        """CLI without filters emits all rows."""
        result = self._run_cli([])
        self.assertEqual(result.returncode, 0)
        with open(self.tmp_path / "legislators.csv") as f:
            leg_rows = list(csv.DictReader(f))
        with open(self.tmp_path / "bills.csv") as f:
            bill_rows = list(csv.DictReader(f))
        self.assertGreater(len(leg_rows), 1)
        self.assertGreater(len(bill_rows), 1)


if __name__ == "__main__":
    unittest.main()
