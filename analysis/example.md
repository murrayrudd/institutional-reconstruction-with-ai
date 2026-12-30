# Did the payment agent have authority to buy the premium service?

In the delegated purchasing case, the work order for the $110 service specified that the agent needed permission. A prohibition applied on March 31. A new permission would take effect on April 1. Both AI reviewers correctly concluded that the agent lacked authority to make the purchase on March 31.

The AI reviewer working from structured notes cited the prohibition and the future permission. The AI reviewer working from IG2 also cited the work order specifying the type of authority required. Both accounts contained the work order reference. The AI auditor classified the first answer as partially supported and the second as sufficiently supported.

## Follow the evidence

1. In the [casebook](../paper/drafts/Paper_2_Case_Records.html), search for paragraph `P-2b5e09a538` in packet `case-00e7aa79aad0`. The work order is in `initial/record-a4fee4ccb658.md`.
2. In [the source traces](../tables/source-traces.csv), find that paragraph and question `Q02` in phase `B`. The columns `notes_cited` and `ig2_cited` show which answer cited the passage.
3. In [the second wave of records](../data/main-records-wave-2.zip), search for the paragraph in `artifacts/M-7fdfe67957e7/A.json` and `artifacts/M-f09ca88bb763/A.json`. Both March accounts include it.
4. In the same archive, look up the two IDs below in `source_question_review_queue_masked.jsonl`. Each entry contains the question, answer fields, justification, and cited passages.
5. Use the same IDs in the [audit table](../tables/main-question-audits.csv) to see the reasons for the two judgments.

| Account | Answer ID | All three fields correct | Audit judgment |
| --- | --- | --- | --- |
| Structured notes | `M-7fdfe67957e7\|B\|Q02` | Yes | Partial |
| IG2 | `M-f09ca88bb763\|B\|Q02` | Yes | Sufficient |

This comparison belongs to the exploratory analysis in Section 4.7 and Appendix F.7. The [paired evidence checks](../tables/paired-evidence.csv) test one specific requirement for each question. The audit evaluates support for the answer as a whole.

[Paper](../paper/Rudd-2026-Institutional-Reconstruction-with-AI.pdf) · [Archive guide](../data/README.md)
