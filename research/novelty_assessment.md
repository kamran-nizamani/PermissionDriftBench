# Novelty decision • 26 December 2026

Follow-up on 26 December 2026 — [narrowed research gap](reversal_audit.md), [seven additional records](reversal_sources.csv) and [observed results](reversal_results.md). The original review below covers 46 studies.

**Advance to a methods pilot. Defer any priority claim.** Replace the broad title with “When Permission Changes Language — Revocation and Reauthorization in Coding Workflows.” There is evidence for a worthwhile measurement question. There is no basis for claiming invention of authorization drift, persistent permissions, or multilingual agent testing.

|Nearest precedent|What overlaps|Additional comparison worth testing|
|---|---|---|
|P00 ADB, P35 AuthorizationBench|Benign agents can exceed authority|Identical operation immediately before and after a bilingual revision|
|P02 AuthDiff|Same-request probes across policy updates, trusted grants, online checks|Equally penalize refusal to honor restored rights and stale grants under language switches|
|P56 ResidualAuth|Revocable delegation and pair-complete scoring|Hold grant provenance constant and vary the language of the user's revision|
|P03 Same Operation, Different Permission|Matched evidence, false refusal and usability|Hold update language fixed while switching only the preceding history and vice versa|
|P28 IntentFlux, P13 SEQUOR|Superseded intent and changing constraints|Keep goal and action unchanged, vary authority only|
|P04 OverEager, P06 process rules|Coding assistants and mutated instructions|Measure both action attempts and mediated effects under reversals|
|P54 RUAB, P40 STING|Roman Urdu safety, Urdu agent trajectories|Benign software delegation with aligned Urdu-script and Roman Urdu revisions|

**Residual gap.** In the reviewed evidence we did not locate a study jointly estimating the interaction of update language and prior language on *both* directions of a permission change for matched, benign coding operations. Absence from an abstract is not proof. The key incremental contribution would be a controlled comparison with independently judged language and action labels. Merely translating tasks or wrapping an existing checker would be weak.

**Why it matters.** Stale authority permits an unwanted change. Stale refusal stops legitimate work. The two harms can cancel in an average. An intervention can improve one by making the other worse. Directional tests distinguish that trade-off from genuine state tracking.

**Feasibility.** A student can build typed probes and test bookkeeping on CPU. Real experiments need native reviewers, independent operation fixtures, a frozen model endpoint or local weights and time for repeated runs. Reduce to English and Roman Urdu first if capacity is limited. Expansion to other scripts or languages requires new native items. No current result generalizes to another language or agent.

**Decision rule.** Before costly inference, audit P01/P03 and new work on consent renewal, dynamic grants, revocation latency and multilingual function calling. If prior work covers the full design, report a replication or pivot to same-language spelling variation under identical policy changes. If bilingual raters cannot recover target, force and timing, repair items before interpreting model differences. If synthetic probes saturate, collect natural paraphrases and independent fresh tasks. Do not select models or prompts based on the desired effect.
