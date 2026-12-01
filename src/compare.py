"""Compare the released and the signed Stouffer combination on one language pair."""
import wmtrank


def concordance(domain_mean_diffs):
    signs = {1 if d > 0 else -1 for d in domain_mean_diffs if d != 0}
    return "discordant" if len(signs) == 2 else "concordant"


def compare_lp(df_lp):
    rel = wmtrank.rank_lp(df_lp, "released")
    sig = wmtrank.rank_lp(df_lp, "signed")
    pairs = []
    for key, r in rel["pairs"].items():
        s = sig["pairs"][key]
        pairs.append({
            "pair": list(key),
            "p_released": r["p"], "p_signed": s["p"],
            "sig_released": bool(r["p"] < wmtrank.ALPHA), "sig_signed": bool(s["p"] < wmtrank.ALPHA),
            "concordance": concordance(r["domain_mean_diffs"]),
            "n_domains": len(r["domain_mean_diffs"]),
        })
    lost = [p for p in pairs if p["sig_released"] and not p["sig_signed"]]
    gained = [p for p in pairs if p["sig_signed"] and not p["sig_released"]]

    def count(rows, kind):
        return sum(p["concordance"] == kind for p in rows)

    return {
        "n_systems": len(rel["order"]),
        "n_pairs": len(pairs),
        "n_discordant_pairs": count(pairs, "discordant"),
        "n_sig_released": sum(p["sig_released"] for p in pairs),
        "n_sig_signed": sum(p["sig_signed"] for p in pairs),
        "n_flips": len(lost) + len(gained),
        "lost": len(lost), "lost_discordant": count(lost, "discordant"),
        "gained": len(gained), "gained_concordant": count(gained, "concordant"),
        "clusters_released": max(rel["clusters"].values()),
        "clusters_signed": max(sig["clusters"].values()),
        "pairs": pairs,
    }
