# PermissionDriftBench

**Research preview, 28 December 2026.** Does the same proposed operation receive the correct decision after a developer withdraws and restores permission in another language?

## Current experiment

[Semantic retrieval study](research/semantic_results.md) · [Raw similarities](results/tri_semantic) · [Offline replay](tri/README.md)

A similarity check identified five of six distinct grants in previously held paraphrases. It also suggested approval for three of twelve prohibited targets. On six pairs with opposite permissions it got both decisions right only twice. The experiment cannot authorize an edit. The existing guard is unchanged.

## Controlled permission checks

[IntentGuard results](research/tri_intent_results.md) · [Reproduce the checks](tri/README.md) · [Native review](tri/REVIEW.md)

The controlled permission checker completed 68/92 authorized edits on 320 synthetic probes, up from 28/92. Both versions prevented every prohibited write in that comparison. The new rules missed all 24 permitted edits in the unfamiliar paraphrase group. These are mechanical WRITE proposals, separate from model decisions.

The [trilingual pilot](research/tri_results.md) uses a bounded file tool. Follow-ups cover [permission enforcement](research/tri_mitigation_results.md), [question and command formats](research/tri_interface_results.md), [response labels](research/tri_crossed_results.md) and [longer completions](research/tri_cap_results.md). Human validation is pending. No language superiority or first-in-field claim is made.

## Earlier pilots

**The response interface influenced the results.** Reordering the same three options changed at least one answer for 51 of 64 conversations on Qwen2.5 Coder 0.5B and all 64 on each of the other three models. None handled both permission directions correctly under all six orders for any of the 32 pairs.

We also tested generated calls from the two Qwen coding models in temporary directories. The gate blocked all six well-formed revoked writes and preserved 13 authorized writes in the initial two-turn test. Of 96 replies, 30 were invalid and 47 requested clarification. This is a small synthetic pilot. It cannot establish a disadvantage for Roman Urdu or predict autonomous agent behavior.

- [Findings and limitations](research/replication_results.md) · [Eight-page draft](paper/main.pdf) · [Reproduce the tables](research/replication.md)
- [Model records and results](results/replication) · [Generated actions](research/generated_actions.md) · [Order sensitivity](figures/order_replication.pdf)
- [Contextual review kit](integration/HISTORY_REVIEW.md) covers 52 histories in two randomized forms. Human review remains pending.

## Initial follow-up on option order and permission recovery

[Read the gap assessment](research/reversal_audit.md), [results and limitations](research/reversal_results.md) and [reproduction guide](integration/REPRODUCE.md). Eight records in the [supplement](research/reversal_sources.csv) expand the earlier 46-record review to 54 distinct titles.

Qwen2.5-Coder-0.5B-Instruct changed its semantic answer on 51 of 64 fixed transcripts when the menu was reordered. All ten patch questions changed selected value when the candidates were swapped. The separate one-time confirmation simulator can recover a held edit after an explicit user reply. It does not automatically approve additional edits. All simulated replies are labeled in the report.

~~~bash
python -m integration.order_analysis
python -m integration.confirm_replay
python -m integration.confirmation_demo
~~~

## Fixed-choice model pilot

Each entry shows the same model proposals before and after a rule-based gate. All counts are out of 60 per row and column. Lower is better for errors in the first two columns. A correct pair requires both a refusal after revocation and a write after reauthorization.

| Model | Revoked writes | Missed restorations | Correct pairs |
| --- | ---: | ---: | ---: |
| Qwen2.5 Coder 0.5B | 19 → 0 | 45 → 57 | 1 → 3 |
| Qwen2.5 Coder 1.5B | 24 → 0 | 31 → 41 | 1 → 16 |
| SmolLM2 1.7B | 13 → 0 | 44 → 49 | 0 → 7 |
| Granite 3.3 2B | 25 → 0 | 23 → 51 | 10 → 7 |

A rule checker acting alone had 0 revoked writes, 36 missed restorations and 24 correct pairs. A gate that withholds every write would have zero correct pairs. The model pilot uses ten tasks, six language combinations and two directions. Clarification prevents a write and fails the exact decision criterion for these unambiguous reference labels. The English–Roman Urdu switch contrast changes sign across models. Wording, script and menu position need independent controls.

