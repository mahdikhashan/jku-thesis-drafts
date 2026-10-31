"""Make the new plots of the thesis.

Every number of the LoLCATs pipeline comes from the project notes in docs/ of mahdikhashan/jku-thesis-docs. The numbers
of the reference pipeline (mahdikhashan/lizard-reproduction) come from the runs that the author gave on 2026-10-25
and 2026-10-31: the evaluations in data/reference, the XAI results in data/experiments/*/reference_*.json and the
attention weights in data/attention_weights_head0.json. The comment above each data block names the source. The
per-subject MMLU values of the LoLCATs pipeline come from data/mmlu_per_subject.csv.

Output: vector PDF files in figures/. Run from the folder src:
    python plots/make_plots.py
"""
import csv
import datetime as dt
import pathlib
import subprocess

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

SRC = pathlib.Path(__file__).resolve().parent.parent
OUT = SRC / 'figures'
OUT.mkdir(exist_ok=True)

# Palette: two hues from the JKU template (jkureport.sty), each in two shades, and greys.
# The hue gives the pipeline, the shade gives the model. Each model has the same color in all plots:
#   green: the LoLCATs pipeline. Light: the first Lizard model (and the runs without RoPE in the window).
#          Dark: window_rope (and the runs with RoPE in the window).
#   blue:  the reference pipeline (lizard-reproduction). Dark (JKU blue): PyTorch. Light: Triton.
#   greys: the teacher (dark), the paper, the LoLCATs control and other runs (middle), background runs (light).
# The dataviz validator passes the four colors on white for all pairs (worst normal-vision Delta E 15.6,
# worst CVD Delta E 15.2). The light green has a contrast below 3:1, so its marks have labels or a legend.
JKU_BLUE = '#046E98'
FIRST, ROPE = '#70BD71', '#317033'
PYTORCH, TRITON = JKU_BLUE, '#3A9DD6'
JKU_GREY, JKU_DARK_GREY = '#808288', '#5A5A5A'
TEACHER, OTHER, FAINT = JKU_DARK_GREY, JKU_GREY, '#B3B4B8'
SURFACE = '#FFFFFF'
INK, INK2, MUTED = '#000000', JKU_DARK_GREY, JKU_GREY
GRID, AXIS = '#E3E4E6', '#B3B4B8'
MARKERS = ['o', 's', '^', 'D', 'v', 'P']


def _mix(c1, c2, f):
    a = np.array([int(c1[i:i + 2], 16) for i in (1, 3, 5)], float)
    b = np.array([int(c2[i:i + 2], 16) for i in (1, 3, 5)], float)
    return '#%02X%02X%02X' % tuple(np.round(a + (b - a) * f).astype(int))


# Sequential ramp of JKU blue: light tint to dark shade
BLUE_RAMP = [_mix('#FFFFFF', JKU_BLUE, f) for f in np.linspace(0.18, 1.0, 9)] + \
            [_mix(JKU_BLUE, '#012A3B', f) for f in np.linspace(0.25, 1.0, 4)]
SEQ = LinearSegmentedColormap.from_list('jkublue', ['#FFFFFF'] + BLUE_RAMP)

# The text font of the thesis (Latin Modern Sans), from TeX Live. The formulas use Computer Modern
# (mathtext 'cm'), as the text. Latin Modern is an OpenType font with CFF outlines, so the PDF files
# embed it as Type 3 (pdf.fonttype 3). Type 42 embedding would store CFF data as TrueType.
FONT = 'DejaVu Sans'
for _name in ('lmsans10-regular.otf', 'lmsans10-bold.otf', 'lmsans10-oblique.otf'):
    _path = subprocess.run(['kpsewhich', _name], capture_output=True, text=True).stdout.strip()
    if _path:
        font_manager.fontManager.addfont(_path)
        FONT = 'Latin Modern Sans'

TEXT_WIDTH = 5.3  # inches, the text width of the JKU template (384 pt)

plt.rcParams.update({
    'font.family': FONT, 'font.size': 8.5, 'axes.titlesize': 9, 'axes.labelsize': 8.5,
    'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8,
    'text.color': INK, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
    'axes.edgecolor': AXIS, 'axes.linewidth': 0.8, 'axes.facecolor': SURFACE, 'figure.facecolor': 'white',
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6, 'grid.linestyle': '-',
    'axes.axisbelow': True, 'axes.spines.top': False, 'axes.spines.right': False,
    'legend.frameon': False, 'lines.linewidth': 1.6, 'lines.solid_capstyle': 'round',
    'mathtext.fontset': 'cm', 'pdf.fonttype': 3, 'savefig.bbox': 'tight', 'savefig.pad_inches': 0.03,
})


def save(fig, name):
    # No creation date in the file: the same plot gives the same bytes, so git shows only real changes.
    fig.savefig(OUT / f'{name}.pdf', metadata={'CreationDate': None})
    plt.close(fig)
    print('wrote', name)


def bar_labels(ax, bars, fmt='{:.1f}', dy=0.8, size=7, err=None):
    for k, b in enumerate(bars):
        top = b.get_height() + (err[k] if err is not None else 0)
        ax.text(b.get_x() + b.get_width() / 2, top + dy, fmt.format(b.get_height()),
                ha='center', va='bottom', fontsize=size, color=INK2)


# Number of questions of each task (the benchmark table of chapter 2, tab:benchmarks)
N_QUESTIONS = {'MMLU': 14042, 'PIQA': 1838, 'ARC-Easy': 2376, 'ARC-Challenge': 1172, 'HellaSwag': 10042,
               'WinoGrande': 1267}
ERR_STYLE = dict(ecolor=INK, elinewidth=0.8, capsize=1.8, capthick=0.8)


def binomial_se(acc, n):
    """Binomial SE in points of an accuracy in % on n questions: the SE that the harness reports.
    The runs have one seed each, so the plots show no variance from seed to seed."""
    p = np.asarray(acc, float) / 100
    return 100 * np.sqrt(p * (1 - p) / n)


def spread(values, gap):
    """Label positions near the values, at least gap apart, in the same order as the values."""
    order = np.argsort(values)
    pos = np.array(values, float)[order]
    for k in range(1, len(pos)):
        pos[k] = max(pos[k], pos[k - 1] + gap)
    pos -= (pos - np.sort(values)).mean()
    out = np.empty_like(pos)
    out[order] = pos
    return out


# The reference pipeline (mahdikhashan/lizard-reproduction), harness version 0.4: evaluations of 2026-10-25
# (stage 2) and 2026-10-31 (stage 1, and MMLU with the answer letters). data/reference has the JSON files.
REF = SRC / 'data' / 'reference'
REF_FILES = {'teacher': 'lizard-1b-mse1000-eval-llama',
             'pytorch_stage1': 'lizard-1b-mse1000-20261024-232317-stage1-eval-lizard',
             'pytorch_stage2': 'lizard-1b-mse1000-20261025-023701-stage2-eval-lizard',
             'triton_stage1': 'lizard-1b-mse1000-triton-20261025-201733-stage1-eval-lizard',
             'triton_stage2': 'lizard-1b-mse1000-triton-20261025-223935-stage2-eval-lizard'}
TASK_KEYS = {'PIQA': 'piqa', 'ARC-Easy': 'arc_easy', 'MMLU': 'mmlu'}


