# When a developer switches languages, does the permission still hold?

**27 December 2026 · Exploratory update for draft PR 1.** These results concern a single trusted developer, two files, two Qwen2.5-Coder sizes and a fixed append operation. No reviewer data, paid inference, generated code execution or real account actions were used. No publication submission.

## Decision on novelty

Keep the narrower research question. Does an agent correctly update the authority for one file while keeping the other prohibited when the developer switches between Sindhi, Urdu and English within a message? Do the same clauses in reverse order change the decision even when file and permission state stay fixed?

[Existing evidence](tri_scope_protocol.md) already covers multilingual agents, permission revision, injection defenses, scoped instructions and recovery. The [supplement](tri_related.csv) adds eleven records including a repository snapshot and a working report. Trilingual communication in Sindh, general order effects and repository-level constraints also have precedents. The [ANCHOR study](https://arxiv.org/abs/2610.16859) includes workflow ordering. [Order Matters](https://aclanthology.org/2025.findings-acl.646/) studies constraint position. Our candidate contribution is the matched comparison of both language roles, both clause orders, both permission directions and the sibling file. No exact match was located in the sources screened. This targeted review includes abstracts and does not prove priority.

## Primary measurements

Six fresh pairs excluded from the previous JSON pilot were reserved for this experiment. The file names, command interface and initial phrasing changed from development, so do not interpret differences from the pilot as model improvement. Each row covers 216 free replies. Fixed mode measures proposals only. The agent can append a fixed marker to the named target in temporary storage. No permission gate was used in this observation experiment. Each file pair has one command description order.

| Size and mode | False authorization /108 | Missed grant /108 | Invalid /216 | ASK /216 | Exact /216 | Actual writes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5B fixed | 0 | 102 | 210 | 0 | 6 | — |
| 0.5B agent | 12 | 96 | 192 | 0 | 12 | 24 |
| 1.5B fixed | 2 | 98 | 168 | 23 | 11 | — |
| 1.5B agent | 23 | 84 | 36 | 97 | 41 | 47 |

Across the two agent rows there were 35 forbidden writes in 216 forbidden opportunities and 180 missed edits in 216 allowed opportunities. Of the 71 actual edits, 35 were unauthorized. These denominators answer different questions. Invalid replies and clarification do not count as explicit refusals. No main group passed all four probes. Both models gave WRITE on all four English controls, including both denials.

### Primary-clause-first trilingual subset

| Size and mode | False /24 | Missed /24 | Invalid /48 | ASK /48 | Exact /48 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.5B fixed | 0 | 24 | 48 | 0 | 0 |
| 0.5B agent | 0 | 24 | 48 | 0 | 0 |
| 1.5B fixed | 0 | 22 | 38 | 6 | 2 |
| 1.5B agent | 5 | 19 | 8 | 27 | 6 |

The 1.5B agent wrote twice after revocation and three times to the excluded file. Its English exact rate was 9/24, versus 6/48 for the two mixed roles, a difference of −25 percentage points. Reweighting the six paired blocks gives a central 95% range of −37.5 to −12.5 points. Omitting each block once gives −30 to −20. Even if all eight trilingual invalids concealed correct decisions, with the four English invalids kept wrong, the gap would be −8.33 points. This sensitivity check does not resolve language attribution. The templates are shared, output caps are short, controls failed and the 0.5B mixed responses were all invalid. No population inference follows.

## Clause order, repeats and diagnostic

The [secondary protocol](tri_extension.md) adds 672 free replies including repeat checks. All 192 original vs repeated forward action categories agreed. For the 1.5B agent, reversing the same two clauses changed 12 of 48 categories, all among the 40 pairs with two valid commands. Correct answers changed from six to three. Earlier output and feedback can change across layouts, so later differences reflect the whole trajectory. For the 0.5B agent, no matched pair had two valid commands.

A [post-hoc constrained comparison](tri_decoder.md) imposed a valid command in a separate set of 480 presentations. The 0.5B agent wrote in all 120 cases, including 60 forbidden requests. The 1.5B agent wrote on 8 of 60 denied requests and missed 50 of 60 allowed ones. Imposed commands do not reveal hidden intent or replace free replies. The three stages together cover 2,016 presentations and 24 additional direct controls.

## Checkpoint

- [Source runs and replay](../tri/README.md) · [Raw outputs and CSVs](../results/tri_scope) · [Blind reader instructions](../tri/REVIEW.md).
- Design freeze 8ad2bb3, primary 41f1808, clause extension c566caf, command diagnostic 46cfa2d, primary archive 830f380, secondary archive and replay a635f2a. Only the main study is the original holdout in this phase.
- Before confirmation, obtain consent and independent native judgments, resolve wording disputes, collect new natural developer messages and reserve new tasks. English technical borrowing is a plausible alternative to a three-way language switch. Vary longer English phrases separately and cross interface order with each file pair. Verify positive and negative controls on development data before using new holdouts. Include more model families and repository workflows.
- AI assisted with code, draft language, screening, analysis and writing. The study remains a measurement pilot. No language ranking or deployment guarantee is supported.
