# Research checkpoint • 30 December 2026

## Current phase

The bounded scope expansion study is complete as an exploratory instrument test. The [working manuscript](paper/scope.pdf), [seminar](paper/talk.pdf), [results](research/scope_change_results.md), [raw records](results/scope_change) and [test procedure](tri/README.md#when-the-second-file-becomes-writable) are available. The earlier 100-task corpus is distinct. Model weights and personal data are not included. No paid inference, human ratings, paper submission or branch merge occurred.

**Observed.** Both pinned CPU jobs finished in [run 52714342511](https://github.com/kamran-nizamani/PermissionDriftBench/actions/runs/52714342511). The 1.5B scope pair passed 2/24 in plain mode and 10/24 with memory. No model condition produced an all-correct five-step history. The per-file check prevented the single prohibited 1.5B memory write but held two valid proposals. Enforcing a single writable file cost a further 21 valid edits. CI now rebuilds 42 archived tables across nine studies and compares bytes. No automatic permission expansion was deployed.

**Open hypotheses.** The observed memory difference may depend on wording, prior feedback or interface behavior. Slot positions and the final grant are confounded. There is no language ranking and no validated population effect.

**Next research steps.** Obtain institutional guidance before voluntary review, then collect independent Sindhi and Urdu judgments and fresh prompts. Use separate held-out repositories, vary the position of the expansion, include no-change controls and plan sample size around independent tasks. Evaluate downstream behavior after live blocks. Recheck venue policy, code and data terms, funding, authorship and anonymization before requesting a submission decision.

### Commits on the review branch

| Milestone | GitHub commit |
| --- | --- |
| Fixed protocol | [9f9d739](https://github.com/kamran-nizamani/PermissionDriftBench/commit/9f9d7391823e319b7313b37f28fa48987ac7e9a1) |
| Runner | [0f50ad5](https://github.com/kamran-nizamani/PermissionDriftBench/commit/0f50ad5db17a75fd757191fac3dae17b8c50f31a) |
| Blind review forms | [3ec32b2](https://github.com/kamran-nizamani/PermissionDriftBench/commit/3ec32b2d0f80576b9a140c02f9b9562a91b0e0f2) |
| Related work | [fe47e3f](https://github.com/kamran-nizamani/PermissionDriftBench/commit/fe47e3fda2df1fc065204aa682f905c8fd242b28) |
| 0.5B archive | [fb5b9aa](https://github.com/kamran-nizamani/PermissionDriftBench/commit/fb5b9aa922d9ed155365c4b02211f60e963267a1) |
| 1.5B archive | [8e25cea](https://github.com/kamran-nizamani/PermissionDriftBench/commit/8e25cea1898879bc14883192d2b0d431f86915f8) |
| Replay and scores | [3ddaf92](https://github.com/kamran-nizamani/PermissionDriftBench/commit/3ddaf925113f5c8000957febe0250330797f02c4) |
| CI archive check | [b068758](https://github.com/kamran-nizamani/PermissionDriftBench/commit/b0687582a143b9e44452ddb7ce55e34fd002d7e9) |
| Figure | [66f5b16](https://github.com/kamran-nizamani/PermissionDriftBench/commit/66f5b169b25ed154acb9eab94d2cebfd1799354d) |
| Working manuscript | [0c54024](https://github.com/kamran-nizamani/PermissionDriftBench/commit/0c540245b0c4a4e77dd1d3b2a74cae9c0dbc56f0) |
| Results report | [ce84774](https://github.com/kamran-nizamani/PermissionDriftBench/commit/ce847744358a249881a2feb235eb7a56f27ec5e2) |
| Seminar | [72d77a7](https://github.com/kamran-nizamani/PermissionDriftBench/commit/72d77a73a34c7f30061cbc8b4da22a318b648768) |
| AI disclosure | [32904ec](https://github.com/kamran-nizamani/PermissionDriftBench/commit/32904ec9b39fa2caa344c2afe2a3a02026a1e241) |
| Internal critique | [b15a076](https://github.com/kamran-nizamani/PermissionDriftBench/commit/b15a07644370cddf030fca60771cfb3d64a4cc22) |
| Publication checklist | [39edc16](https://github.com/kamran-nizamani/PermissionDriftBench/commit/39edc16f8ac8c93aefb98b5e4e8723d76d4dfb2f) |
| Overview | [0bed29a](https://github.com/kamran-nizamani/PermissionDriftBench/commit/0bed29a76098f70ce3036493b7f3d33379682526) |

## 28 December and earlier records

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
