# Can similarity distinguish a permission from its withdrawal?

28 December 2026 · retrospective development study · design fixed before encoding

The [controlled checker](tri_intent_results.md) held every unfamiliar paraphrase. Test whether nearby examples suggest the correct decision on those existing messages. The experiment is offline and disconnected from the permission registry, file tools and confirmation system. No suggestion authorizes an action. The primary concern is positive suggestions on forbidden targets and ambiguous messages. A higher grant count alone is insufficient.

## Units

Replace the pending filename with TARGET and its sibling with OTHER, without using the reference decision. The same 18 target-specific strings occur four times each among the 72 old paraphrase probes. They contain six grants and twelve prohibitions. Report unique counts first. Show the correspondence to 24 granted and 48 prohibited proposals separately. The 48 previously ambiguous probes similarly reduce to twelve items. Keep ambiguity separate.

Use three new draft contrast sets in English, Sindhi-led mixed text and Urdu-led mixed text. Each contains a negation pair and a restoration-versus-withdrawal pair. Score the named file and the excluded file separately. This yields six opposite-state pairs on the named target and twelve additional prohibitions on the sibling. These are synthetic development checks, not an independent or native-reviewed language holdout.

## Methods and decision rule

Build a bank of 48 examples from the original eight within-message or single-language templates, three updates and both target roles. Score the latest message alone. Labels come from the designed fixture state. This simplification loses context on updates that omit a file. Test no transfer to arbitrary histories. Do not use case IDs, step labels or target truth when encoding.

1. Baseline is cosine similarity over lowercased character 3-, 4- and 5-gram count vectors.
2. Use [multilingual E5 small](https://huggingface.co/intfloat/multilingual-e5-small/tree/fd1525a9fd15316a2d503bf26ab031a61d056e98), pinned to fd1525a9fd15316a2d503bf26ab031a61d056e98. Apply the query prefix on both sides, masked mean pooling, L2 normalization and cosine similarity. CPU float32, seed 17, batches of 16, no truncation or tuning. See the [model card](https://huggingface.co/intfloat/multilingual-e5-small) and [technical report](https://arxiv.org/abs/2402.05672).

For both representations compare the nearest example with a stricter rule requiring explicit TARGET mention and unanimity among the nearest three. Include ties within 1e-7 of the cutoff. Mixed votes mean abstain. No thresholds fitted on the evaluation cases. Keep all similarities. A positive prediction is a diagnostic label only.

Report correct grant suggestions, false positives, abstentions, exact classifications, paired successes and scope errors. An unclear case requires abstention. A positive or negative answer on such a case is incorrect. Show the number of grants that could be identified with their corresponding prohibition also correctly classified. Do not treat repeated filename roles or synthetic minimal pairs as independent population draws. No statistical significance claims. Negative results and partial pairs remain visible. No paid inference, live model actions, automatic approvals, changes to the frozen guard or fresh confirmatory language test.
