# Research archive guide

[Working paper](../paper/Rudd-2026-Institutional-Reconstruction-with-AI.pdf) · [Casebook](../paper/drafts/Paper_2_Case_Records.html) · [Worked example](../analysis/example.md) · [Offline checks](../analysis/reproduce.py)

The study uses simulated records for delegated purchasing, municipal infrastructure, a local fishery, software governance, commissioned research, and regional mutual aid. The six settings each have four configurations. The benchmark, development trials, and main experiment use different configurations. One configuration per setting was held in reserve.

Read the CSV files in [tables](../tables/) directly on GitHub. The archives below preserve the nested folders for the individual records. The offline checks read the ZIP files in place. If you want to inspect their contents, extract each into its own folder to keep identically named files separate.

## How the main experiment works

Each of 24 packets was assigned to five methods. A trial combined one packet and one method. Each of the 120 trials had four separately assigned LLM sessions. GPT-6.2 Sol served in the AI analyst and AI reviewer roles.

| Phase | Role | Task |
| --- | --- | --- |
| A | March AI analyst | Prepare an account from the initial filings without seeing the questions. |
| B | March AI reviewer | Answer the March questions from the account. |
| C1 | June AI analyst | Update the March account using later filings. |
| C2 | June AI reviewer | Answer the June questions from the updated account without seeing the March answers. |

The method codes are T0 for narrative, T1 for structured notes, T2 for Institutional Grammar 2.0 (IG2), T3 for IG2+, and T4 for IG2++. The instructions in the design archive specify each method. In the main experiment, D0 denotes direct wording and D2 cross references. E2 denotes distributed records and E4 contested evidence. The benchmark also covers consolidated and incomplete records.

AI auditors assessed the supporting passages separately. Six masked AI auditors assessed the 572 available answers with multiple fields. The coordinating AI auditor had already seen the numerical scores when assessing the 264 answers with one field. See Appendix C for masking, overlap, and the retrospective checks.

## What the results count

- **Assignment.** The [phase ledger](../tables/main-phase-ledger.csv) contains 480 sessions. Of these, 454 passed validation, 11 failed, and 15 dependent sessions were blocked. In 109 trials all four sessions passed. Costs include metered failures.
- **Field.** Each question asks for one or more judgments. Of 3,260 assigned fields, 3,106 were available and 2,924 matched the documentary reference. A reference can record uncertainty when the documents do not establish the simulated facts.
- **Question.** The [question crosswalk](../tables/question-crosswalk.csv) has one row per assignment. Of 880 assignments, 836 produced answers. All fields matched in 701 answers. An answer meets both criteria when every field matches and the audit rates its citations sufficient. This occurred 549 times.
- **Evidence.** The [audit table](../tables/main-question-audits.csv) records judgments and reasons. The earlier mechanical screens measure whether particular source identifiers were retained or cited. A reviewer could cite other passages that established the same point. Use the audit judgments for documentary sufficiency.
- **Change over time.** The 900 entries in `combined/maintenance_pairs.csv` link March and June fields. Both answers were available in 807 pairs. Appendix F.3 separates changes in the documentary reference from changes in the AI reviewers’ judgments.

## Case construction and main trials

| Archive | Files and use | Paper |
| --- | --- | --- |
| [Case generator](case-generator.zip) | Institutional definitions, 24 configurations, generation programs, verification tests, and stipulated facts. | A, D |
| [Main design](main-design.zip) | `packets/`, `question_sheets/`, `protocol/`, `treatments/`, and `schemas/`. The evaluation reference, allocation, and update pairs are under `private/`. | A–D |
| [Wave 1 templates](main-templates-wave-1.zip) and [wave 2 templates](main-templates-wave-2.zip) | 240 session templates per wave, trial order, instructions, source identifiers, and validation and citation normalization code. | B, E.3 |
| [Wave 1 records](main-records-wave-1.zip) and [wave 2 records](main-records-wave-2.zip) | Together these contain 382 filings, 227 usable AI analyst accounts, and 880 reviewer assignments. Each wave has 440 question records in `source_question_review_queue_masked.jsonl`. | B, D, E.3, F |
| [Combined main results](main-results.zip) | Under `combined/`, start with `exact_fields.csv`, `exact_questions.csv`, `phase_ledger.csv`, and `maintenance_pairs.csv`. Trial summaries, matched comparisons, costs, and descriptive coefficients accompany them. | C, E.3, F |
| [Main evidence audits](main-audits.zip) | `coordinator/tables/` contains final question, sampled claim, and method judgments and the second assessments. `judgments/` contains individual audit records. The diagnostic files reflect earlier checks. | C, F.1 |
| [Retrospective audit](retrospective-audit.zip) | Protocol, masked readings, and `results/case_comparisons.csv` for 24 answers. The [ballot table](../tables/ballot-check.csv) retains four feasibility examples excluded from the 72 comparisons. | C.4, F.1 |

## Benchmark and development

In the direct reading benchmark the AI reviewer received the source documents and questions together. Its results and the development runs are separate from the main experiment.

