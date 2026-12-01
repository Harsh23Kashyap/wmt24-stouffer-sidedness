# Claims

Every sentence and number planned for the site or the email. Machine copy with evidence pointers: claims.json.

- C1 (actual local execution): On 9 held-out WMT24 language pairs, 85 of 808 system pairs change significance at 0.05 when the Stouffer step is made direction-aware. Evidence: results/run-1/summary.json#/flips, results/run-1/summary.json#/pairs, results/run-1/summary.json#/used.
- C2 (actual local execution): Flip share 0.105, cluster bootstrap 95% interval 0.066 to 0.147 (2000 resamples over language pairs). Evidence: results/run-1/summary.json#/flip_rate, results/run-1/summary.json#/flip_rate_ci95, results/run-1/summary.json#/n_boot.
- C3 (actual local execution): The lower bound is above the preregistered 2% margin, so the protocol decision is supported. Evidence: results/run-1/summary.json#/decision, PROTOCOL.md.
- C4 (actual local execution): 63 pairs lose significance under the signed step, and 63 of 63 have domains that disagree in direction. Evidence: results/run-1/summary.json#/lost, results/run-1/summary.json#/lost_discordant.
- C5 (actual local execution): 22 pairs gain significance under the signed step; 4 of those 22 are direction-concordant. Evidence: results/run-1/summary.json#/gained, results/run-1/per_lp.json.
- C6 (actual local execution): Clusters over the 9 pairs: 57 under the released step, 46 under the signed step. Evidence: results/run-1/summary.json#/clusters_released, results/run-1/summary.json#/clusters_signed.
- C7 (released-output replay): Our reimplementation of the released step matched Section 7.4 on the development slice for 26 of 26 scores and 26 of 26 rank ranges. Evidence: results/baseline-dev.json, BASELINE_FIDELITY.md.
- C8 (actual local execution): A pooled two-sided Wilcoxon test differs from the released step on 94 of 808 pairs; this compares pair decisions, not cluster boundaries. Evidence: results/run-1/summary.json#/pooled_vs_released_flips.
- C9 (separately implemented local validation): A separate validator recomputed the counts, share, interval and decision: 93 of 93 checks passed and 8 of 8 planted corruptions were rejected. Evidence: results/extension-run-1-validation.json#/passed.
- C10 (clean rerun): A clean rerun reproduced the per-pair results byte for byte, with 0 differences on every summary field except runtime. Evidence: results/rerun.json.
- C11 (authored diagnostic): This is a difference in setup: the released step feeds two-sided p-values into a one-sided Stouffer formula; the signed variant uses one-sided p-values in a fixed direction. Evidence: GAP.md, tests/test_wmtrank.py.
- C12 (unrun): Cluster boundaries were not compared with the paper's printed tables, and the per-domain Wilcoxon step was not independently recomputed. Evidence: results/extension-run-1-validation.json#/not_validated, FINDINGS.md.
