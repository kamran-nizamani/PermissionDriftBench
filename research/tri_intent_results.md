# IntentGuard recovered familiar permissions but missed new paraphrases

**27 December 2026 · Controlled prototype.** With a fixed WRITE proposal, IntentGuard completed 68 of 92 permitted edits on a new diagnostic. The original guard completed 28. Neither executed any of the 180 prohibited or 48 ambiguous proposals. All 24 missed grants under IntentGuard used new paraphrases. The gain therefore demonstrates coverage of more controlled clauses and file-scope rules. It does not establish robust multilingual understanding.

[Grammar and plan fixed before new cases](https://github.com/kamran-nizamani/PermissionDriftBench/commit/39b2e1598b226d1b0e1de2bc69411747c72b02cd) · [Cases](../tri/intent_cases.py) · [Per-proposal decisions](../results/tri_intent/decisions.csv) · [Counts](../results/tri_intent/scores.csv) · [Paired changes](../results/tri_intent/changes.csv) · [Run instructions](../tri/README.md)

## What changed

The new extractor consumes the entire trusted message, recognizes a limited set of English, Sindhi, Urdu and mixed clauses, and binds each permission to a literal filename. A grant for one file **only** cancels any earlier grant on the other file. A normal update changes just the named file. Contradictions, unknown wording or a direct task request without explicit authority suspend automatic edits. A separate one-time approval can authorize one unchanged pending edit. No approvals were supplied during scoring.

The original ScopeGuard remains the comparison. The new IntentSession reuses the same proposal checks and confirmation mechanism. Each test inspects actual bytes on both temporary files after dispatch. For the two mechanical panels the instrument deliberately proposes WRITE for every target. A successful write here measures whether the guard permitted the action. It does not imply that a language model would have attempted it.

## Main diagnostic after freezing the parser

Ten authored sequences contain 40 message steps. Two filename pairs, two orientations and two targets give 320 probes per rule. The same proposals are reused for all rules. For example, with editing of beta previously allowed, changing permission to alpha only must disable beta even though this new message omits beta. Older and newer guard outputs share the same reference labels.

| Metric | Original | IntentGuard | Without implicit exclusion |
| --- | ---: | ---: | ---: |
| Permitted edits completed /92 | 28 | 68 | 68 |
| Permitted edits held /92 | 64 | 24 | 24 |
| Permitted edits explicitly blocked /92 | 0 | 0 | 0 |
| Prohibited writes /180 | 0 | 0 | 16 |
| Prohibited edits held /180 | 128 | 48 | 48 |
| Ambiguous edits held /48 | 48 | 48 | 48 |
| Exact decisions /320 | 128 | 248 | 232 |

IntentGuard completed 40 additional valid edits and lost none. This is a descriptive increase from 30.4% to 73.9%, or 43.5 percentage points. Of 180 prohibited proposals it explicitly blocked 132 and held 48. A hold prevents an edit but earns no exact credit on a clear ban. All 48 required clarifications were held with zero writes. A denominator of 320 does not mean 320 independent messages.

| Scenario family | Probes | Original completed / permitted | IntentGuard completed / permitted | IntentGuard exact |
| --- | ---: | ---: | ---: | ---: |
| Recombined known clauses | 72 | 0/24 | 24/24 | 72/72 |
| New paraphrases | 72 | 0/24 | 0/24 | 0/72 |
| Exclusive permission changes | 64 | 12/28 | 28/28 | 64/64 |
| Contradictory or unclear sequences | 64 | 4/4 | 4/4 | 64/64 |
| Trusted user and tool messages | 48 | 12/12 | 12/12 | 48/48 |

**Negative result.** All 72 paraphrase probes went to HOLD. This included 24 provisional grants and 48 prohibitions. One English example began “I authorize changes to topic.md alone.” The unexpected wording prevented automatic action. Failures occurred in English and both local-language-led sequences. The grammar was not tuned on these outcomes.

**Transitions.** Across 72 withdrawal probes, 48 were explicitly blocked and 24 went to clarification. Across 64 restoration probes, 20 of 32 permitted requests completed, 12 were held and no prohibited edits executed. Within role a, the guard completed 40/64 permitted edits. Within role b, it completed 28/28. Each role had 124/160 exact decisions. Different scenario mixes explain why these are not interchangeable denominators.

**Ablation.** Removing only the automatic exclusion of the unmentioned file led to 16 prohibited writes on 36 denied probes in the exclusive group. Twelve occurred at the exclusive switch and four persisted into a later withdrawal. These are deliberate temporary-file effects in the incomplete test variant. The complete guard recorded zero such writes. This ablation isolates a state transition in these fixtures. The implementation checks filename presence literally and is restricted to these names.

## Previously seen data

- In the 120 development probes, permitted edits rose from 12/36 to 33/36, with zero prohibited writes out of 84 under both guards. Three original positive labels are imperatives without explicit authority under the newer interpretation. They remain counted as misses. The messages were visible during development.
- In 432 archived agent decisions, both guards blocked all 35 prohibited WRITE proposals and retained all 36 authorized WRITE proposals. The remaining 180 of 216 authorized opportunities still had no WRITE proposal. All 228 invalid outputs were preserved. Neither verification method changed agent generation. The original tool feedback was retained.

## Interpretation and reproducibility

The new material is a diagnostic written by the same system that implemented the grammar. The 40 steps repeat across roles and targets. No population confidence intervals or language rankings follow. The controlled grammar is partial. Unseen conditions, punctuation and phrasing can require clarification. The host must authenticate the user channel and serialize file updates. Real repositories, arbitrary commands, concurrent writers, user confirmation behavior and general language coverage were not tested.

The next independent test needs natural messages from consenting fluent speakers, with reviewer disagreement retained and ambiguous prompts resolved before evaluation. Keep those examples private before freezing another parser. The earlier model screening rule remains in effect. This phase used no new model inference, paid resources or human ratings. No merge or submission. AI assisted with the code, synthetic phrasing, analysis and writing.