def ref_eval(model, tasks='all'):
    import json
    return json.load(open(REF / f'{REF_FILES[model]}-{tasks}.json'))


def ref_score(model, task):
    return ref_eval(model)['scores'][TASK_KEYS[task]]


# 1. Which keys each attention gets weight from (a toy example, no data)
def attention_patterns():
    n, w, gamma = 20, 5, 0.82
    i, j = np.meshgrid(np.arange(n), np.arange(n), indexing='ij')
    causal = (j <= i).astype(float)
    window = ((j <= i) & (j > i - w)).astype(float)
    gated = np.where(j <= i, gamma ** (i - j), 0.0)
    fig, axes = plt.subplots(1, 3, figsize=(TEXT_WIDTH, 2.35))
    panels = [(0.7 * causal, '(a) Softmax attention'),
              (window, f'(b) Window branch (w = {w})'),
              (gated, '(c) Gated branch')]
    for ax, (m, title) in zip(axes, panels):
        shown = m.copy()
        if ax is axes[1]:
            shown = np.concatenate([np.full((n, 1), 0.55), np.full((n, 1), np.nan), shown], axis=1)
        ax.imshow(shown, cmap=SEQ, vmin=0, vmax=1, interpolation='nearest')
        ax.set_title(title, color=INK, pad=4)
        ax.set_xticks([]), ax.set_yticks([])
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(True), s.set_color(AXIS)
        ax.set_xlabel('key position $j$', labelpad=2)
    axes[0].set_ylabel('query position $i$', labelpad=2)
    axes[1].annotate('sinks', (0, n - 0.5), xytext=(0, -9), textcoords='offset points', fontsize=6.5,
                     color=INK2, ha='center', va='top')
    fig.subplots_adjust(wspace=0.12)
    save(fig, 'attention_patterns')


# 2. First Lizard model against the teacher and the paper (docs/07-results.md, Summary)
def scores_first_model():
    tasks = ['MMLU (5-shot)', 'PIQA', 'ARC-Easy']
    series = [('First Lizard model (this work)', [23.3, 67.95, 54.8]),
              ('Teacher, this harness', [31.7, 74.43, 65.32]),
              ('Lizard 1B, paper', [29.8, 74.8, 65.6]),
              ('Teacher 1B, paper', [31.0, 74.1, 65.4])]
    chance = [25, 50, 25]
    n = [N_QUESTIONS[t] for t in ('MMLU', 'PIQA', 'ARC-Easy')]
    x = np.arange(len(tasks))
    width = 0.19
    fig, ax = plt.subplots(figsize=(TEXT_WIDTH, 2.6))
    for k, (name, vals) in enumerate(series):
        # Error bars only for the runs of this work. The paper reports no SE.
        err = binomial_se(vals, n) if k < 2 else None
        bars = ax.bar(x + (k - 1.5) * width, vals, width * 0.92, color=[FIRST, TEACHER, OTHER, FAINT][k], label=name,
                      edgecolor=SURFACE, linewidth=0.6, yerr=err, error_kw=ERR_STYLE)
        bar_labels(ax, bars, size=6.5, err=err)
    for xi, c in zip(x, chance):
        ax.plot([xi - 2.1 * width, xi + 2.1 * width], [c, c], color=INK2, lw=0.9)
        ax.text(xi + 2.15 * width, c, 'chance', fontsize=6.5, color=INK2, va='center')
    ax.set_xticks(x, tasks)
    ax.set_ylabel('Accuracy (%)')
    ax.set_ylim(0, 100)
    ax.set_yticks(range(0, 90, 10))
    ax.grid(axis='x', visible=False)
    ax.legend(ncol=2, loc='upper left', bbox_to_anchor=(0, 1.03))
    save(fig, 'scores_first_model')


# 3. Stage 1 loss against PIQA and ARC-Easy after stage 1
# docs/14-liger-gla.md section 5, docs/experiments/xai-position-mse.md (accuracy table),
# docs/experiments/window-rope.md, window-rope-hybrid.md, lolcats-control.md
def loss_vs_accuracy():
    runs = [  # name, loss, PIQA, ARC-Easy, group
        ('Run 1 (fd128)', 3.2549, 57.6, 39.0, 0),
        ('Paper LR, bf16', 8.1641, 55.8, 34.1, 0),
        ('Paper LR, float32', 4.9478, 57.7, 35.7, 0),
        ('Config 1', 3.9764, 57.3, 36.5, 0),
        ('Config 2', 3.5092, 57.5, 35.6, 0),
        ('C1', 3.8092, 57.5, 34.6, 0),
        ('R1b', 3.0542, 55.9, 29.9, 0),
        ('window_rope', 1.2290, 61.5, 43.3, 1),
        ('window_rope + hybrid', 1.6172, 58.9, 36.0, 1),
        ('LoLCATs attention', 0.4442, 73.5, 62.8, 2),
    ]
    # Reference pipeline: 1000 x the mean layer MSE on 16 held-out sequences (data/experiments/xai-layer-wise-mse,
    # reference_*_stage1.json) and the stage 1 evaluation in harness version 0.4 (data/reference)
    for g, model, name in ((3, 'pytorch', 'Reference, PyTorch and Triton'), (4, 'triton', 'Reference, Triton')):
        loss = _load('xai-layer-wise-mse', f'reference_{model}_stage1')['loss']
        runs.append((name, loss, ref_score(f'{model}_stage1', 'PIQA'), ref_score(f'{model}_stage1', 'ARC-Easy'), g))
    groups = ['Lizard, window without RoPE', 'Lizard, RoPE in the window', 'LoLCATs attention',
              'Reference, PyTorch', 'Reference, Triton']
    GROUPS = [FIRST, ROPE, OTHER, PYTORCH, TRITON]
    teacher = (74.43, 65.32)
    label_at = {  # label positions in data coordinates (x, y) for each panel, with a thin leader line
        2: {'Run 1 (fd128)': (4.6, 55.2), 'Paper LR, bf16': (5.0, 53.0), 'R1b': (1.25, 53.5), 'window_rope': (1.6, 66.0),
            'window_rope + hybrid': (0.38, 56.0), 'LoLCATs attention': (0.62, 70.0),
            'Reference, PyTorch and Triton': (1.9, 63.0)},
        3: {'Run 1 (fd128)': (4.6, 47.0), 'Paper LR, bf16': (5.2, 28.0), 'R1b': (1.4, 27.5), 'window_rope': (0.38, 50.0),
            'window_rope + hybrid': (0.38, 32.0), 'LoLCATs attention': (0.62, 57.0),
            'Reference, PyTorch and Triton': (0.6, 24.2)}}
    fig, axes = plt.subplots(1, 2, figsize=(TEXT_WIDTH, 2.9), sharex=True)
    for ax, col, title, t in ((axes[0], 2, 'PIQA after stage 1', teacher[0]),
                              (axes[1], 3, 'ARC-Easy after stage 1', teacher[1])):
        for g in range(len(groups)):
            pts = [r for r in runs if r[4] == g]
            accs = [r[col] for r in pts]
            ax.errorbar([r[1] for r in pts], accs, yerr=binomial_se(accs, N_QUESTIONS[title.split()[0]]),
                        fmt='none', ecolor=GROUPS[g], elinewidth=0.8, capsize=1.5, capthick=0.8, zorder=2)
            ax.scatter([r[1] for r in pts], accs, s=28, color=GROUPS[g], marker=MARKERS[g],
                       edgecolor=SURFACE, linewidth=1.0, zorder=3, label=groups[g])
        for r in runs:
            if r[0] in label_at[col]:
                ax.annotate(r[0], (r[1], r[col]), xytext=label_at[col][r[0]], textcoords='data', fontsize=6.3,
                            color=INK2, ha='left', va='center',
                            arrowprops=dict(arrowstyle='-', color=MUTED, lw=0.5, shrinkA=1, shrinkB=3))
        ax.axhline(t, color=INK2, lw=0.9)
        ax.text(0.42, t + 0.8, 'teacher (b281b09)', fontsize=6.5, color=INK2)
        ax.set_xscale('log')
        ax.set_xticks([0.5, 1, 2, 4, 8], ['0.5', '1', '2', '4', '8'])
        ax.minorticks_off()
        ax.set_xlim(0.35, 12)
        ax.set_title(title)
        ax.set_xlabel('Stage 1 validation loss (log scale)')
    axes[0].set_ylabel('Accuracy (%)')
    axes[0].set_ylim(52, 78)
    axes[1].set_ylim(22, 70)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=3, loc='lower center', bbox_to_anchor=(0.5, -0.06), columnspacing=1.2,
               handletextpad=0.3, fontsize=7.5)
    fig.subplots_adjust(bottom=0.29, wspace=0.22)
    save(fig, 'loss_vs_accuracy')


