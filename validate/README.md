# validate

`validate_extension.py [run-name]`: an independent check of a cohort run. It imports nothing from `src/` or `scripts/`. From the raw outputs in `results/<run-name>/` it recomputes every per-pair count, the flip share, the bootstrap interval, the decision and the mechanism result, checks the data file hashes, and confirms that planted corruptions are rejected. Pass `--write` to write `results/<run-name>-validation.json`.

Run: `environment/.venv/bin/python validate/validate_extension.py run-1` from the package folder. It needs the WMT24 data at `<root>/cache/repos/wmt24-news-systems` (two folders above the package) or at `WMT24_REPO` for the hash checks.
