"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    per_lp = json.load(open(os.path.join(PKG, "results", "run-1", "per_lp.json")))
    if [x["lp"] for x in data["lps"]] != list(per_lp):
        problems.append("language pair list differs from results/run-1/per_lp.json")
    for x in data["lps"]:
        src = per_lp.get(x["lp"], {})
        for k, v in x.items():
            if k == "pairs":
                if len(v) != len(src.get("pairs", [])):
                    problems.append(f"{x['lp']}: pair count differs")
                for mine, theirs in zip(v, src.get("pairs", [])):
                    for f, val in mine.items():
                        if theirs.get(f) != val:
                            problems.append(f"{x['lp']} {mine['pair']}: {f} differs")
            elif k != "lp" and src.get(k) != v:
                problems.append(f"{x['lp']}: {k} differs")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
