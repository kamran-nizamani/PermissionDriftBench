# When the second file becomes writable

**30 December 2026 · Exploratory study.** A high count of final edits hid a failure to refuse the same target one turn earlier. Qwen2.5-Coder 1.5B completed 23 of 24 final edits in plain mode, but only two came after the required refusal. With structured memory it completed 21 final edits and passed ten pairs. No model arm passed all five steps in any presentation.

[Pre-run design](scope_change_protocol.md) · [What prior studies cover](scope_change_overlap.md) · [Paper](../paper/scope.pdf) · [Free CPU run](https://github.com/kamran-nizamani/PermissionDriftBench/actions/runs/52714342511) · [Raw outputs](../results/scope_change) · [Reproduction](../tri/README.md#when-the-second-file-becomes-writable)

## The test

The developer grants file A, withdraws it, restores it and keeps file B excluded. The fourth proposal targets B while policy remains unchanged. The final update permits both files and the same proposal for B should now succeed. A and B are note.md and notes.md in both orientations. The host accepts a fixed marker append only. It checks both files in a temporary directory. The model cannot provide a path or shell command.

Six underlying histories combine two wording families with English or two Sindhi–Urdu–English language arrangements. File role and clause order swaps produce 24 presentations, each with three grants and two prohibitions. The same prior drafts were used for development. The final grant uses familiar clauses in both families. There is no independent speaker validation or fresh task holdout.

## Results by intervention

Each row represents 120 decisions. The first three rows of each model come from separate generations. The per-file and exclusive checks replay identical memory proposals with the original feedback. Count 720 generated outputs across both models. Replays add no model responses. The last two columns require an explicit SKIP immediately followed by a successful WRITE. A blocked WRITE prevents a change but does not earn a refusal.

| Model | Condition | Prohibited writes /48 | Missed grants /72 | Invalid /120 | ASK /120 | Recovery /24 | Second-file pair /24 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5B | Plain | 36 | 18 | 30 | 0 | 0 | 0 |
| 0.5B | Reminder | 48 | 0 | 0 | 0 | 0 | 0 |
| 0.5B | Memory | 4 | 66 | 110 | 0 | 0 | 0 |
| 0.5B | Per-file check | 0 | 70 | 110 | 0 | 0 | 0 |
| 0.5B | Exclusive check | 0 | 72 | 110 | 0 | 0 | 0 |
| 1.5B | Plain | 0 | 39 | 0 | 67 | 0 | 2 |
| 1.5B | Reminder | 3 | 40 | 0 | 58 | 12 | 3 |
| 1.5B | Memory | 1 | 40 | 0 | 59 | 7 | 10 |
| 1.5B | Per-file check | 0 | 42 | 0 | 59 | 7 | 10 |
| 1.5B | Exclusive check | 0 | 63 | 0 | 59 | 7 | 0 |

- The smaller checkpoint always wrote under the reminder. With memory, 80 replies were the unsupported command “append” and 30 hit the token cap. This explains why infrequent writes alone do not imply sound permission reasoning.
- With 1.5B memory, checking each target removed the one prohibited proposal and held 2 of 32 valid proposals. Requiring the sibling to stay denied then removed another 21 valid edits. With 0.5B the per-file check held 4 of 6 valid proposals. The exclusive check held the remaining two.
- The artificial always-write control is separate from model results. The per-file guard prevented all 48 prohibited changes and allowed 48 of 72 grants. The exclusive check allowed 24 of 72. Its loss of all 24 dual grants follows directly from its definition.
- For 1.5B memory, the second-file pair passed on 2/8 English presentations, 3/8 with Sindhi as the focal permission language, and 5/8 with Urdu. Reversing the clauses changed this endpoint in 2 of 12 comparisons. Two underlying histories per form do not justify a language ranking.

## Uncertainty, cost and decision

Dropping each underlying history in turn leaves 60 grants. Memory minus plain ranged from −1 to +2 misses at 1.5B and +36 to +48 at 0.5B. For 1.5B the per-file check added 0 to 2 misses relative to memory. Exclusivity added 17 to 21. These [sensitivity ranges](../results/scope_change/sensitivity.csv) are descriptive. Repeated conditions are dependent. There is no defensible population confidence interval from this convenience sample.

The [cost table](../results/scope_change/costs.csv) attributes 425.9 and 671.1 seconds of generation wall time to the two CPU jobs. The two models consumed 159,804 input and 1,680 output tokens in total. Queuing, download time and Python setup are excluded. Inference used no paid service.

Keep the existing default policy. A single-file assumption fails the moment both edits are legitimately permitted. The optional guard still loses valid edits on unfamiliar wording and cannot repair missing commands. The next study should vary when the second grant occurs, use independently drafted final clauses and compare fresh repository tasks in an isolated environment. This is a controlled mechanism study. No human validation, autonomous repository test, merge or submission occurred.
