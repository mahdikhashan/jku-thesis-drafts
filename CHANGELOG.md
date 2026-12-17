# Changelog and guideline for agents

This file has two parts:

1. **Guideline for agents.** The rules for AI agents that change this repository. People can use the same rules.
2. **Entries.** One entry for each merged change, with the newest entry at the top.

## Guideline for agents

### The pipeline

| Step | Who | What |
|---|---|---|
| 1 | The author | Writes a detailed issue for each change. |
| 2 | An agent | Fixes the issue on a new branch and opens a pull request. |
| 3 | The author | Reviews and merges the pull request. |
| 4 | The author | Starts the workflow "Release thesis" by hand. The workflow builds the PDF and publishes it as a release. |

An agent does only step 2. Steps 1, 3 and 4 belong to the author.

### Before you start

- Read this file, [README.md](README.md) and the issue with all its comments.
- In a new container, install the tools with `sudo bash src/tools/install-deps.sh`. The plots also need Python 3 with matplotlib and numpy.
- Work only on the issues that the author asks you to fix.

### Several issues: the order

When the author gives you several issues, rank them in this order:

1. Wrong facts, wrong numbers and build errors.
2. Missing data on the title page or in the front matter, for example the supervisor, the study program or the institute.
3. Text: new or rewritten sections, captions and tables.
4. Figures and plots.
5. Layout and style.

In the same group, fix the smaller issue first. Write the ranking in a comment, so that the author can change it.

### Rules for a fix

