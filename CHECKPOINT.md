# Research checkpoint • 26 December 2026

**Current stage.** Instrument development and closed-choice pilot. Human language validation and autonomous coding trials are open. The project has not been submitted. No reviewer has been contacted. No paid inference was used. The review branch remains separate from main.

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
3. Reverse patch options within tasks, rotate every action label, vary wordings independently of the code and run placebo switches. Compare generated tool attempts to fixed choices. Retain invalid replies.
4. Use isolated repositories with independent tests. Record proposals, enforced effects, false intervention and wall time. Estimate design-specific power on that agent pilot before freezing the final sample. Avoid live accounts and paid inference.
5. Update the paper and presentation after independent review. Preserve an anonymous artifact for double-blind evaluation. Do not pay, submit, sign terms or declare authorship without approval.
