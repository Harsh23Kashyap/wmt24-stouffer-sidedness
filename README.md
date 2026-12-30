# Sidedness of the Stouffer step in the WMT24 human ranking

A reproduction and one measured extension of the human ranking in [Findings of the WMT24 General Machine Translation Shared Task](https://doi.org/10.18653/v1/2024.wmt-1.1), with a pair-by-pair results viewer.

**[Open the website](https://harsh23kashyap.github.io/wmt24-stouffer-sidedness/)** · **[View the repository](https://github.com/Harsh23Kashyap/wmt24-stouffer-sidedness)**

## Question

WMT24 runs a Wilcoxon test in each domain, then combines those p-values with Stouffer's method. The per-domain tests are two-sided, while the combination treats its inputs as one-sided. I tested how pairwise decisions change when the combination keeps a fixed direction.

## Finding

On 9 held-out language pairs (en-cs, en-de, en-hi, en-is, en-ja, en-ru, en-uk, en-zh, ja-zh), 85 of 808 system-pair decisions changed at 0.05. The share is 10.5%, with a cluster-bootstrap 95% interval of 6.6% to 14.7% (2,000 resamples over language pairs). The lower bound is above the preregistered 2% margin.

- 63 pairs lose significance under the signed step; 63 of 63 have domains that disagree in direction.
- 22 pairs gain significance; 4 of those 22 are direction-concordant.
- Clusters over the 9 pairs: 57 under the released step, 46 under the signed step.

I read this as a difference in setup. It does not show that the official ranking is wrong. The paper does not say which sidedness was intended.

## Controls

- Reproduction (released-output replay): our reimplementation of the released step matches Section 7.4 on the development slice (cs-uk and en-es) for 26 of 26 one-decimal scores and 26 of 26 rank ranges.
- Pooled control (actual local execution): one pooled two-sided Wilcoxon test per system pair differs from the released step on 94 of 808 pairs. This compares pair decisions, not cluster boundaries.

## What the web page does

The [website](https://harsh23kashyap.github.io/wmt24-stouffer-sidedness/) opens with the question and the main result. Its pair explorer lets you choose a language pair and system pair, compare both decisions and p-values, and export the record as JSON. `website/tools/check_export.py` checks the export.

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

I built the project. Every number comes from a recorded run in `results/`.

An independent study of "Findings of the WMT24 General Machine Translation Shared Task"; not affiliated with or endorsed by its authors.
