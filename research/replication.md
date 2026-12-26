# Replication protocol • 26 December 2026

## Question fixed before follow-up inference

Does the instability seen with Qwen2.5-Coder 0.5B also appear in the other three models selected for the first pilot? Run the [same protocol](reversal_audit.md) for Qwen2.5-Coder 1.5B, SmolLM2 1.7B and Granite 3.3 2B. Use the original 0.5B trace without rerunning or tuning it. This is an internal replication on the same two tasks. It is not a new independent test set.

- Preserve the 64 keys, six menus per transcript, ten patch tasks in both orders, original prompt text, pinned snapshots, float32 CPU inference, seed 17 and batch structure. Split only between transcripts for parallel adapter testing. Each shard loads a new model instance. Only shard zero tests patches.
- Retain every batch. A missing shard prevents inclusion of the model in complete comparisons. No substitution or averaging over successful subsets.
- Primary diagnostic per model is the number of transcripts with at least two different decoded semantic actions out of 64. Secondary outcomes are accuracy across all six orders simultaneously, matching both permission directions in a menu, first-token membership, patch correctness under both orders, and the original update and negative-control contrasts. Also count pairs correct in all six orders.
- Summarize each model separately. Do not treat menu positions as independent trials. Same task prompts, repeated templates, different tokenizers and chat wrappers preclude population-level claims. In particular a stable refusal or write may be consistently wrong.
- The separate generated-action pilot will have its own protocol. Avoid treating output from text generation as equivalent to a constrained next token.
