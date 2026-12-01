"""Released-output replay on the development slice (cs-uk, en-es). Writes results/baseline-dev.json once."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))  # <root>/projects/<slug> or packages/<slug>
sys.path.insert(0, os.path.join(PKG, "src"))
import wmtrank  # noqa: E402

REPO = os.environ.get("WMT24_REPO", os.path.join(ROOT, "cache", "repos", "wmt24-news-systems"))
DEV_LPS = ["cs-uk", "en-es"]


def main():
    out_path = os.path.join(PKG, "results", "baseline-dev.json")
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    reported = json.load(open(os.path.join(PKG, "scripts", "reported_dev.json")))
    t0 = time.time()
    df = wmtrank.load_all(os.path.join(REPO, "humeval"), os.path.join(REPO, "txt", "documents"), lps=DEV_LPS)
    rows, score_match, rank_match, max_abs = [], 0, 0, 0.0
    for lp in DEV_LPS:
        res = wmtrank.rank_lp(df[df["lp"] == lp], "released")
        ours = {wmtrank.display_name(s): (float(res["order"][s]), res["ranks"][s], res["clusters"][s]) for s in res["order"].index}
        for name, score, rng in reported[lp]:
            o = ours.get(name)
            r = {"lp": lp, "system": name, "reported_score": score, "reported_rank": rng}
            if o is None:
                r["missing"] = True
            else:
                r.update(ours_score=round(o[0], 4), ours_rank=list(o[1]), ours_cluster=o[2])
                diff = abs(round(o[0], 1) - score)
                max_abs = max(max_abs, diff)
                score_match += diff < 1e-9
                rank_match += list(o[1]) == rng
            rows.append(r)
        extra = sorted(set(ours) - {n for n, _, _ in reported[lp]})
        rows.append({"lp": lp, "systems_not_in_table": extra, "n_systems_ours": len(ours)})
    total = sum(len(reported[lp]) for lp in DEV_LPS)
    record = {"label": "released-output replay", "lps": DEV_LPS, "rows": rows,
              "score_match": score_match, "rank_match": rank_match, "total_rows": total,
              "max_abs_score_diff_rounded": max_abs,
              "within_tolerance": score_match >= 25 and max_abs <= 0.1 + 1e-9 and rank_match >= 24,
              "seconds": round(time.time() - t0, 2)}
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({k: v for k, v in record.items() if k != "rows"}))


if __name__ == "__main__":
    main()
