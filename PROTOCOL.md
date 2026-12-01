# Protocol: does the sidedness of the Stouffer step change the WMT24 human ranking?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal` (results/freeze.json). Only the development slice (cs-uk, en-es) has been computed; see results/exposure-ledger.md.

## Question

In the WMT24 human ranking (Kocmi et al. 2024, Section 7.1), two-sided per-domain Wilcoxon p-values are combined with a one-sided Stouffer formula. How many pairwise significance decisions change if the combination is made direction-aware?

## Hypothesis

H1: on the evaluation cohort the share of system pairs whose significance at alpha 0.05 differs between the released and the signed combination has a 95% lower bound above 2%, and the pairs that lose significance are mostly (at least 80%) direction-discordant across domains. H0 (tie): the 95% upper bound is below 2%. Mechanism: opposite-direction domain evidence adds up under the released formula and cancels under the signed one.

## Data

Released WMT24 human judgements at commit fabe1f81d65449b3e3f9f8d37da280fa6cf3650a: four ESA waves, two MQM files and `txt/documents/*.docs` for domain labels; sha256 values in FEASIBILITY.md. Filtering follows Section 7.1 and the released loader: QC items, tutorial, `#incomplete`, `#dup` and canary rows dropped; each annotator's latest rating kept; MQM penalties summed per segment and annotator.

## Evaluation cohort

Rule, fixed now: the nine language pairs not in the development slice, en-cs, en-de, en-hi, en-is, en-ja, en-ru, en-uk, en-zh, ja-zh; every system with human scores in each; a pair is skipped only if it averages under 100 annotations per system (the paper's own rule). Development slice used before the seal: cs-uk and en-es only. Expected size: 808 system pairs if the human-evaluated systems equal the printed table rows (120 + 171 + 55 + 55 + 78 + 91 + 55 + 78 + 105); the runner records the real count.

Why all nine: the precision floor is a 95% half-width of at most 5 percentage points on the flip share. Worst case p = 0.5 needs 385 independent pairs; pairs inside a language pair share systems, so a design effect of 2 is assumed, giving 770 pairs. Dropping the smallest pair (55) leaves 753, under 770, so the nine pairs are the smallest cohort that clears the floor.

## Methods

`src/wmtrank.py` (reimplementation, no copied code), `src/compare.py`, runner `scripts/run_extension.py`. For each language pair: macro-average over domains; for every unordered system pair, join on segment id; per domain a Wilcoxon signed-rank test on the paired differences.
- Released: two-sided per-domain p, z = Phi^-1(1 - p), Z = sum(z) / sqrt(k), p = 1 - Phi(Z).
- Signed: one-sided per-domain p for "first system better", same Z, p = 2 (1 - Phi(|Z|)).
Ranks and clusters as in the paper. A pair is direction-discordant when its per-domain mean differences include both signs.

## Control

The released combination on the same data, which reproduced the development slice exactly (26 of 26 scores and rank ranges). Second control, equally informed: one pooled two-sided Wilcoxon test per system pair, ignoring domains, which the paper says gives almost identical clustering.

## Primary endpoint

Flip share = (system pairs whose significance at 0.05 differs between released and signed) / (system pairs) over the evaluation cohort. Numerical target for H1: 95% lower bound above 0.02. Mechanism check: lost-pair discordance share at least 0.80.

## Analysis plan

- Independent unit: the language pair (9 clusters). Pairs within a language pair are correlated through shared systems.
- Interval: cluster bootstrap over language pairs, 2000 resamples, seed 20261201, percentile 2.5 and 97.5 of the pooled flip share.
- Minimum detectable effect: with about 808 pairs and design effect 2, the half-width at a 13% share (the development value, 21 of 157) is about 3.3 points, so a true share of 5.3% or more clears the 2% margin.
- Discordant-pair floor: the mechanism check needs at least 5 lost pairs; below that it is inconclusive.
- Equivalence margin for a tie: 2 percentage points (upper bound under 0.02).
- Decision: lower bound above 0.02, supported; upper bound under 0.02, tie; otherwise inconclusive.
- Discriminating-power check, done on the development slice before the seal (results/dev-power.json): the released mode shows the paper's ordering (26 of 26 rank ranges); the flip share there is 21 of 157 (13.4%), far from the 2% margin; lost pairs were 15, all discordant, above the floor of 5. The design was not changed.

## Secondary measures

- Total clusters across the cohort, released versus signed.
- Pairs gained under the signed combination, and how many are concordant.
- Flips between released and pooled Wilcoxon (the paper's "almost identical" claim, as a count).

## Costs

Expected a few minutes of CPU on the laptop under `prt heavy`; the development slice (2 language pairs, both modes) took 18.0 s. No network, no model inference.

## Rerun tolerance

The computation is deterministic given the pinned inputs and lockfile, except the bootstrap, which is seeded. A clean rerun must reproduce the flip count, pair count and cluster totals exactly and the interval bounds to 1e-9.

## Failure handling

The runner refuses to start if the seal is broken and refuses to reuse a run directory. A failed run keeps its directory, log and receipt; a fix is written as AMENDMENT-1.md and runs in `results/run-2`. A document-id mismatch stops the run; it is never patched by dropping rows.

## Validation scope

Validated: score and rank replay on the development slice; unit tests for the two combinations, ranks, clusters, MQM penalties, the decision rule and the runner's refusals (13 tests). Not validated: cluster boundaries against the paper's printed rules, and the cohort result itself.

## Unrun

- The extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py run-1`
- Full 11-pair cluster total compared with the paper's 59 clusters: not planned at quick depth.
