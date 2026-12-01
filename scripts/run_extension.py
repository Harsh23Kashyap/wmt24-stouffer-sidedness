"""Sealed extension run on the held-out evaluation cohort (PROTOCOL.md). Refuses to run if the seal is
broken and refuses to overwrite an existing run directory."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))  # <root>/projects/<slug> or packages/<slug>
TOOLKIT = os.path.join(ROOT, "toolkit")
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
import wmtrank  # noqa: E402
from compare import compare_lp  # noqa: E402
from prt import integrity  # noqa: E402

REPO = os.environ.get("WMT24_REPO", os.path.join(ROOT, "cache", "repos", "wmt24-news-systems"))
DEV_LPS = {"cs-uk", "en-es"}
COHORT = ["en-cs", "en-de", "en-hi", "en-is", "en-ja", "en-ru", "en-uk", "en-zh", "ja-zh"]
SEED = 20261201
N_BOOT = 2000
TIE_MARGIN = 0.02


def cluster_bootstrap(flips, pairs, seed=SEED, n_boot=N_BOOT):
    """Resample language pairs with replacement; the language pair is the independent unit."""
    rng = np.random.default_rng(seed)
    flips, pairs = np.asarray(flips, float), np.asarray(pairs, float)
    idx = rng.integers(0, len(flips), size=(n_boot, len(flips)))
    rates = flips[idx].sum(axis=1) / pairs[idx].sum(axis=1)
    return float(np.quantile(rates, 0.025)), float(np.quantile(rates, 0.975))


def decide(rate_lo, rate_hi, margin=TIE_MARGIN):
    if rate_lo > margin:
        return "supported"
    if rate_hi < margin:
        return "tie"
    return "inconclusive"


def mechanism(lost, lost_discordant):
    if lost < 5:
        return "inconclusive (fewer than 5 lost pairs)"
    return "consistent" if lost_discordant / lost >= 0.8 else "not consistent"


def main(run_name="run-1"):
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    assert not DEV_LPS & set(COHORT)
    run_dir = os.path.join(PKG, "results", run_name)
    os.makedirs(run_dir)  # raises if the run directory exists
    progress = os.path.join(run_dir, "progress.jsonl")
    t0 = time.time()
    df = wmtrank.load_all(os.path.join(REPO, "humeval"), os.path.join(REPO, "txt", "documents"), lps=COHORT)
    per_lp, pooled = {}, {}
    for lp in COHORT:
        df_lp = df[df["lp"] == lp]
        if not wmtrank.enough_annotations(df_lp):
            per_lp[lp] = {"skipped": "under 100 annotations per system"}
            continue
        per_lp[lp] = compare_lp(df_lp)
        rel = {k: v["sig_released"] for k, v in ((tuple(p["pair"]), p) for p in per_lp[lp]["pairs"])}
        pool = wmtrank.pair_stats(df_lp, "pooled")
        pooled[lp] = sum(rel[k] != (pool[k]["p"] < wmtrank.ALPHA) for k in rel)
        integrity.append_progress(progress, {"lp": lp, "n_flips": per_lp[lp]["n_flips"], "t": round(time.time() - t0, 1)})
    used = [lp for lp in COHORT if "skipped" not in per_lp[lp]]
    flips = [per_lp[lp]["n_flips"] for lp in used]
    pairs = [per_lp[lp]["n_pairs"] for lp in used]
    lost = sum(per_lp[lp]["lost"] for lp in used)
    lost_disc = sum(per_lp[lp]["lost_discordant"] for lp in used)
    lo, hi = cluster_bootstrap(flips, pairs)
    summary = {
        "label": "actual local execution", "cohort": COHORT, "used": used,
        "pairs": int(sum(pairs)), "flips": int(sum(flips)), "flip_rate": sum(flips) / sum(pairs),
        "flip_rate_ci95": [lo, hi], "decision": decide(lo, hi),
        "lost": lost, "lost_discordant": lost_disc, "mechanism": mechanism(lost, lost_disc),
        "gained": sum(per_lp[lp]["gained"] for lp in used),
        "clusters_released": sum(per_lp[lp]["clusters_released"] for lp in used),
        "clusters_signed": sum(per_lp[lp]["clusters_signed"] for lp in used),
        "pooled_vs_released_flips": int(sum(pooled.values())),
        "seed": SEED, "n_boot": N_BOOT, "seconds": round(time.time() - t0, 1),
    }
    with integrity.open_new(os.path.join(run_dir, "per_lp.json")) as f:
        json.dump(per_lp, f, indent=1)
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:2])