# 4. From stage 1 to stage 2 (docs/experiments/stage-difference.md, stage2-config1.md, window-rope.md)
#    Reference pipeline: harness version 0.4 (data/reference), teacher PIQA 74.6, ARC-Easy 65.4
def stage1_to_stage2():
    models = [('First Lizard model', FIRST, (57.6, 67.95), (39.0, 54.8)),
              ('Config 1 (paper recipe)', OTHER, (57.3, 67.7), (36.5, 54.9)),
              ('window_rope', ROPE, (61.5, 73.1), (43.3, 63.8))]
    for name, model, color in (('Reference, PyTorch', 'pytorch', PYTORCH), ('Reference, Triton', 'triton', TRITON)):
        models.append((name, color, *[tuple(ref_score(f'{model}_stage{s}', task) for s in (1, 2))
                                      for task in ('PIQA', 'ARC-Easy')]))
    teacher = {'PIQA': (74.43, ref_score('teacher', 'PIQA')), 'ARC-Easy': (65.32, ref_score('teacher', 'ARC-Easy'))}
    fig, axes = plt.subplots(1, 2, figsize=(TEXT_WIDTH, 2.9))
    for ax, k, title, lim in ((axes[0], 2, 'PIQA', (54, 78)), (axes[1], 3, 'ARC-Easy', (28, 69))):
        dodge = np.linspace(-0.06, 0.06, len(models))
        for m, (name, color, *vals) in enumerate(models):
            v = vals[k - 2]
            ax.errorbar(np.array([0, 1]) + dodge[m], v, yerr=binomial_se(v, N_QUESTIONS[title]), color=color,
                        marker=MARKERS[m], ms=4.5, mec=SURFACE, mew=1.0, elinewidth=0.8, capsize=1.5, capthick=0.8,
                        lw=1.2, label=name)
        gap = 0.052 * (lim[1] - lim[0])
        for s, x, ha in ((0, -0.12, 'right'), (1, 1.12, 'left')):
            vals = [mv[k][s] for mv in models]
            for v, y in zip(vals, spread(vals, gap)):
                ax.text(x, y, f'{v:.1f}', fontsize=6.5, color=INK2, va='center', ha=ha,
                        bbox=dict(fc=SURFACE, ec='none', pad=0.2))
        t_old, t_new = teacher[title]
        ax.axhline(t_old, color=INK2, lw=0.9)
        ax.axhline(t_new, color=INK2, lw=0.9, ls=(0, (3, 2)))
        ax.text(-0.42, max(t_old, t_new) + 0.4, f'teacher {t_old:.1f} (b281b09), {t_new:.1f} (0.4)', fontsize=6.3,
                color=INK2, ha='left', va='bottom')
        ax.set_xticks([0, 1], ['after stage 1', 'after stage 2'])
        ax.set_xlim(-0.45, 1.45)
        ax.set_ylim(*lim)
        ax.set_title(title)
        ax.grid(axis='x', visible=False)
    axes[0].set_ylabel('Accuracy (%)')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=3, loc='lower center', bbox_to_anchor=(0.5, -0.06), columnspacing=1.2,
               handletextpad=0.4)
    fig.subplots_adjust(bottom=0.25, wspace=0.25)
    save(fig, 'stage1_to_stage2')


# 5. Share of the teacher score (docs/07-results.md section 6, docs/experiments/window-rope.md,
#    lolcats-control.md, docs/experiments/stage-difference.md). Teacher of commit b281b09: PIQA 74.43,
#    ARC-Easy 65.32. The reference models are shown against the teacher of harness version 0.4 (data/reference).
def percent_of_teacher():
    b281b09 = {'PIQA': 74.43, 'ARC-Easy': 65.32}
    v04 = {task: ref_score('teacher', task) for task in ('PIQA', 'ARC-Easy')}
    models = [('First Lizard model,\nafter stage 1', 57.6, 39.0, b281b09, FIRST, 1),
              ('First Lizard model,\nafter stage 2', 67.95, 54.8, b281b09, FIRST, 2),
              ('window_rope,\nafter stage 1', 61.5, 43.3, b281b09, ROPE, 1),
              ('window_rope,\nafter stage 2', 73.1, 63.8, b281b09, ROPE, 2),
              ('LoLCATs attention,\nafter stage 1 only', 73.5, 62.8, b281b09, OTHER, 1)]
    for name, model, color in (('PyTorch', 'pytorch', PYTORCH), ('Triton', 'triton', TRITON)):
        for s in (1, 2):
            models.append((f'Reference, {name},\nafter stage {s}', ref_score(f'{model}_stage{s}', 'PIQA'),
                           ref_score(f'{model}_stage{s}', 'ARC-Easy'), v04, color, s))
    y = np.arange(len(models))[::-1]
    fig, ax = plt.subplots(figsize=(TEXT_WIDTH, 4.3))
    for yi in y:
        ax.axhline(yi, color=GRID, lw=0.6, zorder=0)
    for k, (task, col) in enumerate((('PIQA', 1), ('ARC-Easy', 2))):
        vals = [100 * m[col] / m[3][task] for m in models]
        # The binomial SE of the model score, as a share of the teacher score. It ignores the SE of the teacher.
        err = [binomial_se(m[col], N_QUESTIONS[task]) * 100 / m[3][task] for m in models]
        for v, yi, e, m in zip(vals, y, err, models):
            c = m[4]
            ax.errorbar(v, yi, xerr=e, fmt='none', ecolor=c, elinewidth=0.8, capsize=1.8, capthick=0.8, zorder=2)
            ax.scatter(v, yi, s=30, color=c if m[5] == 2 else SURFACE, marker=MARKERS[k], edgecolor=c,
                       linewidth=1.1, zorder=3)
        ax.scatter([], [], s=30, color=INK2, marker=MARKERS[k], edgecolor=SURFACE, linewidth=1.0, label=task)
        for v, yi in zip(vals, y):
            ax.annotate(f'{v:.1f}', (v, yi), xytext=(0, 5 if k == 0 else -10), textcoords='offset points',
                        ha='center', fontsize=6.5, color=INK2)
    ax.scatter([], [], s=30, color=SURFACE, marker='o', edgecolor=INK2, linewidth=1.1, label='after stage 1 (open)')
    ax.axvline(100, color=INK2, lw=0.9)
    ax.text(99.6, len(models) - 0.55, 'teacher = 100%', fontsize=6.8, color=INK2, ha='right')
    ax.set_yticks(y, [m[0] for m in models], fontsize=7.2)
    ax.set_ylim(-0.6, len(models) - 0.3)
    ax.set_xlim(44, 104)
    ax.set_xlabel('Accuracy as a share of the teacher in the same harness (%)')
    ax.grid(axis='y', visible=False)
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, -0.2), ncol=3)
    save(fig, 'percent_of_teacher')


