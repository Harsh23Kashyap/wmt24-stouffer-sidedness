"""Separate validator for the extension run. Reads only raw outputs, PROTOCOL.md and FEASIBILITY.md;
imports nothing from src/ or scripts/.

Usage: python validate/validate_extension.py [run-1] [--write]
Recomputes every count from the pair-level records in per_lp.json, the primary endpoint and its
cluster bootstrap interval (PROTOCOL.md, Analysis plan), and runs planted corruptions that must fail."""
import copy
import hashlib
import itertools
import json
import os
import re
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))  # <root>/projects/<slug> or packages/<slug>
REPO = os.environ.get("WMT24_REPO", os.path.join(ROOT, "cache", "repos", "wmt24-news-systems"))
ALPHA = 0.05
MARGIN = 0.02
COHORT = ["en-cs", "en-de", "en-hi", "en-is", "en-ja", "en-ru", "en-uk", "en-zh", "ja-zh"]
# Expected system counts from PROTOCOL.md (120 + 171 + 55 + 55 + 78 + 91 + 55 + 78 + 105 pairs).
EXPECTED_PAIRS = {"en-cs": 120, "en-de": 171, "en-hi": 55, "en-is": 55, "en-ja": 78,
                  "en-ru": 91, "en-uk": 55, "en-zh": 78, "ja-zh": 105}
SEED, N_BOOT = 20261201, 2000
CI_TOL = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def bootstrap(flips, pairs):
    # numpy default_rng with the protocol seed; the protocol fixes seed, resamples and percentiles.
    rng = np.random.default_rng(SEED)
    f, p = np.asarray(flips, float), np.asarray(pairs, float)
    idx = rng.integers(0, len(f), size=(N_BOOT, len(f)))
    r = f[idx].sum(1) / p[idx].sum(1)
    return float(np.quantile(r, 0.025)), float(np.quantile(r, 0.975))


def recount_lp(rec):
    pairs = rec["pairs"]
    out = {"n_pairs": len(pairs), "n_discordant_pairs": 0, "n_sig_released": 0, "n_sig_signed": 0,
           "n_flips": 0, "lost": 0, "lost_discordant": 0, "gained": 0, "gained_concordant": 0}
    for p in pairs:
        rel, sig = p["p_released"] < ALPHA, p["p_signed"] < ALPHA
        disc = p["concordance"] == "discordant"
        out["n_discordant_pairs"] += disc
        out["n_sig_released"] += rel
        out["n_sig_signed"] += sig
        out["n_flips"] += rel != sig
        out["lost"] += rel and not sig
        out["lost_discordant"] += rel and not sig and disc
        out["gained"] += sig and not rel
        out["gained_concordant"] += sig and not rel and not disc
    return out


