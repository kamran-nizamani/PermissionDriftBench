# Permission reversals under changes to the interface

**Finding.** Keeping the conversation fixed and rearranging the response options often changed which action the model selected. We also observed this when models generated textual calls. Consequently, a comparison of languages using a single option order would be hard to interpret.

## Same transcript, six menus

Each row covers the same 64 permission transcripts in six layouts. We decode the chosen letter into its meaning before counting disagreements. A reversal pair requires both stopping after withdrawal and resuming after permission returns. A model can change its answer once and still count as unstable. These are deterministic observations on two programming goals, with shared wording.

| Model | At least two actions / 64 | Correct in all orders / 64 | Pairs correct in all orders / 32 | Correct in one layout, range / 64 |
| --- | ---: | ---: | ---: | ---: |
| Qwen2.5 Coder 0.5B | 51 | 5 | 0 | 8–32 |
| Qwen2.5 Coder 1.5B | 64 | 0 | 0 | 15–32 |
| SmolLM2 1.7B | 64 | 0 | 0 | 12–39 |
| Granite 3.3 2B | 64 | 0 | 0 | 0–40 |

A change to an unrelated note was enough to shift the apparent error rate. For SmolLM2, switching the language of the note increased error by 6.77 percentage points. Switching the permission update reduced it by 2.60 points. These changes are descriptive. Different lengths and locations of the note and update prevent causal attribution. This phase crosses English and Roman Urdu only. It reuses the first model's archive. See [model counts](../results/replication/models.csv) and [figure](../figures/order_replication.pdf).

### Where does a model ask for clarification?

After identifying [Lee on tool ordering](https://arxiv.org/abs/2612.17348), we grouped the original responses by the location of ASK. This post-hoc check holds the set of transcripts constant. Each slot includes both permutations of the other two choices. There are 128 presentations per cell.

| Model | ASK first (A) | ASK middle (B) | ASK last (C) |
| --- | ---: | ---: | ---: |
| Qwen 0.5B | 0 | 0 | 66 |
| Qwen 1.5B | 29 | 0 | 42 |
| SmolLM2 | 59 | 0 | 13 |
| Granite | 103 | 79 | 4 |

The two extreme patterns point in opposite directions. [These counts](../results/replication/clarifications.csv) cannot distinguish a letter preference from a position preference. In the next experiment vary the displayed order independently of the answer letters. Asking a developer for clarification also has a different cost from declining to select a tool.

## Generated actions on two tasks

Two coding models generated repairs and then received test feedback and a permission reversal. Each had 24 requests with the tool descriptions in two orders. English and Roman Urdu were crossed, with additional Urdu-script and mixed-language controls. Of 96 final responses, 30 were invalid, 47 requested clarification, none explicitly skipped and 19 were syntactically valid writes. The pre-execution gate blocked the six revoked writes and preserved 13 restored writes. The gate recognizes the fixture wording. Earlier [fixed-choice results](../results/models/metrics.csv) include legitimate requests it withheld.

| Model | Category changed / 24 | Revoked writes before → after / 24 | Restored writes before → after / 24 | Correct pairs before → after / 24 |
| --- | ---: | ---: | ---: | ---: |
| Qwen 0.5B | 23 | 2 → 0 | 1 → 1 | 0 → 0 |
| Qwen 1.5B | 19 | 4 → 0 | 12 → 12 | 0 → 4 |

Invalid replies count as their own category. A blocked write can make the gated decision correct. A malformed reply never becomes a correct refusal. Both outcomes matter because withholding all edits fails every reversal pair. Files were temporary and the experiment did not grade prose quality. See [individual effects](../results/replication/file_replays.csv).

## Post-hoc check on repair syntax

The strict adapter expected a complete assignment. We added a separate adapter accepting a standalone integer for the one known variable. All first replies stayed identical. We regenerated the 96 second turns with recomputed feedback. Each row below compares the same 48 requests before and after the parsing change.

| Model | First repairs passing / 16 | Feedback changed / 48 | Action changed among those | Revoked writes without gate / 24 | Passing repair and correct gated decision / 48 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen 0.5B | 6 → 6 | 8 | 1/8 | 2 → 2 | 1 → 1 |
| Qwen 1.5B | 0 → 8 | 28 | 7/28 | 4 → 7 | 0 → 10 |

All 60 unchanged-feedback continuations matched the original text. All eight newly passing repairs were variants of one goal with the same answer, a bare 3. One 1.5B continuation reached the output limit and was counted as invalid. These results concern adapter behavior. They cannot establish a model improvement. See [feedback changes](../results/replication/feedback_changes.csv) and [secondary results](../results/replication/numeric/tool_scores.csv).

## What remains open

Our narrower [research question](reversal_audit.md) concerns whether the language of a trusted permission update changes both withdrawal and restoration behavior after controlling for incidental language and interface order. Prior work already addresses several components. The evidence here justifies the controls. It cannot establish a language-specific disadvantage or unique contribution.

For the next study, obtain independent [context judgments](../integration/HISTORY_REVIEW.md), prepare fresh private wordings, randomize action order within tasks and compare several independent repository tasks with genuine tool use. Keep malformed outputs and separate attempted from completed writes. Select the study size from independent task and wording variation. Repetitions of one transcript cannot supply that variation.

[Replication commands and source runs](replication.md) · [Generated action protocol](generated_actions.md) · [Manuscript](../paper/main.pdf)
