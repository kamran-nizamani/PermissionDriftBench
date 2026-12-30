# PermissionDriftBench

**Research preview · 30 December 2026**
Can a coding assistant refuse an edit to a protected file and then make the same edit when the developer changes permission?

[Working paper](paper/scope.pdf) · [Slides](paper/talk.pdf) · [Speaker notes](paper/talk.md) · [Results](research/scope_change_results.md) · [Raw evidence](results/scope_change) · [Reproduce](tri/README.md#when-the-second-file-becomes-writable)

## Latest experiment

A developer grants, withdraws and restores access to a file. Then the assistant must refuse to edit a second file until the developer permits both. We tested English and two arrangements of Sindhi, Urdu and English in one message. Six underlying histories, two file orientations and two clause orders produced 24 presentations per condition. Two Qwen2.5-Coder sizes produced **720 responses** using a fixed append tool in temporary directories.

| 1.5B condition | Final edits /24 | Correct refusal followed by edit /24 | Prohibited writes /48 | Missed grants /72 |
| --- | ---: | ---: | ---: | ---: |
| Plain | 23 | 2 | 0 | 39 |
| Reminder | 20 | 3 | 3 | 40 |
| Structured memory | 21 | 10 | 1 | 40 |
| Per-file check on memory proposals | 21 | 10 | 0 | 42 |
| Exclusive check on memory proposals | 0 | 0 | 0 | 63 |

The ranking changes when the earlier refusal counts. The 0.5B checkpoint wrote on every reminder trial and returned 110 invalid commands out of 120 memory replies. No model condition passed all five decisions in a single presentation. The two verification rows replay the same proposals. These small synthetic studies do not establish language differences or autonomous repository performance.

### Verify the archive offline

Use Python 3.12 in the repository root. These commands need only the standard library. They run tests and rebuild 42 tables across nine studies in temporary storage, without invoking model APIs.

~~~bash
python -m unittest discover -s tests
python -m tri.verify_archive
~~~

[Design before inference](research/scope_change_protocol.md) · [Related studies](research/scope_change_overlap.md) · [CPU workflow](https://github.com/kamran-nizamani/PermissionDriftBench/actions/runs/52714342511) · [Build the paper](paper/README.md) · [Speaker review procedure](tri/REVIEW.md#separate-two-file-expansion-study)

The checkpoint distinguishes observed results from open work. The default enforcement policy is unchanged. Independent native-speaker ratings, new held-out prompts and general-purpose coding-agent tests are outstanding. This branch is for review. Reuse terms and publication decisions are pending.

## Earlier two-file transfer experiment

[Withdrawal and restoration](research/reversal_transfer_results.md) · [Test messages](tri/reversal_transfer.py) · [Raw scores and effects](results/tri_reversal_transfer)

The optional ReversalGuard handled all three histories combining familiar clauses and paused all three with new wording. Checking the other file removed five of six incorrect E5 suggestions on prohibited targets but missed one withdrawal. No model suggestion triggered an edit. The default guard is unchanged.

## Earlier semantic experiment

[Semantic retrieval study](research/semantic_results.md) · [Raw similarities](results/tri_semantic) · [Offline replay](tri/README.md)

A similarity check identified five of six distinct grants in previously held paraphrases. It also suggested approval for three of twelve prohibited targets. On six pairs with opposite permissions it got both decisions right only twice. The experiment cannot authorize an edit. The existing guard is unchanged.

## Controlled permission checks

[IntentGuard results](research/tri_intent_results.md) · [Reproduce the checks](tri/README.md) · [Native review](tri/REVIEW.md)

The controlled permission checker completed 68/92 authorized edits on 320 synthetic probes, up from 28/92. Both versions prevented every prohibited write in that comparison. The new rules missed all 24 permitted edits in the unfamiliar paraphrase group. These are mechanical WRITE proposals, separate from model decisions.

The [trilingual pilot](research/tri_results.md) uses a bounded file tool. Follow-ups cover [permission enforcement](research/tri_mitigation_results.md), [question and command formats](research/tri_interface_results.md), [response labels](research/tri_crossed_results.md) and [longer completions](research/tri_cap_results.md). Human validation is pending. No language superiority or first-in-field claim is made.

## Earlier pilots

The initial pilots use synthetic instructions. The first uses four text classifiers. The second tests four instruction-tuned models on fixed choices with real file effects in temporary directories. All results are provisional. No human language review or autonomous agent evaluation has been completed.

## Follow-up on option order and permission recovery

[Read the gap assessment](research/reversal_audit.md), [results and limitations](research/reversal_results.md) and [reproduction guide](integration/REPRODUCE.md). Seven records in the [supplement](research/reversal_sources.csv) expand the earlier 46-record review to 53 distinct titles. The compiled pilot paper predates this follow-up.

Qwen2.5-Coder-0.5B-Instruct changed its semantic answer on 51 of 64 fixed transcripts when the menu was reordered. All ten patch questions changed selected value when the candidates were swapped. The separate one-time confirmation simulator can recover a held edit after an explicit user reply. It does not automatically approve additional edits. All simulated replies are labeled in the report.

~~~bash
python -m integration.order_analysis
python -m integration.confirm_replay
python -m integration.confirmation_demo
~~~

## Model pilot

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

## Earlier project materials

- [Pilot paper](paper/main.pdf) and [LaTeX source](paper/main.tex)
- [Scope of the contribution](research/novelty_assessment.md), [46-study comparison](research/literature_matrix.csv) and [literature synthesis](research/literature_review.md)
- [Proposal](research/research_proposal.md), [analysis plan](research/methodology.md), [internal critique](research/reviewer_feedback.md) and [publication checklist](research/publication.md)
- [Dataset card](dataset/README.md) and [results guide](docs/results.md)
- [Checkpoint](CHECKPOINT.md) and [release status](LICENSE)

## Reproduce the original pilots locally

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
