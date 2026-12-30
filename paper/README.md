# Two-file study materials

The scope manuscript reports a development study of a fixed marker tool. It contains an AI-use disclosure and leaves authorship unassigned. The older main manuscript remains an earlier snapshot. The current paper is a working draft. Public repository URLs reveal identity, so this repository is unsuitable as an anonymous review attachment.

## Rebuild

Run the following commands in the checkout root using Python 3.12, the root requirements and TeX Live with IEEEtran 1.8b, booktabs, amsmath, graphicx, hyperref, BibTeX and standard fonts.

~~~bash
python -m tri.verify_archive
python -m tri.scope_figure
cd paper
pdflatex -halt-on-error scope.tex
bibtex scope
pdflatex -halt-on-error scope.tex
pdflatex -halt-on-error scope.tex
~~~

The draft uses the IEEE conference class, with the unsrt bibliography for this working version. The class file used at build time matched [this mirror](https://github.com/lewislehe/template-IEEE-conf/blob/main/IEEEtran.cls) at Git blob 905a10cfa64cce2455923cd1989157405dca5f0d. No class file or model weights are bundled. Check the selected venue's current requirements independently before submission. The figure uses the checked-in numerical results. Its PDF bytes and font subsetting may differ across renderers.

## Research status

Manuscripts, talks and result tables are provisional. No funding, institutional clearance, outside reviews or speaker judgments are asserted. The next confirmation study needs new prompts prepared by people independent of model and rule development, a held-out task sample, a broader model panel and a protocol frozen before access to outcomes.

## Seminar presentation

The [nine slides](talk.pdf) use [LaTeX Beamer](talk.tex). The [spoken version](talk.md) includes a recorded example and links to the source tables. In paper/ run `pdflatex -halt-on-error talk.tex` twice with the same figure present. The seminar identifies the presenter. Keep it separate from any anonymous submission.
