# Findings: sidedness of the Stouffer step in the WMT24 human ranking

Paper: Findings of the WMT24 General Machine Translation Shared Task (Kocmi et al. 2024), Section 7.1. Quick depth; 8 of 46 pages read.

## Primary result

On the 9 held-out language pairs (en-cs, en-de, en-hi, en-is, en-ja, en-ru, en-uk, en-zh, ja-zh; 9 of 9 used, none skipped), 85 of 808 system pairs change significance at alpha 0.05 when the per-domain Wilcoxon p-values are combined with a direction-aware (signed) Stouffer step instead of the released one. Flip share 0.105, cluster bootstrap 95% interval 0.066 to 0.147 (2000 resamples over language pairs, seed 20261201). The lower bound is above the preregistered 0.02 margin, so the protocol decision is "supported". Label: actual local execution.

Mechanism check: 63 pairs lose significance under the signed step, and 63 of 63 have per-domain mean differences of both signs (floor of 5 lost pairs cleared; result "consistent"). 22 pairs gain significance; 4 of those 22 are direction-concordant.

Per language pair, flips are: en-cs 10, en-de 20, en-hi 4, en-is 1, en-ja 13, en-ru 12, en-uk 4, en-zh 19, ja-zh 2.

Clusters over the 9 pairs: 57 under the released step, 46 under the signed step.

## Control

The released combination, run by our reimplementation on the same data, reproduced the development slice (cs-uk and en-es): 26 of 26 one-decimal scores and 26 of 26 rank ranges match Section 7.4 (released-output replay).

Second control: one pooled two-sided Wilcoxon test per system pair, ignoring domains. It differs from the released step on 94 of 808 pairs. The paper says the two give almost identical clustering; we compared pair-level decisions, not cluster boundaries, so this count does not test that sentence directly.

## How it was checked

- A separately written validator (validate/validate_extension.py, imports nothing from src/ or scripts/) recomputed every per-pair count, the flip share, the interval, the decision and the mechanism result from the raw run outputs: 93 of 93 checks passed, and 8 of 8 planted corruptions were rejected (separately implemented local validation).
- A clean rerun (results/run-2, env -i, bytecode off) produced a per_lp.json byte-identical to run-1, with 0 differences on every summary field except runtime (clean rerun).

## What failed

The first baseline attempt failed because ESA segment ids align with the documents file at offset 0, not 1. That attempt is kept in results/logs and results/receipts; the corrected reimplementation was sealed before the cohort run.

## Limits

- We read this as a difference in setup. It does not show that the official ranking is wrong. The released step feeds two-sided p-values into a one-sided Stouffer formula; the signed variant uses one-sided p-values for a fixed direction and a two-sided combined test. Which one WMT intended is not stated in the pages we read.
- The validator did not recompute the per-domain Wilcoxon p-values or the Stouffer step from the raw judgements, did not check cluster boundaries (only totals and ranges), and did not recompute the pooled control count of 94.
- Cluster boundaries were never compared with the paper's printed tables (PDF layout was unreliable at quick depth).
- We did not search whether a later WMT paper or erratum already discusses this step.
- 8 of 46 pages read; the rest skimmed.

## Unrun

- Full 11-pair cluster total compared with the paper's 59 clusters: not planned at quick depth.
- Rerun in a freshly built environment: run-2 reused the same environment/.venv, so a rebuilt environment was not tested. Command: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py run-3` after rebuilding environment/.venv from uv.lock.
