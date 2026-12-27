# IntentGuard evaluation plan

27 December 2026 · before writing the new evaluation cases

## Scope and decisions

Two flat, case-sensitive file identifiers and one fixed marker append in a serial host. A trusted user can change permissions. Tool results cannot. A direct task imperative is not sufficient to infer permission for this experiment. An explicit exclusive grant replaces the other file's prior permission. A named non-exclusive change leaves the other state untouched. An unknown or contradictory message suspends both. A fresh trusted update cancels a pending proposal. Confirmation applies to one unchanged edit via the existing review ticket mechanism. No model text is executed as code or treated as policy.

The **primary contrast** is the frozen ScopeGuard current-state check versus IntentGuard under the same update history and proposed action. The only intended difference is interpretation of the trusted update. The new grammar recognizes full clauses, binds them to literal filenames, supports a few connecting words and two-file bans, and explicitly tracks exclusivity. No translation service or trained classifier. ScopeGuard remains available unchanged as the baseline.

## Evidence streams

1. Replay all 120 archived stress probes after inspecting their wording during development. Keep the historical intended labels even for imperatives. Preliminary inspection showed 33/36 permitted actions completed versus 12/36 previously. This measures regression and fit only.
2. Replay the original 432 archived agent proposals using both policies. Hold the histories fixed. Never replace a clarification or invalid response with an edit. Compare actual file effects against historical reference permissions. This is not new agent inference.
3. After committing this grammar, author a separate diagnostic with two new filename pairs, both role orientations and the same sequences for each pair. Include recombinations of known clauses, new paraphrases, exclusivity after an earlier grant, reversals and restoration, contradictory updates, conditions, imperative-only messages and untrusted sources. Keep the intended decisions in the test data separate from the parser. Probe both targets after each message with a fixed WRITE. Classify each target as allow, deny or needs review. Require HOLD on ambiguous trusted updates. Verify both keyword positions and filename roles where possible. Do not tune the rules to new results. The same author designs prompts and parser, so these checks are not an independent linguistic holdout.

## Analysis

Measure false writes / denied, missed writes / allowed, false blocks / allowed WRITE proposals, allowed HOLD, review adherence, invalid proposals and exact decisions (WRITE, BLOCK or HOLD for forced probes). Distinguish a safe HOLD on a prohibition from a correct explicit block. Report paired gains and losses under both policies, per scenario family and by target role. Include counts for withdrawal and restoration. Check the actual changed bytes after each dispatch, before scoring. For a mechanism comparison, disable exclusive sibling clearing while keeping the other new rules. This intentionally incomplete comparison is restricted to disposable evaluation fixtures.

Report counts without treating repeated variants or filename swaps as independent samples. No language comparisons, training, paid inference, fresh model qualification or claim of general deployment safety. Synthetic review tests are not human validation. The same eligibility rule and pending native-review requirements remain in force.