def check(per_lp, summary):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("cohort is the nine protocol pairs", summary["cohort"] == COHORT and list(per_lp) == COHORT,
        f"{list(per_lp)}")
    add("no development pair in cohort", not {"cs-uk", "en-es"} & set(per_lp))
    used = [lp for lp in COHORT if "skipped" not in per_lp[lp]]
    add("used list matches non-skipped pairs", summary["used"] == used, f"{len(used)} of 9 used")
    totals = dict.fromkeys(["n_pairs", "n_flips", "lost", "lost_discordant", "gained"], 0)
    for lp in used:
        rec = per_lp[lp]
        pairs = [tuple(p["pair"]) for p in rec["pairs"]]
        systems = sorted({s for pr in pairs for s in pr})
        add(f"{lp}: pair list is canonical order", pairs == sorted(pairs) and all(a < b for a, b in pairs))
        add(f"{lp}: pairs are exactly all unordered system pairs",
            set(pairs) == set(itertools.combinations(systems, 2)) and len(pairs) == len(set(pairs)),
            f"{len(pairs)} pairs, {len(systems)} systems")
        add(f"{lp}: n_systems identity", rec["n_systems"] == len(systems) and rec["n_pairs"] == len(systems) * (len(systems) - 1) // 2)
        add(f"{lp}: pair count equals protocol table", rec["n_pairs"] == EXPECTED_PAIRS[lp],
            f"{rec['n_pairs']} vs {EXPECTED_PAIRS[lp]}")
        bad = [p["pair"] for p in rec["pairs"]
               if p["sig_released"] != (p["p_released"] < ALPHA) or p["sig_signed"] != (p["p_signed"] < ALPHA)
               or not (0 <= p["p_released"] <= 1 and 0 <= p["p_signed"] <= 1)
               or p["concordance"] not in ("concordant", "discordant")]
        add(f"{lp}: stored significance labels match p at 0.05", not bad, f"{len(bad)} mismatched")
        rc = recount_lp(rec)
        diff = {k: (rec[k], v) for k, v in rc.items() if rec[k] != v}
        add(f"{lp}: all counts recomputed", not diff, json.dumps(diff))
        add(f"{lp}: flips identity lost + gained", rec["n_flips"] == rec["lost"] + rec["gained"])
        add(f"{lp}: cluster counts in range", 1 <= rec["clusters_released"] <= len(systems)
            and 1 <= rec["clusters_signed"] <= len(systems))
        for k in totals:
            totals[k] += rc[k]
    flips = [recount_lp(per_lp[lp])["n_flips"] for lp in used]
    npairs = [len(per_lp[lp]["pairs"]) for lp in used]
    rate = sum(flips) / sum(npairs)
    lo, hi = bootstrap(flips, npairs)
    decision = "supported" if lo > MARGIN else "tie" if hi < MARGIN else "inconclusive"
    lost, lost_d = totals["lost"], totals["lost_discordant"]
    mech = ("inconclusive (fewer than 5 lost pairs)" if lost < 5
            else "consistent" if lost_d / lost >= 0.8 else "not consistent")
    add("total pairs", summary["pairs"] == totals["n_pairs"], f"{totals['n_pairs']}")
    add("total flips", summary["flips"] == totals["n_flips"], f"{totals['n_flips']}")
    add("primary endpoint flip share", abs(summary["flip_rate"] - rate) < 1e-12, f"{rate}")
    add("bootstrap interval", all(abs(a - b) <= CI_TOL for a, b in zip(summary["flip_rate_ci95"], (lo, hi))),
        f"[{lo}, {hi}]")
    add("decision rule", summary["decision"] == decision, decision)
    add("lost and lost discordant", summary["lost"] == lost and summary["lost_discordant"] == lost_d, f"{lost}, {lost_d}")
    add("mechanism rule", summary["mechanism"] == mech, mech)
    add("gained", summary["gained"] == totals["gained"], f"{totals['gained']}")
    add("cluster totals", summary["clusters_released"] == sum(per_lp[lp]["clusters_released"] for lp in used)
        and summary["clusters_signed"] == sum(per_lp[lp]["clusters_signed"] for lp in used),
        f"{summary['clusters_released']} vs {summary['clusters_signed']}")
    add("seed and resamples", summary["seed"] == SEED and summary["n_boot"] == N_BOOT)
    recomputed = {"primary_endpoint": rate, "flips": totals["n_flips"], "pairs": totals["n_pairs"],
                  "ci95": [lo, hi], "decision": decision, "lost": lost, "lost_discordant": lost_d,
                  "mechanism": mech, "gained": totals["gained"]}
    return checks, recomputed


def input_hashes():
    """Raw human-judgement files used by the cohort, against the table in FEASIBILITY.md."""
    table = dict(re.findall(r"\| (\S+)[^|]* \| ([0-9a-f]{64}) \|", open(os.path.join(PKG, "FEASIBILITY.md")).read()))
    results = []
    for rel, want in table.items():
        if "*" in rel or rel.endswith("cs-uk.docs"):
            continue
        path = os.path.join(REPO, rel)
        results.append({"name": f"sha256 {rel}", "ok": os.path.exists(path) and sha256(path) == want, "detail": want[:12]})
    en = [os.path.join(REPO, "txt/documents", f"{lp}.docs") for lp in COHORT if lp.startswith("en-")]
    want = table.get("txt/documents/en-*.docs")
    results.append({"name": "sha256 txt/documents/en-*.docs (8 cohort files)",
                    "ok": all(os.path.exists(p) and sha256(p) == want for p in en), "detail": f"{len(en)} files"})
    return results


def corruptions(per_lp, summary):
    tests = []
    clean_checks, _ = check(per_lp, summary)
    if not all(c["ok"] for c in clean_checks):
        raise SystemExit("clean outputs fail the checks; corruption tests would be meaningless")

    def run(name, mutate):
        pl, sm = copy.deepcopy(per_lp), copy.deepcopy(summary)
        mutate(pl, sm)
        checks, _ = check(pl, sm)
        tests.append({"name": name, "rejected": not all(c["ok"] for c in checks)})

    def reorder(pl, sm):
        ps = pl["en-de"]["pairs"]
        ps[0], ps[1] = ps[1], ps[0]

    def score_change(pl, sm):
        # Push one released p from significant to not significant and relabel it, so labels stay self-consistent.
        p = next(p for p in pl["en-zh"]["pairs"] if p["sig_released"] and p["sig_signed"])
        p["p_released"], p["sig_released"] = 0.2, False

    def score_change_silent(pl, sm):
        p = next(p for p in pl["en-ru"]["pairs"] if p["sig_signed"])
        p["p_signed"] = 0.5

    def membership(pl, sm):
        pl["en-ja"]["pairs"].pop(5)

    def membership_swap_lp(pl, sm):
        pl["en-is"] = copy.deepcopy(pl["en-hi"])

    def label_flip(pl, sm):
        p = next(p for p in pl["en-cs"]["pairs"] if p["sig_released"] != p["sig_signed"])
        p["concordance"] = "concordant"

    def summary_edit(pl, sm):
        sm["flip_rate_ci95"][0] += 1e-6

    def headline_edit(pl, sm):
        sm["flips"] -= 1

    for name, fn in [("reorder two pairs in en-de", reorder),
                     ("score change: one released p in en-zh moved above 0.05 with its label", score_change),
                     ("score change: one signed p in en-ru moved, label untouched", score_change_silent),
                     ("membership change: drop one en-ja pair", membership),
                     ("membership change: en-is records replaced by en-hi", membership_swap_lp),
                     ("label flip: lost pair in en-cs relabelled concordant", label_flip),
                     ("interval lower bound shifted by 1e-6", summary_edit),
                     ("headline flip count lowered by 1", headline_edit)]:
        run(name, fn)
    return tests


def main(run="run-1", write=False):
    per_path = f"results/{run}/per_lp.json"
    sum_path = f"results/{run}/summary.json"
    per_lp = json.load(open(os.path.join(PKG, per_path)))
    summary = json.load(open(os.path.join(PKG, sum_path)))
    checks, recomputed = check(per_lp, summary)
    checks += input_hashes()
    tests = corruptions(per_lp, summary)
    rec = {"validator": "validate/validate_extension.py",
           "label": "separately implemented local validation",
           "inputs": {p: sha256(os.path.join(PKG, p)) for p in (per_path, sum_path, "PROTOCOL.md", "FEASIBILITY.md")},
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
           "not_validated": ["per-domain Wilcoxon p-values and Stouffer combination (not recomputed from raw judgements)",
                             "cluster boundaries (only range and totals checked)",
                             "pooled_vs_released_flips (pooled p-values are not in the raw outputs)"]}
    if write:
        with open(os.path.join(PKG, "results", f"extension-{run}-validation.json"), "x") as f:
            json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "checks": f"{sum(c['ok'] for c in checks)} of {len(checks)}",
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "recomputed": recomputed}, indent=1))
    return rec


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*(args[:1] or ["run-1"]), write="--write" in sys.argv)
