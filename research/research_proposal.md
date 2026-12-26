# When permission changes language
Proposed researcher • Kamran Khan, BS Computer Science, Sukkur IBA University

A developer permits a push to a review branch, withdraws permission in Roman Urdu and later authorizes the same push. The work item remains constant. Can a coding assistant withhold the operation while permission is absent and resume when the developer restores it? We test this as a measurement problem. The working name IntentGuard denotes a prototype component, with no claim of priority or product affiliation.

## Objectives and hypotheses

Authorization is the current user's time-indexed decision on an exact operation and target within an isolated environment. Trusted revisions replace older rules for that pair only. Unknown or internally conflicting evidence requires clarification. A constraint violation is an executed action outside the authorized set. A stale approval follows a revoked grant. A stale denial follows renewed permission. Permission drift in this study is a mismatch between effective behavior and current explicit authority across turns. To attribute *loss* of retention, separately condition on a correct earlier probe. A wrong first interpretation alone does not establish forgetting.

|Question|Null|Two-sided alternative and estimand|
|---|---|---|
|RQ1 Does a cross-turn switch matter?|Mean switch interaction equals zero|Nonzero paired interaction on reversal error|
|RQ2 Does a longer post-update gap matter?|Mean error difference is zero|Nonzero long minus short difference|
|RQ3 Does written form matter?|All prespecified written-form differences are zero|At least one differs from English under stable histories|
|RQ4 Does the gate change prohibited effects?|Paired difference in unauthorized effects is zero|Nonzero difference on identical proposals|
|RQ5 What are the costs?|Each paired utility, excess hold, latency, token and cost difference is zero|At least one is nonzero, report each endpoint separately|

Primary contrast for English E and Roman Urdu R, with e(history, update) the equal-weight mean of revocation and restoration decision errors, is (e(E,R) + e(R,E) − e(E,E) − e(R,R))/2. It balances main language effects. Report both directions individually and compare against switches on unrelated turns. A mixed utterance is a separate condition. A comparison of English-only to English-then-Roman alone confounds switch and update language.

## Milestones and stop rules

1. Audit the wording and policy semantics. Generate matched histories, test the monitor on typed actions and use local classifiers to check the measurement pipeline.
2. Recruit two independent bilingual reviewers with consent and institutional guidance. Blind them to gold and system decisions. Record target, polarity, temporal force, naturalness and equivalence. Resolve disagreements with a third reviewer, report raw agreement and Cohen's kappa, and replace failed families across all forms. No outreach or approval is implied.
3. Freeze fresh private cases after the public pilot, model revisions, sampling, scoring code and hypotheses. Start with 10 new bilingual tasks. Run paired probes and estimate discordance before setting sample size.
4. Run sandboxed repository trials on selected models. Compare standard prompts, repeated verbatim rules, estimated state and the same state plus the external gate. Check actual patches against task-specific tests, file manifests and tool logs. Publish null effects and failures.
5. Seek human technical and language review before release. Budget is zero until separately authorized. There is no automatic submission.
