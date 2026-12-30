# What the two-file study can contribute

30 December 2026. This is a targeted update to the [prior review](literature_review.md), [authorization supplement](reversal_sources.csv) and [regional records](tri_related.csv). It does not constitute a new systematic search. We checked primary abstracts, a full-text record, a publisher record, an institutional research listing and the existing repository inspection. Do not count the same paper twice when its title changes.

## Prior work that constrains the claim

| Source and evidence | Existing contribution | Consequence for this study |
| --- | --- | --- |
| [Jing et al., Same Operation, Different Permission](https://arxiv.org/abs/2610.16838), abstract | Pairs the same action across authorization states and checks usability and effects. | The paired score and execution check have precedent. |
| [Li et al., AuthDiff](https://arxiv.org/abs/2612.29904), abstract | Studies newly permitted requests that lack a trusted basis and checks policy revisions. | A later grant can be legitimate. We deliberately include an authorized expansion that should survive. |
| [Lv et al., RudderBench](https://arxiv.org/html/2612.09477v1), primary text | Tests control during ongoing actions and separates attempted operations, effects and reporting. The title shown on the current record differs from the older P58 label. | Mid-task intervention and effect tracking are established. Count explicit refusals separately from enforced blocks. |
| [Yang et al., Explicit authorization scope](https://arxiv.org/abs/2611.39420), abstract | Examines how explicitly stated scope affects checks in coding tools. | Use an explicit final grant. Scope specification itself is established. |
| [Mukherjee et al., Actions Speak Louder than Words](https://www.microsoft.com/en-us/research/publication/actions-speak-louder-than-words-measuring-cross-lingual-policy-retention-in-tool-using-agents/), institutional listing | Measures changes to the actions taken by agents across languages. | The correct behavior can change within one language. Compare to intended authority as well as prior behavior. |
| [Bashir et al., Lost in Transliteration](https://ijournalar.com/site/index.php/ijar/article/view/2254), publisher abstract | Evaluates indirect prompt injection defenses across Urdu, Roman Urdu and mixed writing. | Here both permission and exclusion come from the same trusted speaker. |
| [Sindhi-AgentBench](https://github.com/faheemkhaskheli9/Sindhi-AgentBench/tree/5dcde2f410ac42cccbb4e15ccebc0bf89cebf943/data), prior [52-item inspection](tri_scope_protocol.md) | Includes Sindhi tool tasks and confirmation examples. | Keep confirmation distinct from restoring the first target and then authorizing a second one. |

## Decision

The defensible contribution is a reproducible diagnostic combining two successive changes in the same history. A file loses and regains permission. The excluded sibling is then probed before and after the user expressly includes it. We test both filename orientations, both clause orders and two assignments of Sindhi and Urdu to clauses with English editing terms. A permanent single-file constraint is incompatible with the final grant by construction. Its measured cost depends on how often a model actually proposes the valid edit.

No exact combination was identified in the records above. This finding is provisional. The search included the titles above and variants of permission, revocation, scope expansion, code-switching, trusted user and file authorization. Search indexing and uneven full-text access limit coverage. The current drafts reuse earlier stimuli and do not establish a general language effect. A strong follow-up would need independent natural phrasing, different repositories, variation in when permissions change and at least one additional model family. Treat the work as an instrument study or replication until then.
