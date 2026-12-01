"""Discriminating-power check on the development slice only. Writes results/dev-power.json once."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))  # <root>/projects/<slug> or packages/<slug>
sys.path.insert(0, os.path.join(PKG, "src"))
import wmtrank  # noqa: E402
from compare import compare_lp  # noqa: E402

REPO = os.environ.get("WMT24_REPO", os.path.join(ROOT, "cache", "repos", "wmt24-news-systems"))
DEV_LPS = ["cs-uk", "en-es"]


def main():
    out_path = os.path.join(PKG, "results", "dev-power.json")
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    df = wmtrank.load_all(os.path.join(REPO, "humeval"), os.path.join(REPO, "txt", "documents"), lps=DEV_LPS)
    per_lp = {lp: compare_lp(df[df["lp"] == lp]) for lp in DEV_LPS}
    with open(out_path, "x") as f:
        json.dump({"label": "authored diagnostic", "slice": "development", "per_lp": per_lp}, f, indent=1)
    print(json.dumps(per_lp, indent=1))


if __name__ == "__main__":
    main()
