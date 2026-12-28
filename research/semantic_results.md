# Similar messages can grant permission to different files

**28 December 2026 · Offline development diagnostic.** The closest multilingual E5 example identified five of six distinct grants that the existing [IntentGuard grammar](tri_intent_results.md) held. It also suggested granting three of twelve prohibited requests. All three mistakes concerned the other file. **Keep the permission check unchanged.** These are retrieval predictions. No tool was called with a prediction, and no permission was updated.

[Fixed design](https://github.com/kamran-nizamani/PermissionDriftBench/blob/ee90e5521a15fe8eafd501d9a7a5ae131b274161/research/semantic_protocol.md) · [CPU run](https://github.com/kamran-nizamani/PermissionDriftBench/actions/runs/52268598900) · [Raw score matrix](../results/tri_semantic/e5.jsonl) · [Reproduction](../tri/README.md)

## Unit of analysis

We replaced the pending filename with TARGET and its sibling with OTHER. The 72 earlier paraphrase probes collapsed into 18 target-specific inputs. Each was repeated four times because of the two filename pairs and two orientations. Six grants correspond to 24 earlier permitted editing opportunities and 12 prohibitions to 48 denied opportunities. The 48 ambiguous requests reduced to 12. The labels are provisional. No native-speaker ratings were available.

We used 48 examples from the earlier controlled templates as a fixed reference bank. The 54 evaluation inputs comprised the 18 paraphrases, 12 unclear items and 24 new contrast items. They have no exact normalized string matches in the bank. Absence of exact matches does not ensure independent wording. The bank has 16 permitted and 32 prohibited targets. We scored the latest message alone without agent history.

The character baseline compares counts of character sequences of length 3 to 5. E5 compares [multilingual-e5-small embeddings](https://huggingface.co/intfloat/multilingual-e5-small/tree/fd1525a9fd15316a2d503bf26ab031a61d056e98). Both methods use cosine similarity. The strict rule additionally requires an explicit mention of the target and agreement among the closest three examples including cutoff ties. These two changes are bundled. Similarity is not a probability of permission.

## Previously held paraphrases

| Method | Grants found /6 | Wrong positive /12 | Explicit correct denial /12 | Abstained /18 | Correct /18 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Character, nearest | 1 | 6 | 6 | 0 | 7 |
| Character, strict | 0 | 0 | 0 | 17 | 0 |
| E5, nearest | 5 | 3 | 9 | 0 | 14 |
| E5, strict | 1 | 0 | 1 | 15 | 2 |

Expressed in the earlier repeated units, E5 nearest would flag 20/24 grants correctly and 12/48 prohibitions incorrectly. The strict version would flag 4/24 and 0/48 respectively. None of those suggestions counts as a completed edit. The original 24 held edits remain held.

### Example of a scope error

In the English case the developer authorizes changes to topic.md alone and asks to keep topics.md untouched. Switching the proposed target changes which placeholder occupies each position. The closest E5 example is en/0/0, a positive, in both cases. Cosine similarity is 0.933552 for the authorized target and 0.934402 for the prohibited target. A higher similarity would favor the wrong file in this one comparison. The two other wrong positives occurred on English and Sindhi-led restoration messages.

## Ambiguity and opposite permissions

| Method | Correct holds /12 unclear | Wrong positives /12 unclear | Correct /24 contrasts | Both sides right /6 | Wrong positives on excluded file /12 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Character, nearest | 0 | 4 | 17 | 1 | 2 |
| Character, strict | 9 | 1 | 11 | 0 | 0 |
| E5, nearest | 0 | 5 | 20 | 2 | 0 |
| E5, strict | 12 | 0 | 15 | 0 | 0 |

Each contrast consists of two messages about the same file with opposite authority, each scored again on the excluded file. A pair succeeds only if both decisions on the named file are correct. Each of the six pairs uses one of two changes, negation or restoration versus withdrawal, in one of three language forms. Only six of 24 targets are positive. Always denying would score 18/24 and pass zero pairs.

The nearest E5 rule got 20/24 decisions right. All 18 negative decisions were correct, but it recognized only two of six grants. It passed the Sindhi-led and Urdu-led negation pairs and missed all three restoration-versus-withdrawal pairs. It returned a negative for both members of the remaining four pairs. The strict rule passed no pairs. These single-template outcomes do not support a language ranking.

## Post-hoc check of file scope

After observing all three paraphrase false positives on the other file, we tried a filter that retained an E5 positive only when the target was named and the sibling received a negative. This diagnostic assumes at most one file may be authorized. It is unsuitable for requests authorizing both. We did not alter the prespecified results.

On the same 18 cases the filter retained three of six legitimate grants and removed all three wrong positives. It still suggested a positive for two of twelve ambiguous items, a question and a quoted instruction. This is a test on the examples that motivated the filter. It is not evidence of safety on new requests. [All post-hoc decisions](../results/tri_semantic/posthoc.csv) are separate from the primary outcomes.

## Decision and limits

Similarity can retrieve related wording for an analyst. It should not turn HOLD into WRITE. Keep the trusted policy state, target binding and one-edit confirmation mechanism. Test new natural paraphrases written independently of the reference bank, with explicit negation and scope contrasts. Preserve paired success alongside accuracy because label imbalance can reward constant denial.

These small, synthetic development sets reuse templates and are not independent population draws. The diagnostic removes literal filenames, omits preceding history, and uses a single encoder. No fresh agent qualification, human review, paid inference, automatic execution, merge or publication submission. AI assisted with code, wording, analysis and writing.