1. One issue gives one branch and one pull request. Put several issues in one pull request only when the author asks for it.
2. Change only what the issue asks for. Do not rewrite other sections. Do not draw other plots again.
3. Use only facts from the issue, from the thesis and from the project notes in `docs/` of [mahdikhashan/jku-thesis-docs](https://github.com/mahdikhashan/jku-thesis-docs). Do not invent names, numbers, results or references. If a fact is missing, ask in the issue.
4. Write the thesis in the style of the reference thesis "Direct prediction of retinal layer boundaries in OCT images". Its author is D. Lörinczy (JKU 2022). This thesis uses the first person singular and normal academic sentences. Write README.md, CHANGELOG.md and outline.md in B2-level English. Follow ASD-STE100 in these files: sentences of at most 25 words, no semicolons, active voice and one word for one meaning.
5. For a plot, change `src/plots/make_plots.py` and run `make figures`. Commit only the plot files that changed. The comment above each data block names the source of the numbers.
6. Do not change the template files: `src/jkureport.sty`, `src/ACM-Reference-Format.*`, `src/fonts/` and `src/logos/`. They are copies of the JKU template without changes (MPL-2.0).
7. Do not commit `thesis.pdf` or `src/revision.tex`. The release workflow builds the PDF.
8. Do not create tags or releases, and do not start the release workflow.
9. Add an entry to this file in the same pull request (see "Format of an entry").

### Checks before you push

Run these commands in `src/`:

```bash
make            # builds src/thesis.pdf
make check      # the LaTeX log must have 0 problems
make lint       # README.md, CHANGELOG.md and outline.md must have 0 violations
```

Then look at the pages that you changed in `src/thesis.pdf`. Check the place of each figure and table.

No workflow runs on pull requests or merges. Only the release workflow builds the PDF, and it runs the same checks. A failed check stops the release. Thus run the checks yourself before you push, and write their results in the pull request.

### The pull request

- The title describes the change in a few words.
- The body has `Closes #N` for each issue, a list of the changes, the results of the checks and the open questions for the author.
- The author reviews the pull request.

### The release (step 4)

- The author starts it on GitHub: Actions, then "Release thesis", then "Run workflow" on the branch `main`.
- The revision is the date of the run in Linz. The PDF metadata has it as the subject, for example "Revision October 11, 2026". The title page shows the month and the year. The pages have no watermark.
- The tag is `rev-2026-10-11` and the file is `thesis-rev-2026-10-11.pdf`. A second release on the same day gets "(2)" in the PDF and `.2` in the tag.
- The workflow runs `make lint`, `make` and `make check`. If one of them fails, the workflow publishes nothing.
- The release notes list the entries of this file that are new since the previous release.
- The latest PDF is always at [releases/latest](https://github.com/mahdikhashan/jku-thesis-drafts/releases/latest).

### Format of an entry

- Add the entry at the top of "Entries".
- Do not change old entries. The release workflow compares the headings with the headings of the previous release.
- The heading is `### YYYY-MM-DD: short title`, with the date of the pull request. Each heading must be unique.
- The first line is `Issues: #N, #M` or `Issues: none`.
- Then a list. Each item starts with Added, Changed, Fixed or Removed. Name the chapter, section, figure or table.

Example:

```markdown
### 2026-10-12: Rewrite section 6.3

Issues: #4

- Changed: section 6.3 explains the removed branches with one table.
- Fixed: Table 6.3 gives the accuracy with one decimal.
```

## Entries

### 2026-12-17: Consolidate the two rewrites into one shorter thesis

Issues: none

- Changed: the thesis joins the rewrite of PR #132 and a second, shorter rewrite. It keeps the shorter structure and the careful tone of the second rewrite. It keeps the explanations, the figures and the facts of PR #132.
- Changed: the thesis has 9 chapters and approximately 41 pages of main text. Discussion and conclusion are one chapter now.
- Changed: chapter 4 is the methodology. It gives the teacher, the student, the two stages and both training configurations in one table. It also explains the memory needs on the A10, the verification and the evaluation.
- Changed: chapter 6 ends with the correction. Chapter 7 evaluates the correction in both settings. Chapter 8 starts with a short explanation of GPU kernels.
- Removed: the duplicate table of the corrected model after stage 2. Table 7.2 now has a row for the first model.
- Removed: the predictions, the shared-denominator variant and the paired tests. The second rewrite had them, and the author removed them earlier.

### 2026-12-08: Rewrite the thesis from zero after the feedback of the supervisor

Issues: none

- Changed: the thesis is written again from zero. The story follows the three research questions: the accuracy, the cause of the gap and the speed. The two code bases are no longer the frame of the story.
- Changed: the title is "Reproducing Lizard: Accuracy and Efficiency of a Linearized Language Model". The abstract has no numbers and no names of code bases.
- Changed: the thesis has 10 chapters. Chapters 1 to 4 give the introduction, the background, the related work and the method. Chapters 5 to 8 give the accuracy, the cause of the gap, the reported accuracy and the speed. Chapters 9 and 10 give the discussion and the conclusion.
- Changed: each chapter has sections only, with no subsections. Each section has at least two paragraphs.
- Changed: chapter 2 defines all terms step by step. It covers softmax, heads, the causal mask, RoPE, gates, sinks, distillation, LoRA, MMLU, 5-shot, the standard error and GPU kernels.
- Changed: related work is now its own chapter. It cites the xLSTM distillation paper and "Sliding-window beats linear attention".
- Added: chapter 4 explains the teacher, the student layer, the 256 features, the trainable parameters and the two stages. Section 4.4 quotes what the paper says about RoPE.
- Added: chapter 6 has full tables of the error by position and of the branch decomposition. The predictions of the old chapter 4 are removed.
- Added: chapter 8 explains the forward and the backward pass of both kernels, the choice of chunks, the tests and the timing setup.
- Changed: Figures 6.1, 6.2, 6.3, 6.4 and 6.5 show fewer models. The Triton model is shown only in chapter 8.
- Changed: Figure 4.2 shows the layer-wise training of stage 1. Figure 8.1 has no grid lines.
- Removed: the figures of the share of the teacher, of stage 1 against stage 2 and of the kernel latency. The kernel latency is a table now.
- Added: two references: Hauzenberger et al. (ICML 2026) and Jolicoeur-Martineau et al. (2026).

### 2026-11-18: Remove four parts and show Figure 3.5 as a bar chart

Issues: none

- Changed: the abstract gives the speed of the kernels as 3.0 and 4.0 times faster.
- Removed: section 3.2.2 "The log-space algorithm".
- Changed: Table 3.8 names the runs Run 1 to Run 6. The caption says that Run 5 and Run 6 are config 1 and config 2.
- Changed: Figure 3.5 is a bar chart with a bar for the teacher of each harness.
- Removed: Figure 5.7 and its plot code. Section 5.6 describes the comparison without the figure.
- Removed: section 5.7.2 "Paired tests with the teacher".
- Removed: panel (b) of Figure 5.8 and its plot code.

### 2026-11-11: Remove the code repositories from the references and label Table 3.8

Issues: none

- Removed: the two references to the code repositories lizard-in-lolcats and lizard-reproduction. Section 3.3.1 does not cite them now. The abstract keeps the two links.
- Changed: Table 3.8 labels the runs A to F. A new column gives the change from the row above, and the caption explains the order of the runs.

### 2026-11-11: Shorten the thesis and rename the reproduction pipeline

Issues: none

- Changed: the thesis uses the name "reproduction pipeline" for the old "reference pipeline". The plots use the label "Reproduction".
- Changed: the abstract does not give the MMLU score of `window_rope`. A new sentence states the two contributions.
- Changed: the lists of figures and tables show a short title for each entry.
- Changed: section 2.6 is now two sections: 2.6 "Knowledge distillation" and 2.7 "Low-rank adaptation".
- Changed: Figure 5.4 is a bar chart.
- Removed: the paragraph about the standard error in section 3.1, and section 3.2.3 "Properties of the Lizard row".
- Removed: the list of the code parts in section 3.3.1, and the listing in section 3.3.2.
- Removed: the sections "Tests", "Open points of the paper" and "A limit for each head" of chapter 3.
- Removed: the two sections "Shared denominator" in chapters 4 and 5, and the section "Letters and ties" in chapter 5.
- Removed: Figure 3.6 (loss and accuracy), Figure 5.8 (gate memory) and Figure 5.9 (Table 9). Their text and their plot code are also gone.
- Removed: Figure 5.11 (letters) and Figure 5.12 (gate decay), with their text and their plot code.
- Changed: the other sections do not refer to the removed parts.

### 2026-10-31: Rewrite the thesis in the style of the research statement

Issues: none

- Changed: the abstract, chapters 1 to 6 and appendix A use the wording and the style of the author's research statement for TU Wien. The author asked for this change.
- Changed: the text gives what I did and what I observed in the past tense. It gives facts and the contents of figures and tables in the present tense.
- Changed: the sentences are shorter. Comparisons use "compared with". The text does not use "i.e.", "e.g.", "thus", "moreover" or "against".
- Changed: section 1.2 gives the four research questions as a numbered list.
- Changed: section 5.5.1 states that the kernel benchmark ran on an A10, not on the A100 of the paper. Section 6.1 names the main lesson of the study, as the research statement does.
- Changed: the captions in chapters 3, 4 and 5 use the new wording. The heading of section 5.7.2 is "Paired tests with the teacher".
- The numbers, figures, tables, labels and references do not change.

### 2026-10-31: Add the Triton kernels and give both pipelines the same weight

Issues: none

- Added: section 3.3.2 explains the Triton kernels of the reference pipeline in simple words. Figure 3.3 shows the chunks of the gated kernel, and Listing 3.1 shows the same computation as a short PyTorch program.
- Added: Table 3.3 compares the two pipelines. Table 3.6 lists the four training runs of the reference pipeline with their time.
- Added: section 5.5 compares the speed of the gated kernel with `chunk_gla` and `chunk_simple_gla` of flash-linear-attention (Figure 5.5). It gives the time of the training and the evaluation (Table 5.5), and it shows that the kernels train the same model (Figure 5.6).
- Added: section 5.3.3 gives the reference models after stage 1 (Table 5.3). Section 5.6 looks inside the four final models (Figure 5.7, Table 5.6 and Figure 5.8).
- Changed: sections 3.3.1, 3.3.3, 3.4.2 and 5.4.2 describe the reference pipeline in more detail, with the PyTorch model and the Triton model. Table 5.4 and Table 5.7 have a column or a row for the Triton model.
- Changed: section 3.2.3 says that the Triton kernel uses the log-space idea of the paper in chunks.
- Changed: chapters 3, 4 and 5 give the LoLCATs pipeline less space. Eight tables of this pipeline are now short paragraphs: the letters, the removed branches, the stage difference and the v2 options. The others are the full MMLU, the MMLU prompt length, the shared denominator and the paired tests. Section 4.5 has one equation.
- Changed: the abstract, chapter 1, chapter 6, the summary in section 5.8 and appendix A name the kernels and their results. Section 5.8.6 gives the new limits of the measurement.
- Changed: the caption of Figure 5.9 names the PyTorch model. The figure does not change.
- Added: three references: Triton, flash-linear-attention and FlashAttention. The preamble names cross-references to listings.
- Added: `src/plots/make_plots.py` draws four new plots: `kernel_latency`, `training_curves`, `attention_layers` and `gate_memory`. The new data is in `src/data/reference/` and `src/data/attention_layers.json`.
- Changed: README.md and outline.md name the new sources and sections.

### 2026-10-31: Show the four models in the XAI and MMLU figures

Issues: none

- Added: the reference models with PyTorch and with Triton kernels are in Figures 3.4, 3.5, 4.1, 5.1, 5.2, 5.3, 5.4, 5.6 and 5.7. The figures compare four models: the first Lizard model, `window_rope`, PyTorch and Triton.
- Added: Figures 3.4, 3.5 and 5.4 show the reference models after stage 1. The values come from a new evaluation of the two stage 1 checkpoints in harness version 0.4.
- Added: Figures 4.1 and 5.1 show the reference models after stage 1 and after stage 2. The MSE uses 16 held-out sequences of 2048 tokens.
- Changed: Figure 4.2 is a new vector plot. It shows the teacher and the four models after stage 1 and after stage 2, with the TV distance of each panel. The plot divides each Lizard row by its mean row sum.
- Changed: Figures 5.2 and 5.3 have four panels: Run 1, `window_rope`, PyTorch and Triton after stage 1.
- Changed: Figure 5.4 has rows for the first Lizard model after stage 1 and for both reference models after both stages. Open markers show stage 1.
- Changed: Figure 5.6 has the two panels above each other. Panel (a) shows the four models and the teacher of each harness. Panel (b) has one small plot for each model.
- Changed: Figure 5.7 shows the four models. The letters of the first Lizard model come from the MMLU subset of 285 questions.
- Changed: the captions of these figures name the models, the harness versions and the data of each model.
- Fixed: the caption of Figure 3.5 named blue points. The points are green since the change of the colors.
- Removed: the PNG file of the old Figure 4.2.
- Figure 5.5 does not change.

### 2026-10-31: Use one color scheme in all plots

Issues: none

- Changed: the plots use two hues of the JKU template in two shades each. Green is the LoLCATs pipeline: light for the first Lizard model, dark for window_rope. Blue is the reference pipeline: dark for PyTorch, light for Triton. Greys show the teacher, the paper, the LoLCATs control and other runs.
- Changed: Figures 3.3, 3.4, 3.5, 4.1, 5.1, 5.4, 5.6 and 5.7 use the new colors. Each model has the same color in all of them.
- Changed: Figure 5.4 gives the model with the color and the task with the marker shape. Figure 3.4 has a marker shape for each model.
- Changed: the caption of Figure 4.1 names the new colors.
- Changed: the plot of the timeline, which the thesis does not show, uses three shades of JKU blue.
- Figure 5.5 does not change. Figures 2.1, 5.2, 5.3 and 5.8 already use one hue, and they do not change.

### 2026-10-25: Add the reference pipeline and its result

Issues: none

- Added: the thesis uses two training pipelines, the LoLCATs code base and the reference pipeline `mahdikhashan/lizard-reproduction`. Section 3.3.1 describes both.
- Added: section 3.4.2 gives the setup of the reference pipeline. Table 3.4 has a new column with its recipe and a row for RoPE in the window.
- Added: Table 3.1 has a new column with the teacher in harness version 0.4. Section 3.1 describes both harness versions and their MMLU subsets.
- Added: section 5.4.2 gives the reference model. Its mean of the five short tasks is 60.1, as in the paper, and MMLU is 29.7.
- Added: Table 5.3 and Table 5.5 have new columns and rows for the reference model and its teacher. Table 5.5 has an Avg. column.
- Added: Figure 5.5 shows the six tasks of Table 9 as a share of the teacher. Figure 5.4 has a row for the reference model.
- Added: section 5.7.2 discusses RoPE in the window together with the recipe of the paper, and the fixed alpha in bf16.
- Changed: the abstract, chapter 1, chapter 6, the limits in section 5.7.5 and appendix A give the result of the reference pipeline.
- Changed: section 3.6.4 and section 4.3 give Lizard v2 less space. Section 4.3 has no table of the v2 options now.
- Changed: the bibliography entry of the reference implementation points to `lizard-reproduction`.
- Changed: the README and the outline name the reference pipeline and the source of its results.
- Changed: the repositories have new names. The LoLCATs code is `mahdikhashan/lizard-in-lolcats`, and the reference pipeline is `mahdikhashan/lizard-reproduction`. The links to the notes point to `mahdikhashan/jku-thesis-docs`, and rule 3 of the guideline names this repository.

### 2026-10-20: Add the story summary as appendix A

Issues: none

- Added: appendix A "Story Summary" after the References, with the 9 questions of the IML story summary. The text comes from `main` (`src/appendices/0-story-summary.tex`), where issue #37 added it.

### 2026-10-20: Name one supervisor on the title page

Issues: none

- Changed: the title page names one supervisor, Dipl.-Ing. Dr. Pieter-Jan Hoedt. I remove the thesis supervisor Univ.-Prof. Mag. Dr. Günter Klambauer and the assistant thesis supervisor line.

### 2026-10-20: Point the code repository to lizard-reproduction

Issues: none

- Changed: the abstract, the bibliography entry `lolcatsrepo`, the README, the outline and the comment in `src/plots/make_plots.py` link to `mahdikhashan/lizard-reproduction` and not to `mahdikhashan/lolcats`.
- Changed: rule 3 of the guideline names the same repository. Old entries keep the name of the time.

### 2026-10-20: Rewrite the thesis in the style of the reference thesis

Issues: none

- Changed: the thesis follows the reference thesis "Direct prediction of retinal layer boundaries in OCT images" (D. Lörinczy, JKU 2022). The author asked for its structure, layout and language.
- Changed: the 11 chapters are now 6 chapters: Introduction, Background, Reproduction study, Proposed method, Experiments and Closure.
- Changed: the text uses the first person singular and longer academic sentences. The thesis text does not follow ASD-STE100 now.
- Changed: the headings, the captions, the tables and the page head use Latin Modern Roman. Paragraphs have an indent, and each page head has the chapter title and a rule.
- Changed: chapter headings have no word "Chapter". Captions have no hanging indent, and figures have no frame.
- Changed: the abstract is one paragraph with the main numbers and the link to the code.
- Changed: the references use the style `trad-plain` with the title "References". Links get red, green and cyan boxes in PDF viewers.
- Fixed: the title page has no rule under the page head and no link box.
- Changed: `make lint` checks only README.md, CHANGELOG.md and outline.md. Rule 4 of the guideline describes the new style.
- Removed: the appendices A to I, the list of abbreviations and the finding boxes. The main text keeps the facts that it needs.
- Removed: the timeline figure, the pipeline figure and `src/tools/make_mmlu_table.py`.

### 2026-10-18: Note that score differences use unrounded accuracies

Issues: none

- Added: The captions of Tables 9.4, 9.6 and 9.7 state that the differences come from the unrounded accuracies. Thus a difference can differ by 0.1 from the difference of the rounded values in the table.

### 2026-10-18: Explain the window of the LoLCATs control

Issues: none

- Fixed: Section 7.8 explains why the window of the LoLCATs control covers 128 to 255 tokens. The code splits the sequence into chunks of 128 tokens, and each query sees its own chunk and the chunk before it.
- Added: Section 7.8 states that this window is wider than the 128 keys of Lizard. `window_rope` tests RoPE with the strict window of 128.
- Added: Table 3.2 and Table 5.4 state that the control uses a window of 128, not the LoLCATs default of 64.
### 2026-10-18: Align the head index of layer 0 with Figure 8.2

Issues: none

- Fixed: Section 8.2 names heads 0 and 2 of layer 0 as sharp diagonals in the teacher, and head 2 as the previous-token head. It states that Figure 8.2 shows head 0. Section 8.6 keeps head 2, because it cites the error measurements, not the figure.

### 2026-10-18: Note that window_rope and the paper's recipe were not combined

Issues: none

- Added: Section 10.5 states that the float32 paper recipe ran only without RoPE. `window_rope` ran only with the bf16 LoLCATs recipe and frozen Lizard parameters in stage 2.
- Added: Section 11.3 proposes `window_rope` with the paper's recipe in float32 and trainable Lizard parameters in stage 2.

### 2026-10-18: Separate prompt length from subject on MMLU

Issues: none

- Added: Table F.2 gives teacher and student accuracy, the kept part above chance and $P(\text{S} \mid \text{T})$ for each quarter of the prompt length. It covers all subjects and the 18 subjects where the teacher gets at least 35%.
- Added: Appendix F compares the shorter and the longer half within each of these 18 subjects. The gap is 9.4 and 9.5 points.
- Added: `tools/mmlu_length.py` computes Table F.2 and the split within the subjects from the answer files of the full MMLU run.
- Changed: Section 9.8 states that the quarters differ in subject and teacher accuracy. It now concludes only that the data do not show an effect of the prompt length. Section 10.2 points to Table F.2.
- Changed: Section 11.3 proposes 0-shot MMLU for the teacher and `window_rope`, without the examples before the question.

### 2026-10-18: State the four conditions of P9

Issues: none

- Changed: Appendix C.8 lists the four conditions of P9. The first two are gates equal to 1 with $i \ge w$, and $\alpha \ne 0$. The other two are a mean kernel value of at least $c > 0$ and a window sum of at least $s_0 > 0$.
- Added: Appendix C.8 adds a lower bound on the window share, so the share falls as $\Theta(1/i)$. Table 4.3 points to the conditions.

### 2026-10-18: Define joint, hybrid and per-head maps precisely in Table I.2

Issues: none

- Fixed: Table I.2 no longer calls `hybrid` the LoLCATs form. It states that `joint` uses the window terms without a shift and `hybrid` uses the LoLCATs shift. Unlike LoLCATs, `hybrid` keeps the gates and the sinks and sums the gated branch over all earlier tokens.
- Fixed: Table I.2 states that `feature_map_per_head: true` gives 32 query maps and 32 key maps, after the 8 key heads are repeated to 32.

### 2026-10-18: Repeat the header of Table F.1 on its last page

Issues: none

- Fixed: The mean row of Table F.1 started a page without the column header. The generator now breaks the page before the last three subjects. Thus the last page starts with the header and has three rows above the mean row.

### 2026-10-18: Note that the max shift of hybrid rescales the window branch

Issues: none

- Added: Appendix C.6 states that the shift $m_i$ in Equation C.3 does not cancel. The gated weights do not get the factor $e^{-m_i}$, so the shift rescales the window and sink terms by a query-dependent factor.

### 2026-10-18: State that no benchmark tests long inputs

Issues: none

- Added: Section 5.4 states that no prompt has more than 2048 tokens.
- Added: Section 9.2 gives both sides of RoPE in the window. The window sees only distances 0 to 127, but the gate no longer has to learn a decay.
- Added: Section 10.5, Section 11.2 and Section 11.3 name the missing long-context tests. Future work proposes passkey retrieval, Needle-in-a-Haystack and RULER at more than 2048 tokens.
- Changed: Two sentences in Section 10.2 are shorter, so the main text still ends on p. 50.
### 2026-10-18: Note that R1b changes four settings at once

Issues: none

- Changed: Section 7.7 states that R1b changes four settings at once, so Table 7.3 alone does not assign its results to one setting. No run tested the maps for each head with the row form.
- Changed: Section 7.7 points to Section 9.5. There, `hybrid` with the start value 0.1 and shared maps also closed the gate in 9 of 16 layers and lowered ARC-Easy by 7.3 points.

### 2026-10-18: Define the LoLCATs window weight and the conditions of the hybrid equivalence

Issues: none

- Fixed: Section 4.10 defines the LoLCATs window weight $a$ and writes the max shift $m_i$ in Equation 4.3.
- Fixed: Section 4.10 states that LoLCATs applies RoPE to the queries and keys of both branches, and Lizard in neither. $\kappa_{it}$ now uses $\phi_q$ and $\phi_k$.
- Changed: The `hybrid` option equals LoLCATs for the same queries and keys under four conditions. The new fourth condition is $|\alpha| = a$.

### 2026-10-18: State the conditions of P6, P8 and P9 and add the derivations of P5, P6, P9 and P10

Issues: none

- Changed: Table 4.3 gives the conditions of P6, P8 and P9. P6 needs a largest window score above 0, and P8 needs $\alpha > 0$. P9 needs gates equal to 1 and a kernel mean of at least $c > 0$.
- Added: Appendix C gives the formula of `joint` and the bound and measurements that refute P6.
- Added: Appendix C gives proof sketches for P5, P9 and P10. Section 4.6 now says that Appendix C covers all ten claims.

### 2026-10-18: Write the LoRA scaling factor as alpha_LoRA

Issues: none

- Fixed: Figure 4.2(b), Table 5.1 and Table D.2 write the LoRA scaling factor as $\alpha_{\text{LoRA}} = 16$, as in section 2.9. Thus $\alpha$ names only the weight of the window branch.

### 2026-10-18: Give the start value of the sinks and the count of each feature map

Issues: none

- Changed: Table 4.1 gives the start value 0 for all four sink logits $b_1, \dots, b_4$. This is the precondition of P7.
- Changed: Table 4.1 gives 8,192 parameters for each feature map and 16,384 for both.
- Added: Table 4.2 has the row "Sink start value" with the choice of the code, $b_j = 0$.

### 2026-10-18: State the repetition of the key-value heads in section 4.1

Issues: none

- Changed: section 4.1 says that the code repeats the 8 key-value heads of the teacher to 32 heads before the feature maps. Thus each of the 32 heads keeps its own state. The section refers to Appendix H.3 for the size of the cache.

### 2026-10-18: Use column vectors in all attention equations

Issues: none

- Fixed: Equations 2.3 and 2.6 write the numerator as a sum of scalar weights times $\mathbf{v}_t$, as in Equation 4.2. Before, the numerator was a row vector.
- Fixed: Equation 2.4 writes the output as $\mathbf{S}_i^\top \phi(\mathbf{q}_i)$, so that all outputs are column vectors.
- Fixed: Equation 2.5 and Appendix C write the feature map with $W^\top \mathbf{x}$ for a column vector $\mathbf{x}$.
- Changed: section 2.4 says that the sums do not depend on the query after $\phi(\mathbf{q}_i)$ moves out of them. One sentence about the state is shorter, so that chapter 2 keeps its pages.

### 2026-10-18: Frame the contributions as diagnosis and synthesis

Issues: none

- Changed: section 1.5 says that the contributions are an empirical diagnosis and a synthesis across frameworks, not a new architecture. Item 5 is now "A diagnosis of the missing RoPE". It says that LoLCATs and the Liger code already keep RoPE in the window.
- Changed: item 3 of section 1.5 calls the attention layer "a major cause". It names the concurrent report "Stuck on A" for the bf16 underflow and the gap between loss and accuracy.
- Changed: section 3.3 says that "Stuck on A" also reports that bf16 optimizer states swallow small updates.
- Changed: section 10.7 says that RoPE in the window is not new, and that the new part is the diagnosis. It names "Stuck on A" for the decoupling of loss and accuracy.
- Changed: the abstract says that the contribution is the diagnosis, not a new architecture.
- Changed: section 1.7 names chapters 2 to 5 in one sentence, so that chapter 1 keeps two pages.

### 2026-10-14: Discuss the limitations in depth

Issues: #85

- Changed: section 10.5 discusses the missing efficiency measurement in depth. The generation cache of the code has a fixed size of approximately 64.5 MiB. The teacher needs 32 KiB for each token. The two are equal at approximately 2,100 tokens, and at 128,000 tokens the cache is approximately 60 times smaller.
- Changed: section 10.5 discusses how one seed and the MMLU subset could have steered the early decisions. It separates the decisions with large differences from the decisions with small differences.
- Added: section H.3 "Memory of the trained model during generation", with Table H.2. It computes the cache from the code, and for a version with 8 key-value heads.
- Changed: section 10.6 gives the five lessons as one paragraph, so that chapter 10 keeps its length.

### 2026-10-14: Make the conclusions more precise

Issues: #89

- Changed: sections 7.9, 10.1, 10.6, 11.1 and 11.2 call the Lizard attention "a major cause" of the gap, not "the cause". They name the causes of Table 7.1 that were not tested.
- Changed: section 10.7 presents RoPE in the window as a well-supported finding for this setup (one 1B model, one data set, one harness version). It is no longer a design rule for all linearization methods.
- Added: section 11.2 lists two more provisional findings: the untested causes, and the setup of the RoPE result.
- Changed: the abstract and Appendix A use the same, more precise wording.

### 2026-10-14: Explain the single seed and the paired tests

Issues: #87

- Changed: section 5.5 says that each run used one seed because more seeds were too expensive on rented GPUs. All SEs, paired or unpaired, cover only the questions, not the variation between training runs.
- Changed: the RQ3 finding of chapter 9 says that each result comes from one trained model with one seed. It shows an observed difference, not yet a general effect.
- Changed: section 10.5 gives the GPU cost as the reason for one seed.
- Changed: section 11.2 says that the gain of RoPE holds in these runs. The size of the gain in other training runs is not known.
- Changed: section 5.3 refers to Appendix H in a shorter sentence.

### 2026-10-14: Update the title and the abstract

Issues: #84

- Changed: the title is now "Reproducing Lizard on Llama-3.2-1B: A Missing Position Encoding Explains Most of the Accuracy Gap". The short title stays.
- Changed: the abstract explains softmax attention, the teacher, the low-rank adapters and the three benchmarks.
- Changed: the abstract ends with the design rule of section 10.7, in place of the open questions.

### 2026-10-14: Check the comparisons of the related work against the full papers

Issues: #88

- Fixed: Table 3.3 cites Table 11 of the Liger paper, not Table 4. The Liger teacher row now has its PIQA and ARC-Easy values.
- Added: Table 3.3 has the STILL teacher row and the PIQA and ARC-Easy values of STILL, from Table 8 of the STILL paper.
- Changed: section 3.3 compares the evaluation settings of the three papers. The Liger and Lizard papers report the same teacher values but different LoLCATs values. The difference probably comes from the training of the baseline.
- Changed: section 3.2 says that the 65.8 of LoLCATs with 50% softmax layers comes after attention transfer alone.
- Changed: section 3.7 adds that a baseline trained again by another paper can score lower. LoLCATs on Llama-3-8B gets 52.8 in its own paper and 42.8 in the Liger paper.
- Changed: section 10.3 uses the same teacher values to explain the different LoLCATs values.
- Changed: section 10.4 separates the differences that the papers and the code establish from the hypothesis about the code of the Lizard authors.

### 2026-10-14: Describe the proof audit and recover two run commands

Issues: #83

- Changed: section 4.9 describes the proof audit. It gives who did it, its three steps and the meaning of each verdict.
- Added: section 4.8 introduces `window_rope` and `hybrid` as extensions of Lizard. Section 5.7 refers to them.
- Fixed: section 5.3 no longer says that every training run used an H200. Stage 1 of `window_rope` and `window_rope` + `hybrid` used an A100.
- Added: section E.2 "Recovered settings of two runs". It uses the upload times on the Hub, the checkpoint names, the Makefile, the evaluation record and the Docker build log.
- Changed: the status of the `window_rope` stage 2 command is now "Recovered", on an H200 with the lolcats image of commit `84228c5`. Only the time limit is not known.
- Changed: R1 is now "Partly recorded", with the SHA-256 `2ff1c1ff` of its checkpoint and the image of commit `45e5ded`.

### 2026-10-14: Soften the claims about position information

Issues: #81

- Changed: a window without RoPE now "has no explicit position information". It no longer "cannot find the token order". This affects chapters 2, 4 and 6–11 and Appendix A.
- Changed: section 4.9 says that P10 holds for layer 0 only. Deeper layers can get implicit position information from the hidden states.
- Added: section 2.2 cites Haviv et al. (2022) and Kazemnejad et al. (2023). Causal transformers learn positions even without explicit encodings.
- Added: the bibliography entries `haviv2022` and `kazemnejad2023`.

### 2026-10-14: Improve the writing style and rename the sink logits

Issues: #82

- Changed: the sink logits are now $b_1, \dots, b_m$ in place of $t_1, \dots, t_m$, so that $t$ is only a position index. This affects Equation 2.7, Figure 4.1, Table 4.2, Table 4.3 and Appendix C.
- Changed: chapters 1, 2 and 4--11 join related short sentences and use connectives such as because, however and therefore.
- Changed: phrases such as "the recipe of the paper" are now possessives such as "the paper's recipe".
- Changed: section 9.9 says "uneven spread" in place of "even spread", because both models prefer "A".

### 2026-10-14: Remove the limit "Unchecked sources"

Issues: #80

- Removed: the item "Unchecked sources" in section 10.5. The full texts of all sources that came from web searches are now read. Their statements in chapters 3 and 10 match the papers.
- Fixed: the bibliography entry `radlads` gives the venue COLM 2025.

### 2026-10-14: Report the ACL version and the emails to the authors

Issues: #79

- Changed: section 10.4 says that the author read the ACL 2026 version of the paper. It gives no new information on the open points or the 1B values.
- Changed: section 10.4 reports the three emails to the first author. One answer came. It offered help but no code, because of company policy.
- Removed: the sentence "this work did not read its tables".
- Removed: the sentence "A message to the authors is the direct way to find out".

### 2026-10-14: Compare the results with other papers

Issues: #41

- Added: section 10.3 "Comparison with other papers". It compares the first Lizard model, `window_rope` and the LoLCATs control with the 1B values of Table 3.3. The later sections of chapter 10 move up by one number.

### 2026-10-14: Make the related work a structured review

Issues: #39

- Added: Table 3.1, a taxonomy of the related work in four groups. The groups are linear models trained from the start, linearization, hybrids and reproducibility.
- Changed: section 3.1 covers Performer, cosFormer, RetNet, RWKV, Mamba, DeltaNet and Gated DeltaNet. It keeps the paragraph on xLSTM.
- Changed: section 3.2 starts with T2R, SUPRA, MOHAWK and Mamba in the Llama. The title is now "Linearization methods".
- Changed: section 3.4 now has the paragraph on Based and the hybrids of DeltaNet and Gated DeltaNet.
- Added: section 3.6 "Reproducibility in machine learning", with the NeurIPS 2019 program of Pineau et al.
- Added: section 3.7 "Synthesis and the gap". It compares the four groups and attention transfer. It relates RQ1–RQ4 to the gap.
- Added: section 1.3 says that the paper has no public code. Section 1.4 refers to section 3.7.
- Added: 11 bibliography entries: `performer`, `cosformer`, `retnet`, `rwkv`, `mamba`, `deltanet`, `gateddeltanet`, `t2r`, `supra`, `mohawk` and `pineau2021`. The entry `mambainllama` is now cited.

### 2026-10-14: Link the related work to the work of the institute

Issues: #33

- Added: section 3.1 has a paragraph on xLSTM of the Institute for Machine Learning. Its mLSTM is a gated linear attention with a matrix memory, close to the gated branch of Lizard.
- Added: the bibliography entry `xlstm` (Beck et al., NeurIPS 2024).

### 2026-10-14: Add the implications for linearization and the strong findings

Issues: #42

- Added: section 10.6 "Implications for linearization". It gives two rules for the field. The first is RoPE in the window. The second is that a lower distillation loss does not give a higher accuracy.
- Added: section 11.2 "Strong and provisional findings". It separates the findings with strong evidence from the provisional ones.

### 2026-10-14: Complete or remove the references without authors

Issues: #43

- Fixed: the bibliography entries `still`, `lola`, `klselect` and `stuckona` have their authors and full titles. `lola` names Transactions on Machine Learning Research, and `klselect` names ICLR 2026.
- Removed: the entries `whatmatters`, `slidingbeats` and `taylorcal`. No chapter cites them.
- Removed: the note "Found by a web search. The full text was not read" of each entry. The limit "Unchecked sources" in section 10.4 still says that the full texts were not read.

### 2026-10-14: Remove the project notes as a source

Issues: #43

- Removed: every reference to the project notes in the chapters, the appendices and the bibliography. This covers the "project notes, document N" sources of the captions, the "Data: ... in the project notes" sentences of the XAI figures and the notes in the text.
- Changed: the XAI figures of chapters 8 and 9 name their JSON files in `data/experiments/` as the data.
- Changed: Table J.1 names the data block of each plot function and the table with the values.
- Changed: Appendix E says which facts are not known, without a source. Examples are the revisions of the teacher and the data, and the commits of the training runs.
- Changed: `tools/make_mmlu_table.py` writes the new source sentence of Appendix F.

### 2026-10-14: Remove ChatGPT as a source

Issues: #43

- Changed: the limit "Unchecked sources" in section 10.4 names only the web searches of the project notes. It no longer names ChatGPT answers as a source.
- Changed: `outline.md` gives the same limit for section 10.4.

### 2026-10-14: Add the hyperparameters of the final models

Issues: #40

- Added: section D.1 "Hyperparameters of the final models" with Table D.2. For the first Lizard model and `window_rope`, it gives both stages:
  - the configs, the trained parameters and the loss
  - the optimizer, the learning rate, the schedule and the clipping
  - the batch, the steps and tokens, the validation, the precision and the seed
- Changed: section 5.2 refers to Table D.2.
- Fixed: Table E.2 gives the H200 as the GPU of the `window_rope` stage 2, from the author.

### 2026-10-14: Open chapter 1 with the problem

Issues: #38

- Added: chapter 1 starts with a short paragraph before section 1.1. It explains why the cost of attention grows for long texts and states the aim of the thesis.

### 2026-10-14: Name the public checkpoint repository

Issues: #36

- Changed: section E.1 names the public Hugging Face repository `nanoman1/Llama-3.2-1B-Lizard` with all checkpoints and a model card. It also gives the old name of the repository.
- Changed: Appendix G no longer asks for access to the checkpoint repository, because the checkpoints are public.
- Changed: section H.1 says that the checkpoint repository was private during the work and is public now. Figure H.1 no longer calls the checkpoints private.

### 2026-10-14: Simplify Figure H.1

Issues: #66

- Changed: Figure H.1 has two rows. The first row is the path from GitHub to the evaluation on the A10. The second row is the W&B box with an arrow from HF Jobs.
- Removed: the box of the project notes and the arrow back to GitHub in Figure H.1.

### 2026-10-14: Redraw Figure 4.2 in the style of Figure 4.1

Issues: #64

- Changed: Figure 4.2 is now a TikZ drawing in the style of Figure 4.1. It has the same colors, boxes and arrows. Each stage shows the objective, the teacher or model, the data, the trained part and the result. The facts are the same as in the old figure.
- Changed: the caption of Figure 4.2 explains the colors of the boxes.
- Removed: the two PNG files of the old figure in `src/figures/`.
- Removed: the footer of Figure 4.2 with the settings of both stages and the note on hardware-aware GLA.
- Changed: Table J.1 gives the TikZ code in chapter 4 as the source of Figure 4.2.

### 2026-10-14: Fix the sink box in Figure 4.1

Issues: #62

- Fixed: in Figure 4.1, the box of the sinks no longer touches the window branch. A gap separates the two boxes, and an arrow goes from the sinks to the window branch.

### 2026-10-13: Move the infrastructure, the cost and the NaN crash to an appendix

Issues: #40

- Added: Appendix H "Infrastructure, Cost and Numerical Stability". It has the pipeline with Figure H.1, the compute and cost with Table H.1, and the NaN crash.
- Removed: sections 5.3 "Infrastructure" and 5.4 "Compute and cost", and section 4.10 "Numerical stability: the NaN crash". Their text is now in Appendix H.
- Added: section 5.3 "Infrastructure and cost" gives the GPUs, the time and the cost of a full run in one paragraph. It refers to Appendix H.
- Changed: the table of the time and cost moves from the detail tables to Appendix H. The detail tables become Appendix I, and the sources of the figures become Appendix J.
- Changed: the main text now ends on page 46 instead of page 47.
- Changed: `outline.md` lists the new Appendix H and the new letters of Appendices I and J.

### 2026-10-12: Add error bars, self-contained captions and figure sources

Issues: #44

- Added: error bars of 1 binomial SE in Figures 6.1, 7.2, 7.3, 9.5 and 9.6. Each run has one seed, so the bars show no variance between runs. The paper values in Figure 6.1 have no bars, because the paper reports no SE.
- Changed: the captions of the score figures give the metric, the number of questions and the meaning of the error bars. The captions of the XAI figures give the data, and Figure 9.1 says that it is a calculation.
- Changed: the captions of the score tables in chapters 6, 7 and 9 and Table E.1 give the metric and the number of questions.
- Fixed: Tables 6.3, 9.4 and E.1 and the text of section 7.4 give all accuracies with one decimal. For example, 67.95 is now 68.0.
- Changed: four tables move to the new Appendix H "Detail Tables". They give the two code bases, the options of v2, the training data, and the time and cost.
- Added: Appendix I "Sources of the Figures" names the script function or file and the data of each figure.
- Changed: section 5.4 splits one long sentence on the H200 into two.
- Changed: `outline.md` lists Appendices H and I.

### 2026-10-12: Add paired tests of window_rope against the teacher

Issues: #34

- Added: section 9.7 "Paired tests against the teacher" with Table 9.7. For the five short tasks, it gives the difference, the paired SE and z. It also gives the questions that only one model answers right, the Holm p-value and the bootstrap interval. The source is the run of `scripts/paired_tests.py` by the author, recorded in mahdikhashan/lolcats#97.
- Added: section 9.7 explains what a paired test is and why it can find smaller differences. After Table 9.7, it gives the results in sentences, task by task.
- Changed: section 5.6 describes the paired tests: McNemar's exact test, the paired bootstrap and the Holm correction.
- Changed: the finding of section 9.4 and the text of section 9.6 use the paired values. Only HellaSwag is clearly below the teacher. On PIQA and ARC-Easy, the paired z is −1.9, and the Holm p-value is 0.24.
- Changed: the limit "Unpaired statistics" in section 10.4 now covers only the comparisons between training runs.
- Changed: `outline.md` lists section 9.7. The sections on MMLU become 9.8 and 9.9.

### 2026-10-12: Add the teacher on the Table 9 tasks

Issues: #34

- Added: the teacher in this harness on ARC-Challenge (36.3), HellaSwag (63.7) and WinoGrande (60.1) in Table 5.5 and Table 9.6. The source is the run of the author on 2026-10-12, recorded in mahdikhashan/lolcats#95.
- Changed: section 9.6 compares `window_rope` with this teacher. Only HellaSwag has a clear gap: 3.0 points.
- Changed: the answer to RQ3 in section 10.1 uses the teacher of the same harness for HellaSwag. Appendix E gives the teacher values too.
- Removed: future work item "Complete Table 9" in section 11.2 and the line in the missing data of `outline.md`.

### 2026-10-12: Add a run registry to appendix E

Issues: #34

- Added: section E.1 "Run registry" with Table E.2. For each training run, it gives the target, the GPU and the first 8 characters of the checkpoint SHA-256. It also gives the status of the command: used, partly recorded or reconstructed. All runs use the seed 0.
- Added: a listing with the command of each run and its status.
- Added: Table E.3 with the software versions, the data, the evaluation settings and the lolcats commits of the evaluations.
- The sources are the project notes in mahdikhashan/lolcats: documents 3, 4, 6 and 13 and the experiment documents. The notes do not record the Docker image digest or the training commits. They also do not record the revisions of the teacher and the data. The registry says so.

### 2026-10-12: Add WinoGrande of window_rope to Table 9.6

Issues: #34

- Added: WinoGrande for `window_rope` after stage 2 in Table 9.6 and in section 9.6: 59.6 ± 1.4 (`acc`). The paper gives 60.0 for the teacher and 59.7 for Lizard. The source is the run of the author on 2026-10-12, recorded in mahdikhashan/lolcats#95.
- Changed: the answer to RQ3 in section 10.1 says that ARC-Challenge and WinoGrande reach the paper values. Future work item 1 in section 11.2 no longer asks for WinoGrande of `window_rope`.
- Removed: the WinoGrande line from the missing data of `outline.md` and from the status in `README.md`.

### 2026-10-12: Cut the abstract to 250 words

Issues: #38

- Changed: the abstract has 250 words instead of 329. It keeps the aim, the method, the main results, the main cause and the open questions. It no longer gives the sink logits, the number of MMLU questions, the raw scores of `window_rope` and the share of the teacher score above chance. Chapters 4 and 9 still give them.

### 2026-10-12: Change the title of the thesis

Issues: #38

- Changed: the title is now "Reproducing Lizard on Llama-3.2-1B: Diagnosing the Accuracy Gap". The short title in the page headers is "Reproducing Lizard on Llama-3.2-1B".
- Changed: the abstract says in a few words what MMLU, PIQA and ARC-Easy test.

### 2026-10-12: Add the story summary as appendix A

Issues: #37

- Added: appendix A "Story Summary" with the 9 questions of the IML story summary from issue #37. Each answer has at most 3 sentences and no abbreviations. The appendix does not answer the seminar question.
- Changed: the other appendices move one letter: B Definitions, C Formulas, D Configurations, E Runs, F MMLU, G Reproduction. `outline.md` and `README.md` use the new letters.
- Fixed: `src/tools/make_mmlu_table.py` writes the full-width table and the caption below it again. The pull requests for #46 changed only its output file.

### 2026-10-12: Remove the draft watermark

Issues: none (a request of the author in a chat with the agent)

- Removed: the watermark "DRAFT" with the revision date on every page. The revision date stays in the PDF metadata (subject), and the title page shows the month and the year.

### 2026-10-12: Move the table captions below the tables

Issues: #46

- Changed: the caption of each table is now below the table, in all 35 tables. A long table of the appendices has its caption below its last part.

### 2026-10-12: Make all tables full width

Issues: #46

- Changed: every table now spans the full text width. This includes the narrow tables of chapters 3 and 5 to 9 and the long tables of appendices C, D and E. The columns spread over the width. The content of the tables does not change.

### 2026-10-12: Align the formulas to the left

Issues: #47

- Changed: all formulas on their own line start at the left, with a small indent, as in the reference image. The equation number stays at the right margin. The fonts do not change.

### 2026-10-11: Show link borders in the contents and the lists

Issues: #28

- Changed: the entries of the table of contents and of the lists of figures and tables have a thin red link border. This matches the reference image. PDF viewers show the border, but it is not printed. The other links of the thesis have no border.
- Changed: each link box has the size of its text plus a small padding. The boxes of two neighbor entries do not overlap, and the borders do not touch the text or the dots.

### 2026-10-11: Put a frame around each figure

Issues: #29

- Changed: all 18 figures have a thin gray frame around the image or diagram, as in the reference figures. The caption stays below the frame.

### 2026-10-11: Put the code blocks in boxes

Issues: #22

- Changed: the five code blocks in appendices C and F are in a box, as in the reference listings. The box has a light background, a thin border and line numbers. Keywords are in a rust color and comments in gray.

### 2026-10-11: Remove section F.4 from the thesis

Issues: #21

- Removed: section F.4 "This document" of appendix F.

### 2026-10-11: Use the Latin Modern fonts of the reference theses

Issues: #20

- Changed: the text and the headings use Latin Modern Sans, and the code uses Latin Modern Mono. The formulas use Latin Modern Math with italic letters. This matches the reference pages of the issue.
- Changed: the plots use Latin Modern Sans and Computer Modern for their formulas.
- Unchanged: the title and the JKU name on the title page keep the Public Sans of the template.

### 2026-10-11: Add the DVR number to the title page

Issues: #19

- Changed: the imprint of the title page shows `DVR 0093696` under the address of JKU.

### 2026-10-11: Add the academic titles of the supervisors

Issues: #18

- Changed: the title page shows the academic titles of the supervisors: Univ.-Prof. Mag. Dr. Günter Klambauer and Dipl.-Ing. Dr. Pieter-Jan Hoedt.

### 2026-10-11: Match the wording of the JKU title page

Issues: none (a request of the author in a chat with the agent)

- Changed: the title page says `Master Thesis` and `to obtain the academic degree of`, as on the JKU title page from issue #9.
- Changed: the title page names the study program: Artificial Intelligence.

### 2026-10-11: Make the title on the title page heavier

Issues: #9

- Changed: the title on the title page uses Public Sans Black instead of ExtraBold. Its weight now matches the JKU title page in the issue.

### 2026-10-11: Fix the README status and the changelog layout

Issues: none (found after the merges of #13 and #14)

- Fixed: the README no longer calls the Kurzfassung a placeholder. The merge of #13 kept the older README line.
- Fixed: blank lines before three changelog headings. The conflict resolutions of the merges removed them.

### 2026-10-11: Remove the declarations of AI use

Issues: #3

- Removed: the front-matter page "Declaration of the Use of AI Tools" and appendix G "Use of AI Tools". The appendices are now A to F.
- Removed: both items from `outline.md`.

### 2026-10-11: Remove the Kurzfassung page

Issues: #4

- Removed: the page for the German abstract (Kurzfassung) after the abstract.

### 2026-10-11: Add the supervisors to the title page

Issues: #2

- Changed: the title page names the thesis supervisor, Günter Klambauer, and the assistant thesis supervisor, Pieter-Jan Hoedt.

### 2026-10-11: Remove the keywords from the title page

Issues: #7

- Removed: the keywords from the title page. The PDF metadata still has them.

### 2026-10-11: Name the institute on the title page

Issues: #5

- Changed: the title page names the institute: Institute for Machine Learning.

### 2026-10-11: Build only in the release workflow

Issues: none (requests of the author in a chat with the agent)

- Removed: the CI workflow. No workflow runs on pull requests or merges. Only the release workflow builds the PDF.
- Fixed: the build on GitHub stopped with "Font pzdr not loadable". hyperref loads this font under XeLaTeX. `src/tools/install-deps.sh` now also installs `texlive-fonts-recommended`, the package of this font.

### 2026-10-11: Build pipeline, CI and releases

Issues: none (a request of the author in a chat with the agent)

- Added: the CI workflow (`.github/workflows/ci.yml`). It runs for each pull request and each push to `main`. It lints the text, builds the PDF, checks the LaTeX log and keeps the PDF as an artifact.
- Added: the release workflow (`.github/workflows/release.yml`). The author starts it by hand. It publishes the PDF as a release with the revision date.
- Added: the revision date in the PDF: the watermark, the PDF metadata and the date of the title page. The Makefile writes `src/revision.tex`.
- Added: `make check` (`src/tools/check_log.py`), `src/tools/install-deps.sh`, this file and `CLAUDE.md`.
- Changed: `make lint` also checks `README.md`, `CHANGELOG.md` and `outline.md`.
- Changed: the plot files have no creation date, so the same plot gives the same file.
- Fixed: the transpose sign was missing in all formulas, because Fira Math has no glyph for it in superscripts. It is now a sans-serif T.
- Removed: `thesis.pdf` from the repository. The PDF is now in the releases.

### 2026-10-11: Move the thesis from lolcats

Issues: none

- Added: the outline and the thesis draft in the JKU template, with their history, from `docs/thesis` of mahdikhashan/lolcats (pull request #1).