# 5b. The six benchmarks of Table 9 as a share of the teacher in the same harness.
#     window_rope and its teacher (commit b281b09): docs/experiments/window-rope.md, "Table 9 tasks",
#     docs/teacher-x0/summary.md. Reference model and its teacher (version 0.4): evaluation of 2026-10-25,
#     run lizard-1b-mse1000 of lizard-reproduction. Paper: Table 9 of the Lizard paper.
def table9_percent():
    tasks = ['PIQA', 'ARC-Easy', 'ARC-Challenge', 'HellaSwag', 'WinoGrande', 'MMLU']
    labels = ['PIQA', 'ARC-Easy', 'ARC-Chall.', 'HellaSwag', 'WinoGrande', 'MMLU']
    series = [  # name, model scores, teacher scores, with SE
        ('window_rope, LoLCATs pipeline', [73.1, 63.8, 36.1, 60.7, 59.6, 27.2],
         [74.43, 65.32, 36.3, 63.7, 60.1, 31.7], True),
        ('Reference model', [74.6, 64.1, 36.9, 64.0, 61.0, 29.7],
         [74.6, 65.4, 36.3, 63.7, 59.8, 31.9], True),
        ('Lizard, paper', [74.8, 65.6, 36.5, 64.1, 59.7, 29.8],
         [74.1, 65.4, 36.4, 63.8, 60.0, 31.0], False),
    ]
    x = np.arange(len(tasks))
    width = 0.26
    SERIES = ['#046E98', '#4CAC4E', '#9C477B']  # the earlier palette: the author keeps this figure as it is
    fig, ax = plt.subplots(figsize=(TEXT_WIDTH, 2.7))
    for k, (name, vals, teacher, has_se) in enumerate(series):
        share = [100 * v / t for v, t in zip(vals, teacher)]
        err = [binomial_se(v, N_QUESTIONS[task]) * 100 / t for v, t, task in zip(vals, teacher, tasks)] \
            if has_se else None
        xs = x + (k - 1) * width
        ax.errorbar(xs, share, yerr=err, fmt='none', ecolor=SERIES[k], elinewidth=0.8, capsize=1.8, capthick=0.8,
                    zorder=2)
        ax.scatter(xs, share, s=30, color=SERIES[k], marker=MARKERS[k], edgecolor=SURFACE, linewidth=1.0,
                   zorder=3, label=name)
        for xi, v in zip(xs, share):
            ax.text(xi, 79.2, f'{v:.0f}', ha='center', va='bottom', fontsize=6.3, color=SERIES[k])
    ax.axhline(100, color=INK2, lw=0.9)
    ax.text(len(tasks) - 0.45, 100.4, 'teacher', fontsize=6.8, color=INK2, ha='right', va='bottom')
    ax.set_xticks(x, labels)
    ax.set_ylabel('Share of the teacher (%)')
    ax.set_ylim(78, 106)
    ax.grid(axis='x', visible=False)
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, -0.33), ncol=3, columnspacing=1.2, handletextpad=0.3)
    save(fig, 'table9_percent')


# 6. Letters on MMLU (docs/experiments/window-rope/mmlu_full_summary.md). First Lizard model: only the MMLU
#    subset of 285 questions (docs/experiments/stage-difference.md). Reference models: all questions, harness
#    version 0.4 (data/reference). The teacher of version 0.4 gives 49.5, 26.1, 21.8 and 2.6, which is the
#    teacher of commit b281b09 within 0.1 points, so the plot shows one teacher.
def mmlu_letters():
    letters = ['A', 'B', 'C', 'D']

    def shares(model):
        counts = ref_eval(model, 'mmlu')['mmlu_letters']['pred']
        return [100 * counts[c] / sum(counts.values()) for c in letters]

    series = [('Right answers', [22.9, 24.7, 25.5, 26.9], FAINT),
              ('Teacher', [49.6, 26.1, 21.8, 2.6], TEACHER),
              ('First Lizard model (MMLU subset)', [98.6, 1.1, 0.4, 0.0], FIRST),
              ('window_rope', [42.3, 38.0, 18.2, 1.4], ROPE),
              ('Reference, PyTorch', shares('pytorch_stage2'), PYTORCH),
              ('Reference, Triton', shares('triton_stage2'), TRITON)]
    x = np.arange(4)
    width = 0.14
    fig, ax = plt.subplots(figsize=(TEXT_WIDTH, 2.6))
    for k, (name, vals, color) in enumerate(series):
        bars = ax.bar(x + (k - 2.5) * width, vals, width * 0.92, color=color, label=name, edgecolor=SURFACE, lw=0.5)
        bar_labels(ax, bars, fmt='{:.0f}', dy=0.8, size=5.6)
    ax.set_xticks(x, [f'"{c}"' for c in letters])
    ax.set_ylabel('Share of the questions (%)')
    ax.set_ylim(0, 108)
    ax.set_yticks(range(0, 101, 20))
    ax.grid(axis='x', visible=False)
    ax.legend(loc='upper right', ncol=2, fontsize=7.2, columnspacing=1.0, handletextpad=0.4)
    save(fig, 'mmlu_letters')


# The four MMLU subject groups of lm-eval. Applied to the reference teacher, the means over the questions give
# the group scores that lm-eval reports.
MMLU_GROUPS = {
    'STEM': 'abstract_algebra anatomy astronomy college_biology college_chemistry college_computer_science '
            'college_mathematics college_physics computer_security conceptual_physics electrical_engineering '
            'elementary_mathematics high_school_biology high_school_chemistry high_school_computer_science '
            'high_school_mathematics high_school_physics high_school_statistics machine_learning',
    'humanities': 'formal_logic high_school_european_history high_school_us_history high_school_world_history '
                  'international_law jurisprudence logical_fallacies moral_disputes moral_scenarios philosophy '
                  'prehistory professional_law world_religions',
    'social_sciences': 'econometrics high_school_geography high_school_government_and_politics '
                       'high_school_macroeconomics high_school_microeconomics high_school_psychology '
                       'human_sexuality professional_psychology public_relations security_studies sociology '
                       'us_foreign_policy',
    'other': 'business_ethics clinical_knowledge college_medicine global_facts human_aging management marketing '
             'medical_genetics miscellaneous nutrition professional_accounting professional_medicine virology'}


