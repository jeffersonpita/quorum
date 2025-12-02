from pathlib import Path


def write_sample_dataset(tmpdir: Path) -> None:
    """Write a small, deterministic CSV dataset into the provided directory."""
    (tmpdir / "legislators.csv").write_text("id,name\n1,Leg A\n2,Leg B\n3,Leg C\n")
    (tmpdir / "bills.csv").write_text("id,title,sponsor_id\n10,Bill A,1\n11,Bill B,2\n")
    (tmpdir / "votes.csv").write_text("id,bill_id\n20,10\n21,11\n")
    (tmpdir / "vote_results.csv").write_text(
        "id,legislator_id,vote_id,vote_type\n"
        "1,1,20,1\n"
        "2,2,20,2\n"
        "3,3,21,2\n"
    )
