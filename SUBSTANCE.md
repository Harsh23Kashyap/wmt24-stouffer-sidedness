# Substance

## What an expert learns

In the WMT24 human ranking, feeding two-sided per-domain Wilcoxon p-values into a one-sided Stouffer formula changes 85 of 808 significance decisions on 9 held-out language pairs (95% interval 0.066 to 0.147 of pairs) compared with a direction-aware combination, and all 63 pairs that lose significance have domains pointing in opposite directions.

## Strongest objection

The signed variant is our own choice of a direction-aware combination, not the only valid one, and the organisers may have intended the released behaviour; the per-domain Wilcoxon p-values were not recomputed by the independent validator, and cluster boundaries were never checked against the printed tables, so the count shows the decisions are sensitive to this setup choice, not that the published clusters are wrong.

## Auditor verdict

Accept. All 12 of 12 claims trace to results/run-1/summary.json, results/run-1/per_lp.json, the validation record, the rerun record or the baseline record, and the numbers match (for example 85 of 808, interval 0.066 to 0.147, 63 of 63, 4 of 22). The finding is narrow but real: a measured sensitivity of the ranking decisions to the sidedness of the Stouffer input, with a control and a validator. Not thin. The 5 absolute local paths found in the first audit were fixed through AMENDMENT-1.md (path lookups only, per_lp.json sha256 unchanged), and the privacy scan now passes (AUDIT.md, Privacy scan).

