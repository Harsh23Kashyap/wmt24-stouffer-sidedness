# Gap

Paper: Findings of the WMT24 General Machine Translation Shared Task (Kocmi et al. 2024). Quick depth: 8 of 46 pages read, the rest skimmed (READ_COVERAGE.json).

## Demonstrated

- The official human ranking of 11 language pairs (Section 7.4, pages 15 and 16). Each system gets a macro-average of segment scores over 3 to 5 domains; ESA for 9 pairs, MQM for en-de and ja-zh.
- Significance (Section 7.1, page 14): a Wilcoxon signed-rank test per domain, the per-domain p-values combined with Stouffer's Z, alpha 0.05. Rank range = (losses + 1) to (systems minus wins). The paper states this "produces almost identical clustering as if we had used Wilcoxon over the whole dataset".
- Assumption carried by the method: a pair is significant only when the combined evidence points one way. The paper does not test this for the combination step.

## Reproducible here

- Every input is released: 4 ESA waves, 2 MQM files and the domain labels per segment, at commit fabe1f81. No model inference, no retraining.
- Done on the development slice (cs-uk and en-es, 26 table rows): our reimplementation prints the same one-decimal score for 26 of 26 rows and the same rank range for 26 of 26 rows (BASELINE_FIDELITY.md, `released-output replay`).

## Weakness

- In the released scripts, each per-domain Wilcoxon p-value is two-sided, but the Stouffer step uses the one-sided formula z = Phi^-1(1 - p) and returns 1 - Phi(Z). Two consequences, both read from the code and checked by unit tests in `tests/test_wmtrank.py`:
  - Direction is lost. A pair where domain 1 strongly favours system A and domain 2 strongly favours system B gets a small combined p and counts as a significant win for whichever system has the higher macro score.
  - A domain with no difference (two-sided p near 1) gives a negative z and pulls the combined evidence down, while consistent weak evidence in the same direction is not added up as a one-sided test would.
- On the development slice the released and a direction-aware (signed) combination disagree on 21 of 157 system pairs (results/dev-power.json, `authored diagnostic`). That is two language pairs only; the held-out nine are untouched.

## Prior work

- Stouffer's method needs one-sided p-values in a common direction; this is the textbook condition for the method, not a new observation. Not searched at quick depth whether a later WMT paper or erratum already flags the sidedness of this step.
- The closest work met in the reading is the paper's own claim that domain-wise Stouffer and pooled Wilcoxon give almost identical clusters; it compares two aggregation units, not the sidedness of the combination.

## Outcomes

- Useful: on the held-out nine pairs the significance decision for a meaningful share of system pairs (lower 95% bound above 2%) changes when the combination is made direction-aware, and the lost pairs are mostly ones whose domains disagree in direction.
- Tie: the upper 95% bound of the flip rate is under 2%; the sidedness of the step does not matter in practice for WMT24.
- Failure of the mechanism: flips occur, but lost pairs are not mostly direction-discordant, which would mean something other than the sidedness causes them.
