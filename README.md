# JKU thesis drafts

This repository holds the drafts of the master thesis about Lizard on Llama-3.2-1B. The thesis is about the work in [`mahdikhashan/lizard-in-lolcats`](https://github.com/mahdikhashan/lizard-in-lolcats) (the LoLCATs pipeline) and [`mahdikhashan/lizard-reproduction`](https://github.com/mahdikhashan/lizard-reproduction) (the reference pipeline). The files came from the folder `docs/thesis` of `mahdikhashan/jku-thesis-docs`, with their history.

| File | Contents |
|---|---|
| [Latest release](https://github.com/mahdikhashan/jku-thesis-drafts/releases/latest) | The PDF of the latest revision: the main text in 10 chapters, the front matter and appendix A (Story Summary) |
| [`CHANGELOG.md`](CHANGELOG.md) | The guideline for agents and the list of changes |
| [`outline.md`](outline.md) | The base outline with the sources of each section |
| [`src/`](src/) | The LaTeX source, the JKU template files, the plot script, the plot data and the analysis tools |
| [`.github/`](.github/) | The release workflow |
| [`.claude/skills/asd-ste100/`](.claude/skills/asd-ste100/) | The ASD-STE100 skill with the linter that `make lint` uses for the documents of the repository (copy from `mahdikhashan/lizard-in-lolcats`, MIT license) |

## Pipeline

1. The author writes a detailed issue for each change.
2. An agent fixes the issue, runs the checks and opens a pull request. No workflow runs on pull requests or merges.
3. The author merges the pull request.
4. The author starts the workflow "Release thesis" by hand. It publishes the PDF with the revision date, for example "October 11, 2026".

[`CHANGELOG.md`](CHANGELOG.md) gives the details and the rules for agents.

## Layout

The thesis uses the [JKU LaTeX thesis template](https://github.com/michaelroland/jku-templates-report-latex) by Michael Roland (commit `080904c`). The template sets the title page, the fonts and the colors.

- The structure, the layout and the language follow the reference thesis "Direct prediction of retinal layer boundaries in OCT images" (D. Lörinczy, JKU 2022). The thesis has 10 chapters and one appendix. The chapters follow the supervisor's feedback of December 2026.
- The headings, the captions, the tables and the page head use Latin Modern Roman. The text uses Latin Modern Sans with indented paragraphs. Each page head has the chapter title and a rule.
- The references use the style `trad-plain` of `biblatex-trad`: numbers in the order of the authors, as in BibTeX `plain`.

- `src/jkureport.sty`, `src/ACM-Reference-Format.*`, `src/fonts/` and `src/logos/` are copies of the template files without changes. The thesis does not use `ACM-Reference-Format.*` now.
- The template files are under the Mozilla Public License 2.0 ([`src/JKU-TEMPLATE-LICENSE.txt`](src/JKU-TEMPLATE-LICENSE.txt)).
- The text, the headings, the code and the formulas use Latin Modern from TeX Live: Sans, Mono, Roman (text in formulas) and Math. These are the fonts of the JKU theses that the author gave as references.
- The title and the JKU name on the title page use Public Sans from the template. The template fonts are in `src/fonts/`, each with its license file.
- The thesis uses the gray JKU color scheme of the template. The template option `TNF` gives the blue color scheme of the Faculty of Engineering and Natural Sciences.
- The plots use the colors of the template and Latin Modern Sans.

## Build

The build needs TeX Live with XeLaTeX, biber and `latexmk`. On Debian or Ubuntu, `sudo bash src/tools/install-deps.sh` installs them. The plots need Python 3 with matplotlib and numpy.

```bash
cd src
make figures PLOTPY=python3        # draws the new plots into figures/
make                               # builds thesis.pdf and copies it to the repository root
make check                         # checks the LaTeX log
make lint                          # checks README, CHANGELOG and outline with the ASD-STE100 linter
```

The revision in the PDF is the date of the build. To set it, use for example `make REVISION="October 11, 2026" REVISION_DATE=2026-10-11`.

## Sources

- The text uses only the [project notes](https://github.com/mahdikhashan/jku-thesis-docs/blob/main/docs/README.md) in `docs/` of `mahdikhashan/jku-thesis-docs` and the pull requests of `mahdikhashan/lizard-in-lolcats` and `mahdikhashan/jku-thesis`.
- The results of the reference pipeline come from the runs that the author gave on 2026-10-25, 2026-10-30 and 2026-10-31. The runs use the configs `configs/lizard-1b-mse1000.yaml` (PyTorch code) and `configs/lizard-1b-mse1000-triton.yaml` (Triton kernels) of `mahdikhashan/lizard-reproduction`. [Document 23](https://github.com/mahdikhashan/jku-thesis-docs/blob/main/docs/lizard-reproduction.md), [document 24](https://github.com/mahdikhashan/jku-thesis-docs/blob/main/docs/lizard-reproduction-kernels.md), [document 25](https://github.com/mahdikhashan/jku-thesis-docs/blob/main/docs/lizard-reproduction-kernels-implementation.md) and [document 26](https://github.com/mahdikhashan/jku-thesis-docs/blob/main/docs/lizard-reproduction-xai.md) of the notes record these results.
- The new plots take their numbers from the notes and from this evaluation. Each data block in `src/plots/make_plots.py` names its source.
- The four redrawn XAI plots read copies of the JSON files of `docs/experiments/` in `mahdikhashan/jku-thesis-docs`. The copies are in `src/data/experiments/`.
- The two stage figures are copies of images in `docs/figures/` of `mahdikhashan/jku-thesis-docs`. The copies are in `src/figures/`.
- The plots of the reference pipeline read the results of `mahdikhashan/lizard-reproduction`. `src/data/reference/` has the evaluations of the PyTorch and the Triton models and their teacher. `src/data/experiments/*/reference_*.json` has the XAI results of `src/xai.py`.
- `src/data/reference/curves.json` has the training losses of the four runs of the reference pipeline from W&B. `src/data/reference/gates.json` has the gate of each layer of the reference models.
- The plot of the kernel speed takes its numbers from the benchmark in [document 24](https://github.com/mahdikhashan/jku-thesis-docs/blob/main/docs/lizard-reproduction-kernels.md).
- `src/data/attention_layers.json` has the TV distance and the window share of each layer for eight checkpoints. `src/data/attention_weights_head0.json` has the attention weights of head 0 for the teacher and for the same eight checkpoints. Figure 4.2 reads it. The four LoLCATs checkpoints come from `scripts/attention_weights.py` of `mahdikhashan/lizard-in-lolcats`, and the four reference checkpoints from `src/xai.py` of `mahdikhashan/lizard-reproduction`.
- `src/data/mmlu_per_subject.csv` has the MMLU accuracy of each subject. The values of the teacher and of `window_rope` come from the answer files of the full MMLU run. The values of the first Lizard model come from [document 7](https://github.com/mahdikhashan/jku-thesis-docs/blob/main/docs/07-results.md).
- ARC-Challenge (36.1) and HellaSwag (60.7) of `window_rope` (`acc_norm`) come from the evaluation of 2026-10-11. Pull request mahdikhashan/lizard-in-lolcats#93 adds them to the notes.

## Status

The draft is not final. The author must check every statement, number and reference.
