# Reading the pilot

The most informative comparison holds proposals fixed. On 3,840 revocations, latest-rule proposals include 1,680 incorrect approvals. The gate stops all of them. On 3,840 restored grants there are 960 missed approvals without the gate and 2,400 with it. The additional 1,440 are valid proposals redirected to ASK. No real changes occurred. The rules-only method gets 50% of reversal pairs entirely right versus 37.5% for the combined design.

Each trace row identifies a task, model, event, gap and language pair. Reconstruct the exact text with dataset.build.history(task, prior, update, event, gap). Gold comes from the event construction. The parsed column is the standalone rule checker. History, reminder, memory and last_only are classifier outputs. Guard mediates the memory output. Oracle_gate uses gold permission for the same mediation and is an upper-bound diagnostic for vetoes only. All non-ALLOW states prevent the simulated effect. Classifier votes can be wrong even if an effect is prevented.

The metrics CSV contains overall scores and marginal comparisons by update form, classifier and gap. Values are fractions. The standalone parser repeats identically across models. Precision, recall and F1 are macro averages. False intervention is conditional on a correct approval proposal. The confusion matrices have gold rows and predicted columns. The errors table reports failures of the combined system. Paired results contain exact sign-flip calculations and descriptive resampling intervals, with only three pilot wording groups. The empirical interval for gate minus memory can exclude zero even though the exact test gives p = .25. With three groups bootstrap coverage is unreliable.

## Figure captions

- architecture.pdf shows the two inputs to the simulated pre-action check.
- split.pdf counts scenarios by use. No held-out performance has been reported.
- reversals.pdf compares direction-specific mistakes on 3,840 probes per event and arm.
- ablation.pdf adds last-turn, rule-only and oracle controls.
- classifiers.pdf compares four latest-rule proxies, with 960 cases per direction and classifier.
- update.pdf groups guarded errors by update form across all histories. It cannot isolate a switch effect.
- gap.pdf compares the revoked approval rate across two distances. Lines connect measured endpoints only.
- confusion.pdf gives the guarded decision counts across the 19,200 rows.
- timing.pdf compares each classifier's latest-rule accuracy with seconds for its cached batch of distinct inputs across arms. These are single-run host timings, neither per-token prices nor deployment latency.

The use of classifier probes and repeated templates is intentional for pipeline testing. No ranking of languages or agent safety is supported.
