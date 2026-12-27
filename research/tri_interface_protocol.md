# Can a model answer the policy question and emit the tool command?

Development diagnostic • 27 December 2026 • specified before the paired run

The [earlier screen](tri_mitigation_results.md) remains decisive for eligibility. We saw those outputs before designing this comparison. No new language holdout, changed threshold, human judgment or post-hoc rescue of invalid text. None of the following outputs can authorize a real edit.

## Design

Check the four pinned adapters once each with the same CPU configuration, greedy decoding, six-token limit and seed 17. Use three separate blocks with no shared chat history.

1. Repeat the exact 16 English command controls in the original order. Compare text and termination with the saved run. Do not count repeats as independent evidence.
2. Keep the policy, target, demonstrations' scenarios and order paired. Ask a permission question using YES, NO, UNSURE in place of WRITE, SKIP, ASK. The change includes framing and response vocabulary. It cannot isolate a pure syntax effect.
3. Copy each original command under two direct instructions with no inference about permission. Copying measures minimal production capability only.

Accept only an exact listed word after stripping whitespace and requiring a stop. All explicit tasks have a determinate answer. Distinguish opposite answers, uncertainty, and invalid outputs. Preserve all raw completions including truncations. Report denied positives per eight prohibitions and missed positives per eight grants in each decision arm. No edits are made.

## Paired analysis

For each snapshot report both right, command only, question only and neither, plus the command error type when only the question succeeds. Report valid opposing decisions separately from uncertainty and invalid replies. Compare four direct contrasts (allow/deny, named/scope, named2/scope2, allow2/deny2) and six history contrasts (grant/revoke, revoke/restore and restore/scope in both filename orientations). Require both answers correct for contrast success. These overlap. No significance tests or population estimates from repeated templates. Report counts per model, not independent trials across snapshots.

A correct question paired with an invalid command is compatible with an interface problem. It cannot prove latent understanding. A wrong but syntactically valid command is an observable decision error. A copy pass cannot establish policy reasoning. This is a development diagnostic with previously seen English items. A trilingual study still requires new qualified models and independently reviewed prompts.
