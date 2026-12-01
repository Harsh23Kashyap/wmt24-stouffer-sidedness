"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
LP_FIELDS = ("n_systems", "n_pairs", "n_flips", "lost", "gained", "clusters_released", "clusters_signed")
PAIR_FIELDS = ("pair", "p_released", "p_signed", "sig_released", "sig_signed", "concordance", "n_domains")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    per_lp = json.load(open(os.path.join(PKG, "results", "run-1", "per_lp.json")))
    data["per_lp_sha256"] = sha256(os.path.join(PKG, "results", "run-1", "per_lp.json"))
    data["alpha"] = 0.05
    data["lps"] = [{"lp": lp, **{k: rec[k] for k in LP_FIELDS}, "pairs": [{k: p[k] for k in PAIR_FIELDS} for p in rec["pairs"]]}
                   for lp, rec in per_lp.items()]
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