def mmlu_per_subject():
    """Accuracy in % for each subject: the LoLCATs columns of data/mmlu_per_subject.csv (commit b281b09) and the
    reference models and their teacher (version 0.4, data/reference)."""
    rows = list(csv.DictReader(open(SRC / 'data' / 'mmlu_per_subject.csv')))
    out = {r['subject']: {k: float(v) for k, v in r.items() if k != 'subject'} for r in rows}
    for model, col in (('teacher', 'teacher_v04'), ('pytorch_stage2', 'pytorch'), ('triton_stage2', 'triton')):
        res = ref_eval(model, 'mmlu')['results']
        for s in out:
            out[s][col] = 100 * res[f'mmlu_{s}']['acc,none']
    return out


MMLU_MODELS = [('teacher', 'Teacher (b281b09)', TEACHER), ('first_lizard', 'First Lizard model', FIRST),
               ('window_rope_stage2', 'window_rope', ROPE), ('teacher_v04', 'Teacher (0.4)', OTHER),
               ('pytorch', 'Reference, PyTorch', PYTORCH), ('triton', 'Reference, Triton', TRITON)]


# 7. MMLU by subject group: means over the questions of each group (docs/experiments/window-rope.md, finding 18)
def mmlu_groups():
    subjects = mmlu_per_subject()
    names = ['STEM', 'Humanities', 'Social sciences', 'Other']
    n = np.array([sum(int(subjects[s]['questions']) for s in g.split()) for g in MMLU_GROUPS.values()])
    x = np.arange(4)
    width = 0.13
    offsets = np.array([-2.5, -1.5, -0.5, 0.5, 1.5, 2.5]) * width + np.array([-1, -1, -1, 1, 1, 1]) * 0.02
    fig, ax = plt.subplots(figsize=(TEXT_WIDTH, 2.5))
    for k, (col, name, color) in enumerate(MMLU_MODELS):
        acc = [sum(subjects[s][col] * subjects[s]['questions'] for s in g.split()) / ng
               for g, ng in zip(MMLU_GROUPS.values(), n)]
        err = binomial_se(acc, n)
        bars = ax.bar(x + offsets[k], acc, width * 0.9, color=color, label=name, edgecolor=SURFACE, lw=0.5,
                      yerr=err, error_kw=dict(ERR_STYLE, capsize=1.2))
        bar_labels(ax, bars, fmt='{:.0f}', dy=0.3, size=5.6, err=err)
    ax.axhline(25, color=INK2, lw=0.9)
    ax.text(3.88, 25.4, 'chance', fontsize=6.5, color=INK2, ha='right', va='bottom')
    ax.set_xticks(x, [f'{g}\n({ng:,})' for g, ng in zip(names, n)])
    ax.set_ylabel('Accuracy (%)')
    ax.set_xlim(-0.5, 3.9)
    ax.set_ylim(0, 50)
    ax.grid(axis='x', visible=False)
    ax.legend(loc='upper left', ncol=3, fontsize=7.2, columnspacing=1.0, handletextpad=0.4)
    save(fig, 'mmlu_groups')


# 8. MMLU for each subject: each model against the teacher in its own harness (data/mmlu_per_subject.csv and
#    data/reference)
def mmlu_subjects():
    subjects = mmlu_per_subject().values()
    panels = [('first_lizard', 'teacher'), ('window_rope_stage2', 'teacher'), ('pytorch', 'teacher_v04'),
              ('triton', 'teacher_v04')]
    colors = {col: (name, color) for col, name, color in MMLU_MODELS}
    fig, axes = plt.subplots(1, 4, figsize=(TEXT_WIDTH, 1.75), sharey=True)
    for ax, (col, teacher) in zip(axes, panels):
        t = np.array([s[teacher] for s in subjects])
        m = np.array([s[col] for s in subjects])
        ax.plot([5, 60], [5, 60], color=AXIS, lw=0.9)
        ax.axhline(25, color=INK2, lw=0.6)
        ax.axvline(25, color=INK2, lw=0.6)
        ax.scatter(t, m, s=7, color=colors[col][1], edgecolor=SURFACE, linewidth=0.4, zorder=3)
        ax.set_xlim(5, 56), ax.set_ylim(5, 56)
        ax.set_xticks([20, 40]), ax.set_yticks([20, 40])
        ax.set_aspect('equal')
        ax.set_title(colors[col][0], fontsize=7.5, pad=3)
        ax.set_xlabel(colors[teacher][0], fontsize=7)
    axes[0].set_ylabel('Model accuracy (%)', fontsize=7.5)
    fig.subplots_adjust(wspace=0.12)
    save(fig, 'mmlu_subjects')


# 9. Weight that the gate keeps after n tokens: gamma ** n (a calculation)
def gate_decay():
    n = np.arange(0, 2049)
    gammas = [0.9, 0.99, 0.999, 0.9999]
    colors = [BLUE_RAMP[3], BLUE_RAMP[6], BLUE_RAMP[9], BLUE_RAMP[12]]
    fig, ax = plt.subplots(figsize=(TEXT_WIDTH * 0.62, 2.4))
    for g, c in zip(gammas, colors):
        ax.plot(n, g ** n, color=c, label=f'$\\gamma = {g}$')
    ax.axvline(128, color=INK2, lw=0.9)
    ax.text(140, 2e-6, 'end of the window\n(128 tokens)', fontsize=6.5, color=INK2)
    ax.set_yscale('log')
    ax.set_ylim(1e-6, 2)
    ax.set_xlim(0, 2048)
    ax.set_xticks([0, 128, 512, 1024, 1536, 2048])
    ax.set_xlabel('Distance $n$ from the query (tokens)')
    ax.set_ylabel('Weight kept, $\\gamma^n$')
    ax.legend(loc='lower left', bbox_to_anchor=(0.62, 0.02))
    save(fig, 'gate_decay')


