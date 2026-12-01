# Ideas

## Candidates

1. Direction-aware Stouffer combination. Replace the two-sided per-domain p-values with one-sided p-values in a fixed direction and a two-sided final test; count how many pairwise significance decisions and clusters change. Cost: minutes on a laptop.
2. Pooled versus domain-wise test. Rerun the ranking with one Wilcoxon test over all segments and measure the paper's "almost identical clustering" claim as a count of changed pair decisions. Cost: minutes. Kept as a secondary measure of candidate 1.
3. Annotator resampling. Bootstrap annotators within each language pair and report how often each cluster boundary survives. Cost: about an hour of CPU; out of scope at quick depth.
4. Macro versus micro averaging. The paper motivates macro-averaging by the social domain being almost half of the segments; measure how many rank ranges move under micro-averaging. Cost: minutes. Not chosen: the paper already reports the choice and its reason.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is the chosen paper itself (Kocmi et al. 2024, Section 7.1), which compares domain-wise Stouffer with pooled Wilcoxon and reports almost identical clusters, but does not examine the sidedness of the p-values fed into Stouffer.

## Chosen hypothesis

Candidate 1. Mechanism: the released combination converts two-sided p-values with the one-sided formula, so per-domain evidence that points in opposite directions adds up instead of cancelling. Predictions that can be told apart:

- H1 (sidedness matters): on the nine held-out language pairs, the share of system pairs whose significance at 0.05 changes between the released and the signed combination has a 95% lower bound above 2%, and at least 80% of the pairs that lose significance under the signed combination have per-domain mean differences of both signs.
- H0 (tie): the 95% upper bound of that share is below 2%.
- Mechanism failure: H1's flip share holds but fewer than 80% of the lost pairs are direction-discordant.

On the development slice the lost pairs were 15 of 15 discordant and the flip share 21 of 157; those numbers set the expectation but are not part of the test.
