# src

Reimplementation of the WMT24 human ranking step (no released code copied; the source repository has no license).

- `wmtrank.py`: loads the ESA and MQM judgements and the domain labels, runs the per-domain Wilcoxon tests, combines them with the released Stouffer step or the signed (direction-aware) step, and builds clusters.
- `compare.py`: compares the two combinations pair by pair (flips, lost, gained, direction concordance) and runs the cluster bootstrap.

Both files are sealed (`results/freeze.json`); corrections go in an `AMENDMENT-N.md`, not in these files. They are imported by `scripts/` and `tests/`, not run directly.
