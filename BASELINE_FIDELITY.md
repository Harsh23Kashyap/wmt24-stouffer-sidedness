# Baseline fidelity

Written 2026-12-01 before the baseline ran. The Verdict section is filled after the run.

## Reported

Kocmi et al. 2024, Section 7.4, page 15: the official human ranking tables. For each system the paper prints the macro-averaged human score (one decimal) and a rank range. The development slice is two ESA language pairs, Czech to Ukrainian (12 systems) and English to Spanish (14 systems), 26 rows in total. The printed values are copied into `scripts/reported_dev.json`.

The authors release the human judgements and the scripts that produced these tables, not the tables as machine-readable output. The baseline is therefore a released-output replay: our reimplementation reads the released judgements and must print the same numbers. No model runs and nothing is retrained.

## Ours

- Code: `src/wmtrank.py`, a reimplementation written from the paper's Section 7.1 and a reading of the released scripts (no license, so nothing is copied). Inputs: the four ESA waves and two MQM files from `humeval/`, and the `txt/documents/*.docs` files for domain labels, at commit fabe1f81d65449b3e3f9f8d37da280fa6cf3650a.
- Known setting differences: scipy 1.15.3 (the authors' scipy version is not stated); ties in the macro score are ordered by a stable sort, the released script uses the pandas default sort; annotation end times are compared as numbers, the released script compares them as strings. Any of these could move a row by one position when scores tie.
- Combination mode: "released" (two-sided per-domain p-values in a one-sided Stouffer formula), the setting that produced the paper's tables.

## Tolerance

Stated before running:
- Human score: our score rounded to one decimal equals the printed value for at least 25 of 26 rows, and no row differs by more than 0.1.
- Rank range: identical for at least 24 of 26 rows.
- Passing both counts as within tolerance. Anything worse is a discrepancy, and the extension does not run until it is explained.

## Verdict

Within tolerance (`released-output replay`, results/baseline-dev.json).

- Human score: 26 of 26 rows equal the printed one-decimal value; largest rounded difference 0.0.
- Rank range: 26 of 26 rows identical.
- Attempt 1 failed before any score was computed: the ESA segment-to-domain offset was wrong by one and the document-id check stopped the run (3,036 mismatched cs-uk rows). Log and receipt kept: `results/logs/baseline-dev.log`, `results/receipts/baseline-dev.json.gz`. Attempt 2, with offset 0, is the result above: `results/logs/baseline-dev-attempt2.log`, `results/receipts/baseline-dev-attempt2.json.gz`, 12.2 s.
- Not checked: cluster boundaries against the paper. The PDF text layout does not show cluster rules reliably, so only scores and rank ranges were compared.