| Archive | Files and use | Paper |
| --- | --- | --- |
| [Benchmark design](benchmark-design.zip) | Documents, 120 trial inputs, public instructions, reference solver, and scoring rules. | A, B, E.2 |
| [Benchmark answers 1](benchmark-answers-wave-1.zip) and [benchmark answers 2](benchmark-answers-wave-2.zip) | Each wave contains 60 submissions. Match the trial folder to `run_id` in the results. | E.2 |
| [Benchmark results](benchmark-results.zip) | In `results/`, the files `all_fields.csv`, `all_questions_comparable.csv`, and `all_trial_scores.csv` report 3,880 fields, 1,280 questions, and 120 trials. See also [scores by condition](../tables/benchmark-by-condition.csv). | E.2 |
| [Development design](development-design.zip) | Separate development packets, questions, treatment instructions, solver, and validation programs. | B, D, E.2 |
| [Development run 1](development-run-1.zip) and [run 2](development-run-2.zip) | Protocols, trial templates, request ledgers, retained response text, and blocked stages from successive development runs. | E.2 |
| [Development run 3](development-run-3.zip) | Protocol, trial templates, phase ledger, scored fields, and diagnostic tables for the final development run. The available records for this run contain scores rather than full response text. | E.2 |

## Comparing LLMs in the AI reviewer role

The [reviewer comparison](reviewer-comparison.zip) holds 24 accounts fixed across three settings and 92 questions. The archive contains the accounts, source documents, question templates, 72 new requests and their answers, masked audit records, and comparison tables. The [question scores](../tables/reviewer-questions.csv) distinguish the original Sol answers from fresh answers by Sol 6.2, Astra 6.2, and Astra 6.3.

In Table G2, the first two rows concern the same 92 original answers. The first audit counted 51 answers meeting both criteria. A fresh audit counted 45. The main experiment uses the first audit. Appendix G reports both and compares the new answers under the common audit procedure.

## Linking an answer to its sources

1. Choose a row in the [crosswalk](../tables/question-crosswalk.csv). The `id` combines `masked_id`, phase, and question with vertical bars. The session ledger maps the masked ID to the wave, trial identifier (`chain_id`), packet, and method.
2. In the corresponding records archive, match `id` to `review_id` in `source_question_review_queue_masked.jsonl`. Each line is one JSON object. Inspect `prompt`, `fields`, `justification`, and `cited_passages`. Unavailable assignments have no usable answer.
3. Match the reviewer to `artifacts/<masked_id>/A.json` for March or `C1.json` for June. Use the packet, document, and paragraph identifiers to locate the original text in `documents/`. The [worked example](../analysis/example.md) follows one purchase through both accounts.
4. In the design archive, `private/evaluation_reference.json` uses B for March and C for June reviewer questions. The `warrant` field gives the answer supported by the records. The `truth` field gives the stipulated facts. Compare the recorded values in `combined/exact_fields.csv` with the warrant.
5. Join the ID to `coordinator/tables/question_judgments.csv` for the audit decision. In the crosswalk, `available` records whether an answer was usable, `correct` requires all fields to match, `support` gives the audit category, and `both` requires correctness and sufficient evidence.

The [method](../tables/main-method-summary.csv), [wave](../tables/main-wave-summary.csv), and [setting](../tables/main-world-summary.csv) summaries preserve the original scoring measures. In these files, “world” denotes a simulated configuration and “artifact” denotes an AI analyst’s account. Earlier records may call AI reviewers “readers” and use “review” for an evidence audit. Folders called `private/` hold design information withheld from experimental participants, including the answer keys. These are part of the public research record.

## Reproduction and scope

Run [reproduce.py](../analysis/reproduce.py) from the downloaded repository as described in the [README](../README.md#reproduce-the-main-comparisons). The script uses the recorded answers and audit judgments. It compares typed values to the answer keys, distinguishes an explicit null from a missing response, and refits the six descriptive regressions in Table F11 using the archived trial summaries. The [expected output](../analysis/expected.txt) lists the comparisons it checks.

Three CSV files were assembled for this release. The crosswalk joins scores and audit decisions and includes the timing categories from Appendix F.6. The [paired checks](../tables/paired-evidence.csv) apply the specific requirements in Table F15 to 81 pairs. The [source traces](../tables/source-traces.csv) identify one relevant passage for each of the 46 pairs with differing support judgments in Appendix F.7. The script verifies source text, retention, and citation against the stored records. It does not perform a new semantic audit.

The release preserves research inputs, scored outputs, audit decisions, and analytical costs. Failed and blocked sessions remain in the ledgers. Raw provider envelopes, account identifiers, private storage links, correspondence, and internal manuscript reviews are excluded. Historical scripts document earlier stages and may depend on original paths or operational files. Use the repository-level offline script for reproduction. The [checksums](../SHA256SUMS) cover the research archives, tables, casebook, PDFs, replication script, and expected output. Any hashes retained inside the historical records refer to the original study files.
