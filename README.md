# Sidedness of the Stouffer step in the WMT24 human ranking

A reproduction and one measured extension of the human ranking in "Findings of the WMT24 General Machine Translation Shared Task" (Kocmi et al. 2024, https://doi.org/10.18653/v1/2024.wmt-1.1), Section 7.1, plus a small web page that lets a reader inspect every system pair.

## Question

WMT24 ranks systems by running a Wilcoxon test per domain and combining the per-domain p-values with Stouffer's method. The per-domain p-values are two-sided; the Stouffer formula used treats its inputs as one-sided. How many pairwise significance decisions change if the combination is made direction-aware (one-sided p-values for a fixed direction, two-sided combined test)?

## Finding

On 9 held-out language pairs (en-cs, en-de, en-hi, en-is, en-ja, en-ru, en-uk, en-zh, ja-zh; 9 of 9 used), 85 of 808 system pairs change significance at 0.05. Flip share 0.105, cluster bootstrap 95% interval 0.066 to 0.147 (2000 resamples over language pairs). The lower bound is above the preregistered 2% margin, so the protocol decision is "supported" (actual local execution).

- 63 pairs lose significance under the signed step; 63 of 63 have domains that disagree in direction.
- 22 pairs gain significance; 4 of those 22 are direction-concordant.
- Clusters over the 9 pairs: 57 under the released step, 46 under the signed step.

We read this as a difference in setup. It does not show that the official ranking is wrong, and the pages read do not say which reading WMT intended.

## Controls

- Reproduction (released-output replay): our reimplementation of the released step matches Section 7.4 on the development slice (cs-uk and en-es) for 26 of 26 one-decimal scores and 26 of 26 rank ranges.
- Pooled control (actual local execution): one pooled two-sided Wilcoxon test per system pair differs from the released step on 94 of 808 pairs. This compares pair decisions, not cluster boundaries.

## What the web page does

The page in `website/` states the question and the reproduction first, then the study. Its pair explorer lets you pick a language pair and a system pair, compare the released and signed decisions with their p-values, and export the record as JSON. `website/tools/check_export.py` checks an exported file.

## Install and run

Data: the WMT24 human judgements come from https://github.com/wmt-conference/wmt24-news-systems at commit fabe1f81d65449b3e3f9f8d37da280fa6cf3650a (`humeval/` and `txt/documents/`). See `environment/README.md` for the sparse checkout and the sha256 values. The scripts read the data from `<root>/cache/repos/wmt24-news-systems`, two folders above this package, or from the folder named in the environment variable `WMT24_REPO` (AMENDMENT-1.md).

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/baseline_dev.py
environment/.venv/bin/python scripts/run_extension.py run-N
environment/.venv/bin/python validate/validate_extension.py run-1
```

`run_extension.py` takes a new run name; `run-1` and `run-2` already exist and are kept as first results. The rerun record is `results/rerun.json`.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the base path for the build (default `./`).

## Evidence labels

Every claim in `CLAIMS.md` and `claims.json` carries one label: released-output replay (the reproduction), actual local execution (run-1), separately implemented local validation (93 of 93 checks, 8 of 8 planted corruptions rejected), clean rerun (run-2, per-pair output byte-identical to run-1), authored diagnostic or unrun.

## Limits

- The validator did not recompute the per-domain Wilcoxon p-values or the Stouffer step from the raw judgements, and checked cluster totals and ranges, not boundaries.
- Cluster boundaries were not compared with the paper's printed tables.
- The rerun reused the same Python environment; a rebuilt environment was not tested.
- 8 of 46 paper pages were read closely; the rest were skimmed. No search was made for a later erratum or paper discussing this step.

## Licenses and credits

Our code is MIT licensed (`LICENSE`). The WMT24 data repository has no license file, so none of its code is included here; `src/` is a reimplementation. Data terms and third-party credits: `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`.

## Assistance and affiliation

Built by Harsh Kashyap. Every number comes from the recorded runs in `results/`.

An independent study of "Findings of the WMT24 General Machine Translation Shared Task"; not affiliated with or endorsed by its authors.
