# Legislative Data Challenge

## Overview
Processes the provided legislative CSVs and produces two summaries:
- `legislators-support-oppose-count.csv`: per-legislator Yea/Nay counts.
- `bills-with-support.csv`: per-bill supporter/opposer counts plus primary sponsor name (`Unknown` when not available).

The code is structured for readability and extensibility:
- `quorum_processing/domain.py`: dataclasses and vote-type constants.
- `quorum_processing/io.py`: CSV loaders keyed by IDs.
- `quorum_processing/aggregator.py`: aggregation and row shaping.
- `quorum_processing/process.py`: orchestrates load → tally → write.
- `process_votes.py`: thin CLI wrapper.

## How to run
```bash
# Default input/output dirs (input_data -> output_data)
python3 process_votes.py

# Explicit paths (optional)
python3 process_votes.py --data-dir input_data --out-dir output_data

# View outputs in browser
# (serve locally to avoid browser file restrictions; page auto-loads CSVs from output_data if present)
python3 -m http.server 8000
# then open http://localhost:8000/index.html

# Optional filters
python3 process_votes.py --data-dir input_data \
  --legislators-out output_data/legislators-support-oppose-count.csv \
  --bills-out output_data/bills-with-support.csv \
  --legislator-id 400440 --bill-id 2952375
```

## Tests
Run the suite:
```bash
python3 -m unittest
```

Coverage includes:
- IO edge cases (skipping incomplete rows).
- Aggregation logic, sponsor resolution, and error guards.
- Integration and CLI end-to-end runs on a sample dataset with filters.

## Complexity & Tradeoffs
- Time: O(L + B + V + R) for legislators, bills, votes, and vote_results rows; single pass over vote results dominates. Writes are linear in output size.
- Space: O(L + B + V + distinct_legislators_in_votes + distinct_bills_in_votes) for in-memory dictionaries.
- Chose in-memory dicts for O(1) lookups and simplicity; avoided external deps beyond the standard library.

## Extensibility
- Additional columns or outputs can be added by extending the row builders in `aggregator.py` and wiring new writers in `process.py`.
- Filters already supported via CLI for bill/legislator IDs; further selectors could be added similarly.
