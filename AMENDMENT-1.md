# Amendment 1: relative paths in the run code

Date: 2026-12-01. Stage 19 correction, made after the audit (AUDIT.md) and the final verification found absolute home-folder paths in 5 of the release scripts (public-release privacy scan, 5 findings).

## What changed

Path lookups only. No method, seed, cohort, endpoint, margin, threshold or analysis step changed.

- scripts/run_extension.py lines 11 to 12 and 19 (sealed): the toolkit path is now `<root>/toolkit` and the default data path is `<root>/cache/repos/wmt24-news-systems`, where `<root>` is two folders above the package folder, computed from the file's own location. An optional environment variable `WMT24_REPO` overrides the data path.
- tests/test_wmtrank.py line 11 (sealed): the toolkit path is computed the same way.
- scripts/baseline_dev.py, scripts/dev_power.py and validate/validate_extension.py (not sealed): the same `REPO` lookup as run_extension.py.
- With the layout `<root>/projects/study-024` and `<root>/toolkit` and `<root>/cache` beside it, both paths resolve to the same folders as the old absolute paths. In the batch ZIP (`packages/study-024`) the toolkit resolves to `../../toolkit`, the path the Codex steps already use.

## What was kept

- The 5 original files and the original seal are kept byte for byte in private/amendment-1/original/ (private because they hold the home-folder path). The original seal is also kept as results/freeze-pre-amendment-1.json.
- results/run-1, results/run-2, results/extension-run.json, results/extension-run-1-validation.json, results/rerun.json, results/baseline-dev.json and results/dev-power.json are first outputs and are not edited. They were produced by the original code.

## New seal and checks

- results/freeze.json is a new seal (label `amendment-1`) over the same 7 files as before plus this file. PROTOCOL.md, src/wmtrank.py, src/compare.py, environment/uv.lock and environment/pyproject.toml keep their original hashes.
- A new run directory results/amendment-1 is produced by the amended scripts/run_extension.py under prt heavy, checked by validate/validate_extension.py, and its per_lp.json sha256 is compared with results/run-1/per_lp.json. Outcome: results/amendment-1-check.json.
- If they do not match, the non-match is reported and run-1 stays the result of record.
- Not rerun with the amended code: baseline_dev.py and dev_power.py. Their only change is the `REPO` line, and both refuse to overwrite their first outputs.