# 10. Timeline of the project (PR history of lolcats and jku-thesis, docs/18-gap-timeline.md)
def timeline():
    events = [  # date, label, group: 0 code and infrastructure, 1 training, 2 analysis and evaluation
        ('2026-09-24', 'Reference code clean-up (jku-thesis)', 0),
        ('2026-09-26', 'Reference implementation and tests (jku-thesis)', 0),
        ('2026-09-29', 'Port to LoLCATs, Docker image, Hugging Face Jobs', 0),
        ('2026-09-29', 'Run 0 and Run 1. NaN crash and fix', 1),
        ('2026-09-30', 'Run 2. Evaluation: MMLU 23.3, PIQA 68.0', 2),
        ('2026-10-01', 'Gap analysis 1. Stage difference. Temperature', 2),
        ('2026-10-01', 'Feature dimension 32. Paper recipe in bf16 and float32', 1),
        ('2026-10-02', 'Config 1, config 2, stage 2 on config 1', 1),
        ('2026-10-02', 'Layer-wise MSE, attention weights, gap analysis 2', 2),
        ('2026-10-03', 'Lizard attention v2 with options', 0),
        ('2026-10-04', 'C1, R1, R1b. Liger and GLA review', 1),
        ('2026-10-08', 'Timeline and literature search', 2),
        ('2026-10-09', 'LoLCATs control. Position MSE. Branch fit', 2),
        ('2026-10-10', 'window_rope stage 1 and 2. hybrid. Teacher baseline', 1),
        ('2026-10-11', 'MMLU on all questions: 27.2 against 31.7', 2),
    ]
    names = ['Code and infrastructure', 'Training runs', 'Evaluation and analysis']
    EVENTS = [BLUE_RAMP[4], BLUE_RAMP[8], BLUE_RAMP[12]]
    fig, ax = plt.subplots(figsize=(TEXT_WIDTH, 3.6))
    start = dt.date(2026, 9, 23)
    ys = np.arange(len(events))[::-1]
    for y, (d, label, g) in zip(ys, events):
        day = (dt.date.fromisoformat(d) - start).days
        ax.scatter(day, y, s=30, color=EVENTS[g], marker=MARKERS[g], edgecolor=SURFACE, linewidth=1.0, zorder=3)
        ax.text(day + 0.45, y, label, va='center', fontsize=6.8, color=INK)
    ticks = [dt.date(2026, 9, 24) + dt.timedelta(days=k) for k in range(0, 19, 3)]
    ax.set_xticks([(t - start).days for t in ticks], [t.strftime('%d %b') for t in ticks])
    ax.set_xlim(0, 28)
    ax.set_yticks([])
    ax.set_ylim(-1, len(events))
    ax.grid(axis='y', visible=False)
    ax.spines['left'].set_visible(False)
    for g, name in enumerate(names):
        ax.scatter([], [], s=30, color=EVENTS[g], marker=MARKERS[g], label=name)
    ax.legend(loc='lower left', bbox_to_anchor=(0, -0.3), ncol=3)
    save(fig, 'timeline')


# 11-14. Redraws of four XAI figures of the project notes, from their JSON files in docs/experiments.
# data/experiments has copies of the JSON files that these plots read.
EXP = SRC / 'data' / 'experiments'


def _load(folder, name):
    import json
    return json.load(open(EXP / folder / f'{name}.json'))


# Reference pipeline: the same metrics on 16 held-out Alpaca sequences of 2048 tokens (32,768 tokens), which the
# training does not use (lizard-reproduction, src/xai.py, data/experiments/*/reference_*.json)
# PyTorch and Triton give almost the same values, so the PyTorch lines are wider and lie below the Triton lines.
REFERENCE_LINES = [('reference_pytorch_stage1', 'Reference, PyTorch, stage 1', PYTORCH, '-', 's', 2.6),
                   ('reference_pytorch_stage2', 'Reference, PyTorch, stage 2', PYTORCH, (0, (3, 1.5)), 's', 2.6),
                   ('reference_triton_stage1', 'Reference, Triton, stage 1', TRITON, '-', '^', 1.0),
                   ('reference_triton_stage2', 'Reference, Triton, stage 2', TRITON, (0, (3, 1.5)), '^', 1.0)]


def _layer_lines(ax, key, scale, lines):
    layers = np.arange(16)
    for name, label, color, ls, marker, *lw in lines:
        d = _load('xai-layer-wise-mse', name)
        ax.plot(layers, [l[key] * scale for l in d['layers']], color=color, ls=ls, lw=(lw or [1.3])[0],
                marker=marker, ms=2.8, mec=SURFACE, mew=0.5, label=label)


# 11. Layer-wise MSE of the Lizard stage 1 runs and the LoLCATs control (docs/experiments/xai-layer-wise-mse)
def xai_layer_mse():
    others = ['fd32_lolcats', 'fd32_paper_bf16', 'fd32_paper_fp32', 'config1', 'v2_alphahead', 'v2_perhead_hybrid']
    lines = [('fd128_lolcats', 'First Lizard model (Run 1)', FIRST, '-', 'o'),
             ('v2_window_rope', 'window_rope', ROPE, '-', 'D')] + REFERENCE_LINES + \
            [('lolcats_attention_fd128', 'LoLCATs attention (control)', OTHER, '-', 'o')]
    layers = np.arange(16)
    fig, axes = plt.subplots(1, 2, figsize=(TEXT_WIDTH, 3.1))
    for ax, key, scale, title in ((axes[0], 'mse', 1000.0, '(a) 1000 × MSE (scale of the stage 1 loss)'),
                                  (axes[1], 'relative_mse', 1.0, '(b) Relative MSE (log scale)')):
        for k, name in enumerate(others):
            d = _load('xai-layer-wise-mse', name)
            ax.plot(layers, [l[key] * scale for l in d['layers']], color=FAINT, lw=0.8,
                    label='6 other Lizard runs without RoPE' if k == 0 else None)
        _layer_lines(ax, key, scale, lines)
        ax.set_title(title)
        ax.set_xlabel('Layer')
        ax.set_xticks([0, 3, 6, 9, 12, 15])
    axes[1].set_yscale('log')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=3, loc='lower center', bbox_to_anchor=(0.5, -0.03), fontsize=7,
               columnspacing=1.0, handletextpad=0.4)
    fig.subplots_adjust(bottom=0.36, wspace=0.28)
    save(fig, 'xai_layer_mse')


# 12. Layer-wise MSE of window_rope against Run 1, the reference models and the control
#     (docs/experiments/xai-layer-wise-mse)
def rope_layer_mse():
    lines = [('fd128_lolcats', 'Lizard Run 1', FIRST, '-', 'o'),
             ('v2_window_rope', 'window_rope', ROPE, '-', 'D')] + REFERENCE_LINES + \
            [('lolcats_attention_fd128', 'LoLCATs control', OTHER, '-', 'o')]
    fig, axes = plt.subplots(1, 2, figsize=(TEXT_WIDTH, 3.0))
    for ax, key, scale, title in ((axes[0], 'mse', 1000.0, '(a) 1000 × MSE for each layer'),
                                  (axes[1], 'relative_mse', 1.0, '(b) Relative MSE (log scale)')):
        _layer_lines(ax, key, scale, lines)
        ax.set_title(title)
        ax.set_xlabel('Layer')
        ax.set_xticks([0, 3, 6, 9, 12, 15])
    axes[1].set_yscale('log')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=3, loc='lower center', bbox_to_anchor=(0.5, -0.03), fontsize=7,
               columnspacing=1.0, handletextpad=0.4)
    fig.subplots_adjust(bottom=0.33, wspace=0.28)
    save(fig, 'rope_layer_mse')


def _heatmap(ax, matrix, cols, title, norm, fmt, size=5.2, xsize=6.8):
    ax.imshow(matrix, cmap=SEQ, norm=norm, aspect='auto', interpolation='nearest')
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            v = matrix[i, j]
            shade = norm(v) if callable(norm) else v
            ax.text(j, i, fmt(v), ha='center', va='center', fontsize=size,
                    color='white' if shade > 0.55 else INK)
    ax.set_xticks(range(len(cols)), cols, fontsize=xsize)
    ax.set_yticks(range(matrix.shape[0]), range(matrix.shape[0]), fontsize=6.5)
    ax.set_title(title, fontsize=8)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)


STAGE1_PANELS = [('fd128_lolcats', 'Lizard Run 1'), ('v2_window_rope', 'window_rope'),
                 ('reference_pytorch_stage1', 'Reference, PyTorch'), ('reference_triton_stage1', 'Reference, Triton')]


