# Paper selection

Checked 2026-12-01. Quick depth: Harsh asked for at most 2 candidates and the first that passes the feasibility gate. No eligibility pre-screen file exists for this person (`tracker/eligibility/` has no Koehn or Hopkins entry), so nothing was inherited. No paper was named or offered by the professor.

## Candidate 1: Findings of the WMT24 General Machine Translation Shared Task: The LLM Era Is Here but MT Is Not Solved Yet

- Venue and year: Proceedings of the Ninth Conference on Machine Translation (WMT24), ACL, November 2024, pages 1 to 46. DOI 10.18653/v1/2024.wmt-1.1.
- Open access: https://aclanthology.org/2024.wmt-1.1.pdf (46 pages, sha256 d2025c71e60c60561aeb54380331e57814e45ad5ec95740512656d406a4d0480). ACL Anthology papers are CC BY 4.0.
- Authorship, verified on the ACL Anthology BibTeX and the PDF title page: 22 authors, Tom Kocmi (Microsoft) first; Philipp Koehn is author 13 of 22 with the affiliation "Johns Hopkins University". Kenton Murray is listed as "JHU". Koehn is also one of the four proceedings editors.
- Code: https://github.com/wmt-conference/wmt24-news-systems, `humeval/calculate_clusters.py` and `humeval/tools.py` (commit fabe1f81d65449b3e3f9f8d37da280fa6cf3650a). License: none. `LICENSE` returns HTTP 404 on both default branch names tried, and the README states no license. The code therefore stays in `private/`; any public pipeline must be reimplemented.
- Data: the same repository holds every primary system output (`txt/`, `xml/`) and the human judgements (`humeval/esa_generalMT2024_wave0..3.csv`, `humeval/mqm_generalMT2024_ende.tsv`, `humeval/mqm_generalMT2024_jazh.tsv`). No data license is stated. Public download, no login.
- Feasibility gate:
  - Authorship: pass (Koehn is a listed JHU author).
  - Access: pass (open PDF, public repository).
  - Artifact: pass with a license caveat (released scripts, no license file).
  - Data: pass (released human scores and system outputs; this is re-scoring released outputs, no training, no model inference).
  - Compute fit: pass on paper. Dependencies are numpy, pandas, scipy, absl-py, ipdb (pip only); the ranking is Wilcoxon tests over system pairs over the released judgements (the paper reports "more than 57,000 judgments" in total). Expected well under 30 minutes on a CPU laptop. Not yet run; the time is unrun.
  - Scale: pass. The full released data is small (the sparse checkout of `humeval/` is 83 MB) and the result is the full-scale result, not a scaled-down one.
- Result to reproduce: the official human ranking tables in Section 7.4 (pages 15 and 16): per language pair, the macro-averaged ESA or MQM score, rank range and cluster for each system.
- Substance scores: scientific value 22/30 (the ranking is the field's reference result, but it is a measurement report rather than a method), centrality 12/25 (Koehn is one of 22 authors and a long-time WMT organiser, not the lead), headroom 16/20 (the clustering choices, Stouffer combination and macro-averaging over domains can each be tested for how much they move the clusters), scale invariance 15/15 (full data on a laptop), application and fit 9/10 (matches the stated machine translation focus and the sheet's MT and LLM multilinguality gist). Total 74/100.

## Candidate 2: Preliminary WMT24 Ranking of General MT Systems and LLMs

- arXiv 2407.19884v1, July 2024 (https://arxiv.org/abs/2407.19884v1). Same 21 author names as candidate 1 minus Christof Monz, per the arXiv API; Koehn is listed, affiliation not checked.
- Result: the automatic AutoRank built from metrics such as MetricX and CometKiwi.
- Not gated. Candidate 1 passed first, and reproducing AutoRank needs neural metric inference with large models, which Harsh's speed rule says to avoid.

## Chosen paper

Winner: candidate 1, Findings of the WMT24 General MT Shared Task (Kocmi et al., 2024). It is the first candidate that passed the gate, and its primary result is a replay over released human judgements with pip-only code. The open risks are the missing code and data licenses (code stays in `private/`) and the `txt/` folder needed by `attach_resources`, which the sparse checkout has not fetched yet.
