"""K1 visuals: hero, support chart, Turkish report chart and the English dashboard.
Headline numbers come from cikti/sayilar.json; per-headline counts come from the run's
baslik-frekanslari.csv and are asserted against sayilar.json."""
import html

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import vitrin_stil as V

SPLITS = ['train', 'validation', 'test']
CAT_EN = {'teknoloji': 'technology', 'sağlık': 'health', 'politika': 'politics', 'ekonomi': 'economy', 'spor': 'sport'}


def _freq(s, out):
    d = pd.read_csv(out / 'baslik-frekanslari.csv')
    f = d.pivot_table(index=['headline', 'category'], columns='split', values='rows', aggfunc='sum', fill_value=0)[SPLITS]
    assert int(f['train'].sum()) == s['splits']['train']['rows']
    assert int(f['test'].sum()) == s['splits']['test']['rows']
    assert len(f) == s['splits']['train']['normalized_unique']
    f['total'] = f[SPLITS].sum(axis=1)
    return f.sort_values('total', ascending=True)


def _stack(ax, f, t, lang):
    tr = lang == 'tr'
    colors = {'train': V.CONTEXT, 'validation': t['soft'], 'test': t['main']}
    y = np.arange(len(f))
    left = np.zeros(len(f))
    for sp in SPLITS:
        v = f[sp].to_numpy()
        ax.barh(y, v, left=left, color=colors[sp], height=.68, linewidth=1.2, edgecolor='white')
        left += v
    labels = [f"{h}" for h, c in f.index]
    ax.set_yticks(y, labels)
    for i, (h, c) in enumerate(f.index):
        ax.text(left[i] + 1, i, (c if tr else CAT_EN.get(c, c)), va='center', fontsize=6.6, color=V.SUBTLE)
    ax.set_xlim(0, left.max() * 1.22)
    ax.tick_params(axis='y', labelsize=7.2)
    V.clean_axes(ax, grid='x')


def _legend(fig, x, y, t, lang):
    tr = lang == 'tr'
    items = [(V.CONTEXT, 'eğitim (train)' if tr else 'train'), (t['soft'], 'doğrulama (validation)' if tr else 'validation'),
             (t['main'], 'test' if not tr else 'test')]
    for col, lab in items:
        fig.patches.append(plt.Rectangle((x, y - .012), .016, .024, transform=fig.transFigure, color=col))
        tx = fig.text(x + .022, y, lab, fontsize=7.4, color=V.INK, va='center')
        x = tx.get_window_extent(fig.canvas.get_renderer()).x1 / fig.bbox.width + .025


def hero(s, out):
    t = V.theme('K1')
    tr_ = s['splits']['train']; te = s['splits']['test']
    f = _freq(s, out)
    fig, top = V.hero_canvas(
        t, f"Reject as a benchmark: {s['pooled']['rows']:,} rows are just\n{tr_['normalized_unique']} headlines, and every test row is already in training",
        'Rows per distinct (normalised) headline, by split · each bar is one headline repeated across train, validation and test',
        f"Source: Tuğrul Kaya · Turkish news dataset, Hugging Face · observed row dates {s['pooled']['date_min']}–{s['pooled']['date_max']}")
    ax = fig.add_axes([.30, .2, .43, top - .23])
    _stack(ax, f, t, 'en')
    _legend(fig, .30, .115, t, 'en')
    x = .78
    fig.text(x, top - .02, 'WHAT A MODEL WOULD SEE', fontsize=7, weight='bold', color=V.MUTED, va='top')
    V.chip(fig, x, top - .12, f"{tr_['normalized_unique']}", '', t, size=22)
    fig.text(x, top - .205, f"distinct inputs behind\n{tr_['rows']:,} training rows", fontsize=8.2, color=V.INK, va='top', linespacing=1.3)
    lb = s['lookup_baseline']['test']
    fig.text(x, top - .32, f"{lb['seen_rows']}/{te['rows']}", fontsize=16, weight='bold', color=V.INK, va='top')
    fig.text(x, top - .395, 'test rows seen verbatim in\ntraining; a lookup table\nscores ' + f"{lb['accuracy']:.0%}", fontsize=8.2, color=V.INK, va='top', linespacing=1.3)
    fig.text(x, top - .56, 'Use only for pipeline smoke\nchecks, not for evaluation.', fontsize=7.4, color=V.MUTED, va='top', linespacing=1.35)
    V.save(fig, out / 'hero.png')


