"""Reimplementation of the WMT24 human ranking (Kocmi et al. 2024, Section 7.1).

Written from the paper's description and a reading of the released scripts, which carry no
license; no released code is copied here. Two ways of combining per-domain Wilcoxon p-values:

- "released": two-sided per-domain p-values fed into a one-sided Stouffer formula, as the
  released scripts do. The result ignores which system each domain favours.
- "signed": one-sided per-domain p-values in a fixed direction, Stouffer Z, two-sided final p.
- "pooled": one two-sided Wilcoxon test over all paired segments, ignoring domains.
"""
import csv
import os
import warnings
from itertools import combinations

import numpy as np
import pandas as pd
from scipy import stats

warnings.filterwarnings("ignore", message="Exact p-value calculation does not work if there are zeros")
warnings.filterwarnings("ignore", message="Sample size too small for normal approximation")

ALPHA = 0.05
ESA_FILES = [f"esa_generalMT2024_wave{i}.csv" for i in range(4)]
MQM_FILES = {"mqm_generalMT2024_ende.tsv": ("en", "de"), "mqm_generalMT2024_jazh.tsv": ("ja", "zh")}
ISO3 = {"eng": "en", "ces": "cs", "hin": "hi", "zho": "zh", "jpn": "ja", "rus": "ru",
        "ukr": "uk", "deu": "de", "isl": "is", "spa": "es"}
ESA_COLS = ["user_id", "system_id", "segment_id", "segment_type", "source_lang", "target_lang",
            "overall", "doc_id", "unk", "error_spans", "start_time", "end_time"]


def mqm_penalty(category, severity):
    category = "" if pd.isna(category) else category
    if pd.isna(severity) or severity in ("No-error", "neutral") or "Reinterpretation" in category:
        return 0.0
    if category == "Non-translation!":
        return -25.0
    if category == "Source issue":
        return 0.0
    if severity == "minor":
        return -0.1 if "Fluency/Punctuation" in category else -1.0
    if severity in ("major", "critical"):
        return -5.0
    raise ValueError(f"unknown MQM severity {severity!r} for category {category!r}")


def load_esa(path):
    df = pd.read_csv(path, header=None, dtype=str, names=ESA_COLS).drop(columns=["unk"])
    df["source_lang"] = df["source_lang"].map(ISO3)
    df["target_lang"] = df["target_lang"].map(ISO3)
    df = df[df["segment_type"] == "TGT"]
    df = df[~df["system_id"].str.contains("tutorial")]
    df = df[~df["doc_id"].str.contains("#incomplete")]
    df = df[~df["doc_id"].str.contains("#dup")]
    df = df[df["doc_id"] != "canary"].copy()
    df["segment_id"] = df["segment_id"].astype(int)
    # ESA segment ids already count the canary line of the documents file (checked: every
    # document id matches at offset 0 for cs-uk wave 0, 11556 of 11556 rows).
    df["docs_line"] = df["segment_id"]
    df["method"] = "ESA"
    return _finish(df, os.path.basename(path), latest_per_user=True)


def load_mqm(path, src, tgt):
    df = pd.read_csv(path, dtype=str, sep="\t", quoting=csv.QUOTE_NONE, quotechar="")
    df = df.rename(columns={"rater": "user_id", "system": "system_id", "globalSegId": "segment_id", "doc": "doc_id"})
    df["penalty"] = [mqm_penalty(c, s) for c, s in zip(df["category"], df["severity"])]
    df["segment_id"] = df["segment_id"].astype(int) - 2
    df = (df.groupby(["system_id", "doc_id", "segment_id", "user_id"], as_index=False)["penalty"].sum()
          .rename(columns={"penalty": "overall"}))
    df["source_lang"], df["target_lang"] = src, tgt
    df = df[df["doc_id"] != "canary"].copy()
    df["docs_line"] = df["segment_id"] + 1
    df["method"] = "MQM"
    return _finish(df, os.path.basename(path), latest_per_user=False)


def _finish(df, wave, latest_per_user):
    df["wave"] = wave
    df["lp"] = df["source_lang"] + "-" + df["target_lang"]
    seg = df["segment_id"].astype(str)
    df["annot_id"] = df["system_id"] + "-" + df["doc_id"] + "-" + seg + "-" + df["lp"] + "-" + wave
    df["orig_segment_id"] = df["doc_id"] + "-" + seg + "-" + df["lp"]
    if latest_per_user:
        df = df.assign(_end=df["end_time"].astype(float)).sort_values("_end", ascending=False, kind="mergesort")
        df = df.drop_duplicates(["user_id", "annot_id"], keep="first").drop(columns=["_end"])
    df["overall"] = df["overall"].astype(float)
    return df


def read_docs(docs_dir, lp):
    with open(os.path.join(docs_dir, f"{lp}.docs"), encoding="utf-8") as f:
        return [line.rstrip("\n").split("\t") for line in f]


