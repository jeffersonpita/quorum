# Writeup

1. **Time complexity and tradeoffs**
   - The pipeline is O(L + B + V + R) where L, B, V, R are counts of legislators, bills, votes, and vote_results. The dominant cost is the single pass over vote_results. Writes are linear in output size.
   - Tradeoffs: used in-memory dictionaries for O(1) lookups and simplicity; avoided external dependencies and databases; kept everything in the standard library for portability.

2. **Future columns (e.g., Bill Voted On Date, Co-Sponsors)**
   - Extend row builders in `quorum_processing/aggregator.py` to include new fields once loaded.
   - If additional inputs are needed (e.g., vote dates, co-sponsor lists), add loaders in `quorum_processing/io.py` and pass the data into the existing aggregation step.

3. **Alternative inputs (lists instead of CSVs)**
   - Accept lists as another input source, normalize them into the same in-memory structures (dicts keyed by ID), then reuse the existing aggregation/row-builder logic.
   - Alternatively, expose functions that accept pre-built mappings so callers can supply data from any source before writing CSVs.

4. **Time spent**
   - Roughly 1 hour initially, plus incremental time for refactors/tests; total ~1.5–2 hours.