def support(s, out):
    t = V.theme('K1')
    fig, y0 = V.support_figure(t, 'More rows do not add new inputs: every split holds the same 15 headlines',
                               'Rows vs distinct normalised headlines per split', size=(8, 3.3))
    ax = fig.add_axes([.17, .1, .76, y0 - .14])
    rows = [s['splits'][k]['rows'] for k in SPLITS]
    uniq = [s['splits'][k]['normalized_unique'] for k in SPLITS]
    y = np.arange(3)
    ax.barh(y - .17, rows, height=.3, color=V.CONTEXT, linewidth=0)
    ax.barh(y + .17, uniq, height=.3, color=t['main'], linewidth=0)
    for i in y:
        ax.text(rows[i] + 10, i - .17, f'{rows[i]:,} rows', va='center', fontsize=8, color=V.MUTED)
        ax.text(uniq[i] + 10, i + .17, f'{uniq[i]} distinct headlines', va='center', fontsize=8, color=t['dark'], weight='bold')
    ax.set_yticks(y, ['Train', 'Validation', 'Test']); ax.invert_yaxis()
    ax.set_xlim(0, max(rows) * 1.25); ax.set_xticks([])
    V.clean_axes(ax, grid=None, baseline=False)
    V.save(fig, out / 'split-diversity.png', dpi=200)


def turkce(s, out):
    t = V.theme('K1')
    f = _freq(s, out)
    fig, y0 = V.support_figure(t, f"Benchmark olarak kullanmayın: {s['pooled']['rows']:,} satır yalnız {s['pooled']['normalized_unique']} farklı başlık".replace(',', '.'),
                               'Başlık başına satır sayısı, bölüme göre · renkler aynı başlığın bölümler arası tekrarını gösterir', size=(8, 5.2))
    ax = fig.add_axes([.36, .14, .58, y0 - .17])
    _stack(ax, f, t, 'tr')
    _legend(fig, .36, .045, t, 'tr')
    V.save(fig, out / 'tekrar.png', dpi=200)


def dashboard(s, out):
    t = V.theme('K1')
    tr_ = s['splits']['train']; te = s['splits']['test']
    decision = (out / 'decision-note.md').read_text(encoding='utf-8').splitlines()[0]
    source = f"Tuğrul Kaya · Hugging Face · observed row dates {s['pooled']['date_min']}–{s['pooled']['date_max']}"
    steps = [('Question & decision framing (human)', 'Should a technical lead accept this benchmark?'),
             ('Brief & orchestration (Claude Opus)', 'Frame a public-data acceptance audit.'),
             ('Pipeline build (OpenAI Codex)', 'Audit headline diversity and split overlap.'),
             ('SQL ⇄ pandas cross-check', f"{len(s['sql_kontrol'])} core counts agree; raw Parquet read twice."),
             ('Independent review (Claude Sonnet)', f"Prior audit caught {s['train_distinct_dates']} dates masking headline repetition; SQL addition not re-reviewed."),
             ('Decision note', 'Recommend rejection; final human sign-off pending.')]
    V.dashboard(
        t, out / 'dashboard.html', title=decision, page_title='Benchmark acceptance audit',
        eyebrow='Project 07 · Data quality audit · public data',
        lede='An NLP/AI technical lead decides whether to accept this dataset as independent evaluation evidence.',
        meta=[('Data', 'Hugging Face (Tuğrul Kaya)'), ('Rows', f"{s['pooled']['rows']:,} across 3 splits"),
              ('Card claims', 'no duplicates'), ('Stack', 'Python · pandas · DuckDB SQL')],
        kpis=[(f"{tr_['rows']:,}", 'Training rows', 'Apparent size before headline deduplication.'),
              (str(tr_['normalized_unique']), 'Distinct training headlines', 'The number of different normalized inputs.'),
              (f"{s['lookup_baseline']['test']['seen_rows']}/{te['rows']}", 'Test rows seen in training', 'No held-out test row brings an unseen headline.')],
        hero=(out / 'hero.png', decision, 'Every bar is one headline; the red segment is its test rows, all of which also appear in training.'),
        figures_title='More rows do not add new inputs',
        figures=[(out / 'split-diversity.png', 'Rows and distinct headlines across train, validation and test',
                  'Every split contains the same small headline inventory; row counts overstate input diversity.')],
        table=dict(title='Recommended use', sub='What to do with this dataset, in order.',
                   headers=['Priority', 'Action', 'Reason'],
                   rows=[['First', 'Reject as an independent benchmark', 'Every test row overlaps training.'],
                         ['Next', 'Acquire traceable new headlines', 'Deduplication cannot create unseen inputs.'],
                         ['Then', 'Separate whole headline groups', 'Prevent leakage across evaluation splits.'],
                         ['Retain', 'Use for pipeline smoke checks', 'Useful for mechanics, without generalization claims.']],
                   highlight={0}),
        steps=steps,
        built_sub='Prior roles follow the existing audit; the SQL and presentation additions were built by Codex.',
        limits=['Distinct normalized headlines are not statistical effective sample size or verified semantic diversity.',
                'Near-duplicates, true publication dates, source rights and external model contamination were not verified.',
                'Lookup accuracy demonstrates memorization capacity; final human acceptance remains pending.'],
        footer=f"<span>Open data · reproducible: <code>python analiz/run.py</code></span><span>{html.escape(source)} · card license: CC BY 4.0 (unverified rights chain)</span>")


def gorseller(s, out):
    hero(s, out)
    support(s, out)
    dashboard(s, out)
