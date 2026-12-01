# Environment setup on a fresh machine

1. Install uv (0.11.31 was used).
2. Fetch the data, read-only, outside the package:
   ```
   git clone --filter=blob:none --no-checkout https://github.com/wmt-conference/wmt24-news-systems
   cd wmt24-news-systems
   git sparse-checkout set humeval txt/documents
   git checkout fabe1f81d65449b3e3f9f8d37da280fa6cf3650a
   ```
   Check the sha256 values listed in `FEASIBILITY.md`. The repository has no license, so keep it outside any public copy of this package. The scripts look for it at `<root>/cache/repos/wmt24-news-systems`, two folders above the package; if it lives elsewhere, set `WMT24_REPO` to its folder (AMENDMENT-1.md).
3. Create the Python environment from the lockfile:
   ```
   cd environment
   uv sync --frozen
   ```
4. Run the tests: `environment/.venv/bin/python -m pytest -q tests`.
5. Baseline replay on the development slice: `environment/.venv/bin/python scripts/baseline_dev.py` (writes `results/baseline-dev.json` once).