# 13. Branch decomposition at positions 0-127 after stage 1 (docs/experiments/xai-branch-fit)
def rope_branch_fit():
    from matplotlib.colors import LogNorm
    sets = ['G', 'W', 'WR', 'G+W', 'G+WR', 'trained']
    norm = LogNorm(vmin=1e-3, vmax=1.0, clip=True)
    fig, axes = plt.subplots(1, 4, figsize=(TEXT_WIDTH, 3.4))
    for ax, (name, title) in zip(axes, STAGE1_PANELS):
        d = _load('xai-branch-fit', name)
        m = np.array([[l['fits']['0–127'][s]['relative_error'] for s in sets] for l in d['layers']])
        _heatmap(ax, m, sets, title, norm, lambda v: f'{v:.2f}'.lstrip('0') if v >= 0.005 else '<.01', size=4.4,
                 xsize=5.8)
        ax.tick_params(axis='x', labelrotation=90)
    for ax in axes[1:]:
        ax.set_yticks([])
    axes[0].set_ylabel('Layer')
    fig.subplots_adjust(wspace=0.06)
    save(fig, 'rope_branch_fit')


# 14. Relative MSE by layer and position bucket after stage 1 (docs/experiments/xai-position-mse)
def rope_position_heatmap():
    from matplotlib.colors import Normalize
    buckets = ['0–127', '128–511', '512–2047']
    norm = Normalize(vmin=0.0, vmax=0.72)
    fig, axes = plt.subplots(1, 4, figsize=(TEXT_WIDTH, 3.3))
    for ax, (name, title) in zip(axes, STAGE1_PANELS):
        d = _load('xai-position-mse', name)
        m = np.array([[b['relative_mse'] for b in l['buckets']] for l in d['layers']])
        _heatmap(ax, m, buckets, title, norm, lambda v: f'{v:.2f}', size=5.0, xsize=5.6)
        ax.set_xlabel('Query positions', fontsize=7)
    for ax in axes[1:]:
        ax.set_yticks([])
    axes[0].set_ylabel('Layer')
    fig.subplots_adjust(wspace=0.08)
    save(fig, 'rope_position_heatmap')


# 15. Attention weights of head 0 for one sample of 1,024 tokens: the last 32 queries against the first and the
#     last 32 keys. LoLCATs pipeline: lizard-in-lolcats, scripts/attention_weights.py. Reference pipeline:
#     lizard-reproduction, src/xai.py, on the same sample. data/attention_weights_head0.json has the crops of
#     the teacher and the eight checkpoints, the mean Lizard row sum and the mean TV distance of each head.
def attention_weights():
    import json
    d = json.load(open(SRC / 'data' / 'attention_weights_head0.json'))
    rows = [('teacher', 'Teacher')] + [(f'{m}_stage{s}', f'{name}, stage {s}')
                                       for m, name in (('first', 'First Lizard model'), ('rope', 'window_rope'),
                                                       ('pytorch', 'Reference, PyTorch'),
                                                       ('triton', 'Reference, Triton')) for s in (1, 2)]
    q = d['queries']
    crops = {k: [np.array(c) / (d['row_sum'][k][i] if k != 'teacher' else 1.0) for i, c in enumerate(v)]
             for k, v in d['crops'].items()}
    fig, axes = plt.subplots(len(rows), len(d['layers']), figsize=(TEXT_WIDTH, 6.6))
    for c, layer in enumerate(d['layers']):
        vmax = max(crops[k][c].max() for k, _ in rows)
        for r, (k, name) in enumerate(rows):
            ax = axes[r][c]
            ax.imshow(crops[k][c], cmap=SEQ, vmin=0, vmax=vmax, aspect='auto', interpolation='nearest')
            ax.axvline(q - 0.5, color=INK2, ls=(0, (2, 1.5)), lw=0.6)
            if k != 'teacher':
                ax.text(2 * q - 1.5, 1, f'TV {d["tv_distance"][k][c]:.2f}', fontsize=5, color=INK2, ha='right',
                        va='top')
            ax.set_xticks([]), ax.set_yticks([])
            ax.grid(False)
            for s in ax.spines.values():
                s.set_color(AXIS), s.set_linewidth(0.5)
            if r == 0:
                ax.set_title(f'Layer {layer}', fontsize=7.5, pad=3)
            if c == 0:
                ax.set_ylabel(name, fontsize=6.3, rotation=0, ha='right', va='center', labelpad=3)
        axes[-1][c].set_xticks([q / 2 - 0.5, 1.5 * q - 0.5], ['first 32', 'last 32'], fontsize=5.8)
        axes[-1][c].tick_params(length=0, pad=2)
    fig.subplots_adjust(hspace=0.12, wspace=0.06)
    save(fig, 'attention_weights')


# 16. Forward time of the gated branch on one A10 (docs/lizard-reproduction-kernels.md, Results). Lizard:
#     kernels.gla of lizard-reproduction. GLA: chunk_gla, Simple GLA: chunk_simple_gla of flash-linear-attention.
#     32 heads, head dimension 128, bf16. Paper: the speedup of Lizard over GLA in Table 3 of the Lizard paper (A100).
def kernel_latency():
    shapes = ['16 × 2048', '16 × 4096', '16 × 8192', '32 × 8192']
    kernels = [('GLA (chunk_gla)', [16.93, 34.35, 73.20, None], OTHER),
               ('Simple GLA (chunk_simple_gla)', [7.88, 16.32, 33.45, 64.35], FAINT),
               ('Lizard (this work, Triton)', [5.58, 11.08, 23.88, 45.58], TRITON)]
    paper = [1.32, 1.35, 1.36, 1.36]
    x = np.arange(len(shapes))
    width = 0.27
    fig, axes = plt.subplots(1, 2, figsize=(TEXT_WIDTH, 2.9), gridspec_kw=dict(width_ratios=[1.3, 1]))
    ax = axes[0]
    for k, (name, times, color) in enumerate(kernels):
        xs = x + (k - 1) * width
        ax.bar(xs, [t or 0 for t in times], width * 0.92, color=color, label=name, edgecolor=SURFACE, lw=0.5)
        for xi, t in zip(xs, times):
            ax.text(xi, (t or 0) + 1.2, f'{t:.1f}' if t else 'out of\nmemory', ha='center', va='bottom',
                    fontsize=5.4, color=INK2, linespacing=0.9)
    ax.set_xlabel('Batch × length (tokens)')
    ax.set_ylabel('Forward time (ms)')
    ax.set_ylim(0, 84)
    ax.set_title('(a) Time on one A10')
    ax.grid(axis='x', visible=False)
    ax = axes[1]
    gla, simple, lizard = (k[1] for k in kernels)
    w = 0.36
    for k, (other, color) in enumerate(((gla, OTHER), (simple, FAINT))):
        xs = x + (k - 0.5) * w
        vals = [o / l if o else None for o, l in zip(other, lizard)]
        ax.bar(xs, [v or 0 for v in vals], w * 0.92, color=color, edgecolor=SURFACE, lw=0.5)
        for xi, v in zip(xs, vals):
            ax.text(xi, (v or 0) + 0.06, f'{v:.1f}×' if v else '–', ha='center', va='bottom', fontsize=5.6,
                    color=INK2)
    ax.scatter(x - 0.5 * w, paper, s=22, marker='D', color=TEACHER, edgecolor=SURFACE, linewidth=0.8, zorder=3,
               label='Paper (A100): GLA time / Lizard time')
    ax.axhline(1, color=INK2, lw=0.8)
    ax.set_xticks(x, [t.replace(' × ', ' ×\n') for t in shapes], fontsize=7)
    ax.set_xlabel('Batch × length (tokens)')
    ax.set_ylabel('Other kernel / Lizard')
    ax.set_ylim(0, 3.6)
    ax.set_title('(b) Speedup of the Lizard kernel')
    ax.grid(axis='x', visible=False)
    axes[0].set_xticks(x, [t.replace(' × ', ' ×\n') for t in shapes], fontsize=7)
    handles, labels = axes[0].get_legend_handles_labels()
    h2, l2 = axes[1].get_legend_handles_labels()
    fig.legend(handles + h2, labels + l2, ncol=2, loc='lower center', bbox_to_anchor=(0.5, -0.03), fontsize=7,
               columnspacing=1.2, handletextpad=0.4)
    fig.subplots_adjust(bottom=0.36, wspace=0.28)
    save(fig, 'kernel_latency')


