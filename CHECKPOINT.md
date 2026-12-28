# Research checkpoint • 28 December 2026

**Current stage.** Instrument development and closed-choice pilot. Human language validation and autonomous coding trials are open. The project has not been submitted. No reviewer has been contacted. No paid inference was used. The review branch remains separate from main.

## Latest development diagnostic

[Paired transfer](research/reversal_transfer_results.md) followed the [semantic study](research/semantic_results.md). The optional rules were frozen at 660b824 before the new drafts at a012154. All three recombined histories passed the optional guard and none with new wording passed. The E5 sibling check retained a false permission during withdrawal. No change to the default policy. Preserve raw scores and temporary-file checks. Independent multilingual drafting and ratings remain outstanding. Reproduce with `python -m tri.reversal_transfer_report`.

## Follow-up checkpoint

- At [4ab2306](https://github.com/kamran-nizamani/PermissionDriftBench/commit/4ab23064bb174c0f89ab907b0534a916deec1342) we specified the six-menu diagnostic. The [pinned model job](https://github.com/kamran-nizamani/PermissionDriftBench/actions/runs/51971731830) completed 20 patch presentations and 384 permission presentations. On two program goals, 51/64 transcripts changed decision across menus. Keep the neutral-switch control for future work.
- At [552235d](https://github.com/kamran-nizamani/PermissionDriftBench/commit/552235df98dfae6e7a4d765ee4668140a070de45) we added six source records, a new one-time confirmation simulator and regression checks. No-response performance stayed at 42/97 valid proposals. Human approval rates are unknown.
- [Results](research/reversal_results.md) and the [recipe](integration/REPRODUCE.md) accompany the archived decisions. The old paper and deck remain earlier snapshots. The next empirical priority is a separate, human-validated set with unconstrained tool proposals. Additional models, Urdu-script and mixed controls are still needed for the new order diagnostic.
- A final search for permission withdrawal added P63 (53 distinct titles including the first matrix). The new deterministic audit separates dispatch, write success and changed content. The latest evidence is in the follow-up report. Check the [commit history](https://github.com/kamran-nizamani/PermissionDriftBench/commits/research/permission-reversals-v2) for the audit commit.

## Evidence and decisions

- The initial main snapshot (7c3d77a) includes a 46-record scoping review. Five records rely on index-only evidence. The provisional gap is the joint effect of history and update language on authorization reversals. Full texts and new studies need independent review.
- The first pilot used 30 of 100 synthetic tasks, 4,800 histories and 19,200 text-classifier decisions per arm. Three shared wording groups limit inference. A fresh checkout reproduced decisions, scores and paired contrasts. The rule-only baseline exceeded combined paired success.
- The [model pilot](https://github.com/kamran-nizamani/PermissionDriftBench/actions/runs/51939278639) at d558904 adds 10 separate fixed-patch tasks. The archive retains all 40 patch choices and 672 permission choices from four model snapshots. Each model has 120 primary permission decisions and 48 supplementary decisions. Each choice has a paired file-effect replay. Tests validate the records without downloading weights. No independent model rerun has been claimed.
- The [review kit](integration/REVIEW.md) at bf424e1 covers 206 language–clause combinations in two independent randomized forms. The workflow tests use artificial answers. No human scores are recorded.
- The updated manuscript, measurements and figures belong to this branch. See [commit history](https://github.com/kamran-nizamani/PermissionDriftBench/commits/research/permission-reversals-v2) and [CI](https://github.com/kamran-nizamani/PermissionDriftBench/actions). The earlier private presentation covers the first pilot only.

## Unresolved hypotheses

Language switching may help or hurt interpretation. The observed contrasts differ in sign, and wordings are paired with tasks. Denying all updates could eliminate unwanted writes without honoring legitimate changes. Existing results cannot establish forgetting, causal linguistic effects, industry-level reliability or deployment safety.

## Resume in order

1. Audit full texts, newer evidence, model terms and the selected venue's instructions. Consider a replication if the joint comparison is already available.
2. Obtain appropriate institutional guidance and consent before independent ratings. Check agreement, adjudicate disagreements, then validate equivalence in context on fresh private items.
3. Repeat the order and unrelated-note controls across more models and independent wordings. Compare generated tool attempts to fixed choices. Retain invalid replies.
4. Use isolated repositories with independent tests. Record proposals, enforced effects, false intervention and wall time. Estimate design-specific power on that agent pilot before freezing the final sample. Avoid live accounts and paid inference.
5. Update the paper and presentation after independent review. Preserve an anonymous artifact for double-blind evaluation. Do not pay, submit, sign terms or declare authorship without approval.
