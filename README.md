# Institutional reconstruction with AI

**Murray A. Rudd · Futures Insight Research Ltd.**

[Read the working paper (PDF, 54 pages)](paper/Rudd-2026-Institutional-Reconstruction-with-AI.pdf) · [Download the complete repository (ZIP)](https://github.com/murrayrudd/institutional-reconstruction-with-ai/archive/refs/heads/main.zip) · [Citation](#citation)

Submitted to SSRN on December 30, 2026. **DOI assignment is pending.** The SSRN link and DOI will be added here and to the citation files when assigned.

## Research basis

Can a researcher use an earlier institutional analysis to answer a question the original analyst never saw? The study compares five ways of organizing documentary evidence across six simulated governance settings. AI analysts prepared accounts from the March records and updated them in June. Separate AI reviewers answered questions from those accounts. AI auditors checked whether the passages the reviewers cited supported their answers.

On 108 assignments per method concerning authority, votes, and funds, AI reviewers using either structured notes or Institutional Grammar 2.0 (IG2) gave 87 entirely correct answers. Their citations substantiated 34 of those answers with structured notes and 66 with IG2. [A purchasing decision](analysis/example.md) illustrates how two reviewers could reach the same conclusion and differ in the evidence they cited.

## Research materials

| To examine | Start here |
| --- | --- |
| Original filings and question sheets | [Download the searchable casebook](https://raw.githubusercontent.com/murrayrudd/institutional-reconstruction-with-ai/main/paper/drafts/Paper_2_Case_Records.html). Save the HTML file and open it locally in a browser. |
| Case construction, protocols, reference answers, and the direct reading benchmark | [Research archive guide](data/README.md) |
| All 880 main assignments, including 44 without answers | [Question-level results](tables/question-crosswalk.csv) and [session ledger](tables/main-phase-ledger.csv) |
| Audit decisions and supporting passages | [Auditors’ reasons](tables/main-question-audits.csv), [81 paired evidence checks](tables/paired-evidence.csv), and [46 source traces](tables/source-traces.csv) |
| Results with different LLMs as AI reviewers | [Question scores](tables/reviewer-questions.csv) and [summary](tables/reviewer-summary.csv) |
| Earlier versions of the paper | [Draft history](paper/drafts/README.md) |

## Reproduce the main comparisons

Download and extract the repository. Leave the 18 archives in `data/` zipped. From the repository root, run the following command with Python 3.10 or later.

```sh
python3 analysis/reproduce.py
```

The [script](analysis/reproduce.py) checks file integrity, scores the main answers against the documentary reference, and joins the results to the recorded evidence audits. It also checks the benchmark, trial completion, costs, changes between March and June, adjusted estimates, and the comparison of AI reviewers. It uses the Python standard library and runs offline without API calls.

[Expected results](analysis/expected.txt) · [Guide to the files and scoring](data/README.md) · [SHA-256 checksums](SHA256SUMS)

## Citation

Rudd, M. A. (2026). *Institutional reconstruction with AI*. Working paper, December 30. Futures Insight Research Ltd. [Submitted manuscript](paper/Rudd-2026-Institutional-Reconstruction-with-AI.pdf).

[Machine-readable citation](CITATION.cff) · [BibTeX](paper/Rudd-2026-Institutional-Reconstruction-with-AI.bib)

## Author

Murray A. Rudd · [ORCID](https://orcid.org/0000-0001-9533-5070) · [Website](https://www.murrayrudd.pro)