# 17. Training loss of the reference pipeline with the PyTorch code and with the Triton kernels, from W&B
#     (data/reference/curves.json, docs/lizard-reproduction-xai.md). Time for each step: docs/lizard-reproduction.md
#     and docs/lizard-reproduction-kernels.md.
def training_curves():
    import json
    d = json.load(open(REF / 'curves.json'))
    step_time = {('stage1', 'PyTorch'): '10.25 s', ('stage1', 'Triton'): '2.27 s',
                 ('stage2', 'PyTorch'): '19.9 s', ('stage2', 'Triton'): '4.95 s'}
    window = 20
    fig, axes = plt.subplots(1, 2, figsize=(TEXT_WIDTH, 2.5))
    for ax, stage, title in ((axes[0], 'stage1', '(a) Stage 1: 1000 × MSE (log scale)'),
                             (axes[1], 'stage2', '(b) Stage 2: next-token loss')):
        for label, color, lw in (('PyTorch', PYTORCH, 2.6), ('Triton', TRITON, 1.0)):
            loss = np.array(d[stage][label]['loss'])
            mean = np.convolve(loss, np.ones(window) / window, mode='valid')
            ax.plot(np.arange(window, len(loss) + 1), mean, color=color, lw=lw,
                    label=f'{label}, {step_time[(stage, label)]} for each step')
        ax.set_title(title)
        ax.set_xlabel('Step')
        ax.set_xlim(0, 1012)
        ax.set_xticks([0, 250, 500, 750, 1000])
        ax.legend(loc='upper right', fontsize=6.8, handlelength=1.6)
    axes[0].set_yscale('log')
    axes[0].set_yticks([1, 2, 5, 10, 20], ['1', '2', '5', '10', '20'])
    axes[0].minorticks_off()
    axes[0].set_ylabel('Loss')
    fig.subplots_adjust(wspace=0.25)
    save(fig, 'training_curves')


# 18. Attention weights against the teacher for each layer: the mean TV distance and the share of the window branch
#     over the 32 heads, queries from position 128, on the sample of figure 15 (data/attention_layers.json,
#     docs/lizard-reproduction-xai.md)
def attention_layers():
    import json
    d = json.load(open(SRC / 'data' / 'attention_layers.json'))['checkpoints']
    models = [('first', 'First Lizard model', FIRST, 'o', 1.3), ('rope', 'window_rope', ROPE, 'D', 1.3),
              ('pytorch', 'Reference, PyTorch', PYTORCH, 's', 2.6), ('triton', 'Reference, Triton', TRITON, '^', 1.0)]
    layers = np.arange(16)
    fig, axes = plt.subplots(2, 2, figsize=(TEXT_WIDTH, 3.9), sharex=True, sharey='row')
    for c, stage in enumerate((1, 2)):
        for r, (key, ylabel) in enumerate((('tv_distance', 'TV distance'), ('window_share', 'Window share'))):
            ax = axes[r][c]
            for m, name, color, marker, lw in models:
                ax.plot(layers, d[f'{m}_stage{stage}'][key], color=color, lw=lw, marker=marker, ms=2.8, mec=SURFACE,
                        mew=0.5, label=name)
            if key == 'window_share':
                ax.axhline(0.5, color=INK2, lw=0.8, ls=(0, (3, 2)))
                ax.text(15, 0.515, r'limit for $\alpha = 1$', fontsize=6.3, color=INK2, ha='right', va='bottom')
            if c == 0:
                ax.set_ylabel(ylabel)
            if r == 0:
                ax.set_title(f'After stage {stage}')
        axes[1][c].set_xlabel('Layer')
        axes[1][c].set_xticks([0, 3, 6, 9, 12, 15])
    axes[0][0].set_ylim(0, 0.65)
    axes[1][0].set_ylim(0, 0.6)
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=4, loc='lower center', bbox_to_anchor=(0.5, -0.02), fontsize=7,
               columnspacing=1.0, handletextpad=0.4)
    fig.subplots_adjust(bottom=0.16, hspace=0.18, wspace=0.08)
    save(fig, 'attention_layers')


# 19. Gate memory of the reference models: the median of 1 / (1 - gamma) in tokens for each layer, on 16 held-out
#     sequences (data/reference/gates.json, docs/lizard-reproduction-xai.md)
def gate_memory():
    import json
    d = json.load(open(REF / 'gates.json'))
    layers = np.arange(16)
    fig, ax = plt.subplots(figsize=(TEXT_WIDTH * 0.62, 2.4))
    for key, name, color, ls, lw, marker in (('pytorch_stage1', 'PyTorch, stage 1', PYTORCH, '-', 2.6, 's'),
                                             ('pytorch_stage2', 'PyTorch, stage 2', PYTORCH, (0, (3, 1.5)), 2.6, 's'),
                                             ('triton_stage1', 'Triton, stage 1', TRITON, '-', 1.0, '^'),
                                             ('triton_stage2', 'Triton, stage 2', TRITON, (0, (3, 1.5)), 1.0, '^')):
        ax.plot(layers, d[key]['gate_memory'], color=color, ls=ls, lw=lw, marker=marker, ms=2.8, mec=SURFACE, mew=0.5,
                label=name)
    for y, text in ((128, 'window (128 tokens)'), (2048, 'training length (2048 tokens)')):
        ax.axhline(y, color=INK2, lw=0.8)
        ax.text(15.3, y * 1.12, text, fontsize=6.3, color=INK2, ha='right', va='bottom')
    ax.set_yscale('log')
    ax.set_ylim(20, 1.5e5)
    ax.set_xlabel('Layer')
    ax.set_xticks([0, 3, 6, 9, 12, 15])
    ax.set_ylabel('Gate memory (tokens)')
    ax.legend(loc='lower left', ncol=2, fontsize=6.5, columnspacing=1.0, handlelength=1.8)
    save(fig, 'gate_memory')


if __name__ == '__main__':
    attention_patterns()
    scores_first_model()
    loss_vs_accuracy()
    stage1_to_stage2()
    percent_of_teacher()
    table9_percent()
    mmlu_letters()
    mmlu_groups()
    mmlu_subjects()
    gate_decay()
    timeline()
    xai_layer_mse()
    rope_layer_mse()
    rope_branch_fit()
    rope_position_heatmap()
    attention_weights()
    kernel_latency()
    training_curves()
    attention_layers()
    gate_memory()