def attach_domains(df, docs_dir):
    parts = []
    for lp, sub in df.groupby("lp"):
        docs = read_docs(docs_dir, lp)
        lines = sub["docs_line"].to_numpy()
        sub = sub.copy()
        sub["domain_name"] = [docs[i][0] for i in lines]
        mapped_doc = np.array([docs[i][1] for i in lines])
        bad = int((mapped_doc != sub["doc_id"].to_numpy()).sum())
        if bad:
            raise ValueError(f"{lp}: {bad} rows whose document id does not match the documents file")
        parts.append(sub)
    return pd.concat(parts, ignore_index=True)


def load_all(humeval_dir, docs_dir, lps=None):
    frames = [load_mqm(os.path.join(humeval_dir, n), *pair) for n, pair in MQM_FILES.items()]
    frames += [load_esa(os.path.join(humeval_dir, n)) for n in ESA_FILES]
    df = pd.concat(frames, ignore_index=True)
    if lps is not None:
        df = df[df["lp"].isin(lps)]
    df = attach_domains(df, docs_dir)
    keys = ["annot_id", "lp", "system_id", "orig_segment_id"]
    if df.duplicated(keys).any():
        df = df.groupby(keys, as_index=False).agg(overall=("overall", "mean"), domain_name=("domain_name", "first"))
    return df


def system_scores(df_lp):
    per_domain = df_lp.groupby(["system_id", "domain_name"])["overall"].mean().unstack()
    macro = per_domain.mean(axis=1)
    order = macro.sort_values(ascending=False, kind="mergesort")
    return order, per_domain


def _domain_pvalues(diffs, mode):
    if np.all(diffs == 0):
        return np.nan
    alt = "two-sided" if mode == "released" else "greater"
    return stats.wilcoxon(diffs, alternative=alt).pvalue


def combine(pvalues, mode):
    pvalues = np.asarray(pvalues, dtype=float)
    z = stats.norm.isf(pvalues)
    big_z = np.sum(z) / np.sqrt(len(z))
    if mode == "released":
        return float(stats.norm.sf(big_z))
    return float(2 * stats.norm.sf(abs(big_z)))


def paired(df_lp, a, b):
    x = df_lp[df_lp["system_id"] == a].set_index("orig_segment_id")[["overall", "domain_name"]]
    y = df_lp[df_lp["system_id"] == b].set_index("orig_segment_id")[["overall"]]
    x.columns, y.columns = ["o1", "domain_name"], ["o2"]
    return x.join(y, how="outer").dropna()


def pair_stats(df_lp, mode):
    """Per ordered-free pair: combined p, and per-domain mean differences (a minus b)."""
    out = {}
    for a, b in combinations(sorted(df_lp["system_id"].unique()), 2):
        j = paired(df_lp, a, b)
        if mode == "pooled":
            d = (j["o1"] - j["o2"]).to_numpy()
            p = np.nan if np.all(d == 0) else float(stats.wilcoxon(d, alternative="two-sided").pvalue)
            out[(a, b)] = {"p": p, "domain_mean_diffs": [], "n_pairs": int(len(j))}
            continue
        ps, dmeans = [], []
        for dom in j["domain_name"].unique():
            d = (j.loc[j["domain_name"] == dom, "o1"] - j.loc[j["domain_name"] == dom, "o2"]).to_numpy()
            ps.append(_domain_pvalues(d, mode))
            dmeans.append(float(d.mean()))
        out[(a, b)] = {"p": combine(ps, mode), "domain_mean_diffs": dmeans, "n_pairs": int(len(j))}
    return out


def pval(stats_by_pair, a, b):
    return stats_by_pair[(a, b)]["p"] if (a, b) in stats_by_pair else stats_by_pair[(b, a)]["p"]


def ranks(order, stats_by_pair):
    systems = list(order.index)
    out = {}
    for s in systems:
        wins = losses = 0
        for t in systems:
            if s == t:
                continue
            if pval(stats_by_pair, s, t) < ALPHA:
                if order[s] > order[t]:
                    wins += 1
                else:
                    losses += 1
        out[s] = (losses + 1, len(systems) - wins)
    return out


def clusters(order, stats_by_pair):
    """A new cluster starts after position i when no later system is tied (p > alpha) with any system up to i."""
    systems = list(order.index)
    out, reach, cluster = {}, -1, 1
    for i, s in enumerate(systems):
        if reach <= i:
            reach = -1
        for k in range(i + 1, len(systems)):
            if pval(stats_by_pair, s, systems[k]) > ALPHA:
                reach = max(reach, k)
        out[s] = cluster
        if reach == -1:
            cluster += 1
    return out


def rank_lp(df_lp, mode):
    order, per_domain = system_scores(df_lp)
    st = pair_stats(df_lp, mode)
    return {"order": order, "per_domain": per_domain, "pairs": st,
            "ranks": ranks(order, st), "clusters": clusters(order, st)}


def enough_annotations(df_lp):
    return df_lp.groupby("system_id")["annot_id"].count().mean() >= 100


def display_name(system_id):
    return system_id.replace("ref", "HUMAN-", 1) if system_id.startswith("ref") else system_id