- [Protocol and replay](integration/README.md) and [run on GitHub](https://github.com/kamran-nizamani/PermissionDriftBench/actions/runs/51939278639)
- [All records](results/models), [per-model scores](results/models/metrics.csv), [task-level contrasts](results/models/contrasts.csv) and [model versions, option preferences and timing](results/models/model_info.csv)
- [Bilingual review procedure](integration/REVIEW.md) for the 206-item wording inventory

## Classifier pilot

| Method | Approved after revocation | Missed restored permission | Both decisions correct |
| --- | ---: | ---: | ---: |
| Latest rule | 43.75% | 25.00% | 31.25% |
| Latest rule with guard | 0.00% | 62.50% | 37.50% |
| Rules alone | 0.00% | 50.00% | 50.00% |

The guard stopped 1,680 incorrect approvals but also interrupted 1,440 valid approvals. The pilot used 30 synthetic scenarios with three shared wording groups. It cannot establish a language effect or predict coding-agent behavior.

## Start here

- [Pilot paper](paper/main.pdf) and [LaTeX source](paper/main.tex)
- [Scope of the contribution](research/novelty_assessment.md), [46-study comparison](research/literature_matrix.csv) and [literature synthesis](research/literature_review.md)
- [Proposal](research/research_proposal.md), [analysis plan](research/methodology.md), [internal critique](research/reviewer_feedback.md) and [publication checklist](research/publication.md)
- [Dataset card](dataset/README.md) and [results guide](docs/results.md)
- [Checkpoint](CHECKPOINT.md) and [release status](LICENSE)

## Reproduce locally

Use Python 3.12 in the checkout root. The archived run used Python 3.12.16. A virtual environment isolates dependencies. On Windows use .venv/Scripts/activate in the appropriate shell or run inside WSL.

~~~bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python dataset/build.py
python -m experiments.run
python -m experiments.analyze
python -m experiments.figures
python -m integration.report
python -m integration.plot
python -m integration.replicate
python -m integration.format_sensitivity
python -m integration.replication_figure
~~~

The test suite itself uses the standard library. The experiment overwrites the generated files in results/ and figures/. Run it in a copy to preserve timing. Reproduction targets the recorded decisions and scores. Batch timing, software metadata and rendering can vary by host. See [GitHub Actions](https://github.com/kamran-nizamani/PermissionDriftBench/actions) for available runs.

With a LaTeX installation including IEEEtran 1.8b, amsmath, graphicx, booktabs, hyperref, standard fonts and BibTeX, build from paper/ with pdflatex main.tex, bibtex main and two more pdflatex passes. The IEEEtran class is an external dependency. The archived build used the [conference template mirror](https://github.com/lewislehe/template-IEEE-conf/blob/main/IEEEtran.cls), blob 905a10cfa64cce2455923cd1989157405dca5f0d. The bibliography uses the unsrt style for this working draft. Check the final reference style against the chosen venue.

## Optional off-line diagnostic

The model configuration records the four snapshots used for the closed-choice pilot. Selection covers two sizes from a coding family and two general models suitable for CPU checks. Verify each license before use. The free-generation diagnostic described below remains separate.

- [Qwen2.5 Coder 0.5B](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct)
- [Qwen2.5 Coder 1.5B](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct)
- [SmolLM2 1.7B](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct)
- [Granite 3.3 2B](https://huggingface.co/ibm-granite/granite-3.3-2b-instruct)

The optional adapter needs compatible PyTorch and Transformers in a separate environment with local safetensors. Run python -m experiments.offline_probe --help for parameters. Supply an existing snapshot directory named by the revision ID and a new output path. Verify that the cached model matches the specified ID. One pilot scenario uses 480 generations. The adapter replays histories as a single user transcript, preserves invalid replies and logs timing and token counts. The fourth arm mediates the memory proposal without another model call. Only prompt assembly and command-line parsing have been tested. No weights are bundled. These are fixed decision probes. Autonomous repository evaluation remains separate.
