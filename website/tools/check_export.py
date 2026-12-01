"""Check one exported pair file against data.json, claims.json and results/run-1/per_lp.json. Exit 0 only if every field matches."""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)


def main(path):
    exp = json.load(open(path))
    problems = []
    data_path = os.path.join(SITE, "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(SITE, "public", "data.json")
    data = json.load(open(data_path))
    for k in ("schema", "package_version", "data_sha256"):
        if exp.get(k) != data.get(k):
            problems.append(f"{k} does not match data.json")
    per_lp_file = os.path.join(PKG, "results", "run-1", "per_lp.json")
    if exp.get("per_lp_sha256") != hashlib.sha256(open(per_lp_file, "rb").read()).hexdigest():
        problems.append("per_lp_sha256 does not match results/run-1/per_lp.json")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or not in claims.json")
    per_lp = json.load(open(per_lp_file))
    rec = next((p for p in per_lp.get(exp.get("lp"), {}).get("pairs", []) if p["pair"] == exp.get("pair")), None)
    if rec is None:
        problems.append("pair not found in results/run-1/per_lp.json")
    else:
        for f in ("p_released", "p_signed", "sig_released", "sig_signed", "concordance", "n_domains"):
            if rec[f] != exp.get(f):
                problems.append(f"{f} differs from the run")
        if exp.get("changes") != (rec["sig_released"] != rec["sig_signed"]):
            problems.append("changes flag is wrong")
    alpha = exp.get("alpha")
    if alpha != 0.05 or exp.get("sig_released") != (exp.get("p_released", 1) < alpha) or exp.get("sig_signed") != (exp.get("p_signed", 1) < alpha):
        problems.append("decision labels do not follow p < 0.05")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
