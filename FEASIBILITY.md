# Feasibility

Checked 2026-12-01 on the local laptop (Apple silicon, macOS).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- Python packages, pinned in `environment/pyproject.toml` and locked in `environment/uv.lock` (sha256 019794247dc93b45a75716c05a666bc9a0f9fa6f1c0758d73f06051c5cf13910): numpy 2.2.6, pandas 2.2.3, scipy 1.15.3, pytest 8.3.3.
- Install commands used:
  - `cd environment && UV_CACHE_DIR=<root>/cache/uv uv lock`
  - `cd environment && UV_CACHE_DIR=<root>/cache/uv uv sync`
- No npm packages and no release binaries are needed.

## Inputs

Repository wmt-conference/wmt24-news-systems, commit fabe1f81d65449b3e3f9f8d37da280fa6cf3650a, sparse checkout of `humeval/` and `txt/documents/` in `cache/repos/wmt24-news-systems` (no license; data are read in place and not copied into the package).

| File | sha256 |
|---|---|
| humeval/esa_generalMT2024_wave0.csv | 00a350f72e95d5ce1235d75550eaf51f56209bcfcf31a48fae2898604bc918ae |
| humeval/esa_generalMT2024_wave1.csv | 7e820667be121fa92b22dbdb1ce55ad30bb0ad9d505bdb79811f386583055cb6 |
| humeval/esa_generalMT2024_wave2.csv | 195b00fc3c7233fa4fa674b9d888ca4cc6fb02b2138a571cd7b75951aabaf9f2 |
| humeval/esa_generalMT2024_wave3.csv | 70c8ff2df883ddf32dea7b6cef931912879f53d08dfeebfb7ffb7a1f0d1d0482 |
| humeval/mqm_generalMT2024_ende.tsv | 4db583da8fa12269ca5ae9d6838c890bc3a40e9a11987affc901cc4b65977978 |
| humeval/mqm_generalMT2024_jazh.tsv | fb795e19883cbba6c4af3b54921140bc86151c64982cca52da8e3718ceb388fe |
| txt/documents/cs-uk.docs | 7c41958e91f9453c7253342d468afd43e2d3433ffc0d24ac2776343463ff238f |
| txt/documents/ja-zh.docs | 23cfbd979c4d2a032e41c174c4bc340c5f031ed7b81e8545e36db934b62818f4 |
| txt/documents/en-*.docs (all 9 identical) | e710720e5f9d1762a4c4b38b610420feddf02a7001ed8e88e7ebc3e51c370c1c |

## Preflight

- `pytest -q tests`: 13 passed in 4.67 s.
- Alignment check: ESA segment ids match the documents file at offset 0 (cs-uk wave 0: 11,556 of 11,556 rows); the first baseline attempt used offset 1, failed the document-id check with 3,036 mismatches and is kept in `results/logs/baseline-dev.log`. The en-de MQM file aligns at globalSegId minus 1 (9,234 rows, all matched).
- Development-slice baseline: 12.2 s wall time under `prt heavy` (receipt `results/receipts/baseline-dev-attempt2.json.gz`).
- Development-slice power check: 18.0 s (receipt `results/receipts/dev-power.json.gz`).
- Expected extension cost: nine language pairs, a few minutes of CPU; not yet run.
