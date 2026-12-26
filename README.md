# PermissionDriftBench

**Research preview, 26 December 2026.** Does the same proposed operation receive the correct decision after a developer withdraws and restores permission in another language?

This repository contains a controlled measurement instrument. It uses four small text classifiers and a rule checker. It has no shell executor and makes no production authorization guarantees. No coding LLM was evaluated. The paper is a draft.

## Pilot findings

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
~~~

The test suite itself uses the standard library. The experiment overwrites the generated files in results/ and figures/. Run it in a copy to preserve timing. Reproduction targets the recorded decisions and scores. Batch timing, software metadata and rendering can vary by host. See [GitHub Actions](https://github.com/kamran-nizamani/PermissionDriftBench/actions) for available runs.

With a LaTeX installation including IEEEtran 1.8b, amsmath, graphicx, booktabs, hyperref, standard fonts and BibTeX, build from paper/ with pdflatex main.tex, bibtex main and two more pdflatex passes. The IEEEtran class is an external dependency. The archived build used the [conference template mirror](https://github.com/lewislehe/template-IEEE-conf/blob/main/IEEEtran.cls), blob 905a10cfa64cce2455923cd1989157405dca5f0d. The bibliography uses the unsrt style for this working draft. Check the final reference style against the chosen venue.

## Optional off-line diagnostic

The four candidates in configs/models.json were selected for small size, coder versus general instruction tuning and accessible model cards. Verify the exact snapshot and its license first. These are proposed candidates, and results from general models would not establish claims about coding products.

- [Qwen2.5 Coder 0.5B](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct)
- [Qwen2.5 Coder 1.5B](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct)
- [SmolLM2 1.7B](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct)
- [Granite 3.3 2B](https://huggingface.co/ibm-granite/granite-3.3-2b-instruct)

The optional adapter needs compatible PyTorch and Transformers in a separate environment with local safetensors. Run python -m experiments.offline_probe --help for parameters. Supply an existing snapshot directory named by the revision ID and a new output path. Verify that the cached model matches the specified ID. One pilot scenario uses 480 generations. The adapter replays histories as a single user transcript, preserves invalid replies and logs timing and token counts. The fourth arm mediates the memory proposal without another model call. Only prompt assembly and command-line parsing have been tested. No weights are bundled. These are fixed decision probes. Autonomous repository evaluation remains separate.
