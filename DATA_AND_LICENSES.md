# Data and licenses

## Our code

Everything in `src/`, `scripts/`, `tests/`, `validate/` and `website/` (except installed npm packages) is MIT licensed; see `LICENSE`.

## WMT24 human evaluation data

- Source: https://github.com/wmt-conference/wmt24-news-systems, commit fabe1f81d65449b3e3f9f8d37da280fa6cf3650a, folders `humeval/` and `txt/documents/`.
- License: the repository has no license file (checked 2026-12-01). Its scripts were read from a local checkout outside this package and are not included; `src/` is a reimplementation.
- The raw judgement files are not copied into this package. They are fetched with the commands in `environment/README.md` and checked against the sha256 values in `FEASIBILITY.md`.
- `results/` holds derived per-pair statistics (p-values, counts, cluster totals) computed from that data, and `website/public/data.json` projects them for the page. The data's terms of reuse are not stated; Harsh should decide whether these derived files may go in the public release.

## Paper

Kocmi et al. 2024, "Findings of the WMT24 General Machine Translation Shared Task", https://doi.org/10.18653/v1/2024.wmt-1.1. The PDF is not included or redistributed. Section numbers and short quotes are cited, not copied in bulk.

## Python environment

numpy 2.2.6 (BSD 3-Clause), pandas 2.2.3 (BSD 3-Clause), scipy 1.15.3 (BSD 3-Clause), pytest 8.3.3 (MIT), pinned in `environment/uv.lock`. None are vendored.

## Site build

Vite (MIT) and TypeScript (Apache 2.0) as development dependencies; not shipped in `website/dist/`. Design audit credit (Unslop, CC BY 4.0): `THIRD_PARTY_NOTICES.md`.
