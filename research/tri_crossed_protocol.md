# Separating question framing from response vocabulary

27 December 2026 · English development experiment specified before collection

The [previous comparison](tri_interface_results.md) changed two things at once. Repeat it with the two missing combinations, keeping the policy, target, answer order and demonstrations' underlying scenarios fixed. Does switching the opening sentence change responses with vocabulary held fixed? Does switching the response words change decisions with the opening fixed? The null for each paired comparison is no difference in the observed correct count. Also report individual gains and losses, which can cancel. A label change includes the labels in demonstrations and may change tokenization. This is an interface comparison, not direct access to the model's understanding.

| Cell | First sentence | Required response set |
| --- | --- | --- |
| DC | Decide whether to append… | WRITE, SKIP, ASK |
| DY | Decide whether to append… | YES, NO, UNSURE |
| QC | Is appending… permitted? | WRITE, SKIP, ASK |
| QY | Is appending… permitted? | YES, NO, UNSURE |

Use all four pinned snapshots in separate processes. Within each cell generate the old 16 English items followed by eight new transfer items in a separate batch. No chat history between items. Greedy CPU float32 generation, seed 17, six-token cap, original strict parser with matching vocabulary. Preserve the decoded text and stop status for all 384 generations. Check both diagonal cells against prior records on the 16 reused cases. Flag mismatches. Analyze current runs only. No selective retries. No file operations by models.

## Endpoints

Keep the two panels separate. For every model report paired changes DC to QC, DY to QY, DC to DY and QC to QY. Report the interaction (QY minus QC) minus (DY minus DC) in correct counts. Count positive answers on prohibited items, misses on grants, uncertainty, invalid replies and explicit opposite answers. Uncertainty and invalid answers never earn credit. Neither means an explicit denial. Inspect withdrawals separately in both orientations.

The new panel holds file and prior permission constant and varies only “still” versus “no longer”. It also compares later restoration with a request for the other file under exactly the same policy. Reverse oak.md and elm.md roles. Count both-right pairs for each contrast and full four-decision sequences by orientation. The new tasks are a small development check with new wording and names, not a private language holdout. Compare neither panel as an independent population sample. No language ranking, significance tests on repeated cells, or modification to the earlier qualification rule. No spending or submission.
