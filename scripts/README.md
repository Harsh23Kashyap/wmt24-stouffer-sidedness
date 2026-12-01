# scripts

Run from the package folder with the locked environment (`environment/.venv/bin/python`).

- `baseline_dev.py`: replays the released step on the development slice (cs-uk, en-es) and compares it with `reported_dev.json`, the Section 7.4 values. Writes `results/baseline-dev.json` once.
- `dev_power.py`: the power check on the development slice. Writes `results/dev-power.json`.
- `run_extension.py <run-name>`: the sealed cohort run. Writes `results/<run-name>/summary.json`, `per_lp.json` and `progress.jsonl`. Use a new run name; existing runs are kept.

Each script reads the WMT24 data from `<root>/cache/repos/wmt24-news-systems` (two folders above the package) or from `WMT24_REPO` if set (see `environment/README.md` and AMENDMENT-1.md).
