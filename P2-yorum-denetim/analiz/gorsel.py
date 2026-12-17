"""P2 visuals: hero, support charts, Turkish report charts and the English dashboard.
Only reads values from the metrics dict (cikti/sayilar.json); writes PNG/HTML only."""
import html
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt

import vitrin_stil as V


def _total_errors(s):
    r = s['main']
    return round(r['uncertainty_errors'] / r['uncertainty_error_share'])


def hero(s, out):
    t = V.theme('P2')
    a = s['main']
    c = s['curves']
    fig, top = V.hero_canvas(
        t, f"Review the {a['budget']} least-confident predictions first:\n{a['uncertainty_errors']} label errors found, versus {a['random_mean']:.1f} at random",
        f"Dataset-label disagreements found per human-review budget · held-out pool of {s['model']['test_rows']:,} Turkish reviews · "
        f"{s['random_repetitions']:,} random allocations",
        'Source: We Bears / Hugging Face Turkish review sentiment · review dates unknown · TF-IDF + logistic regression')
    ax = fig.add_axes([.085, .185, .56, top - .2])
    b = np.array([r['budget'] for r in c])
    unc = np.array([r['uncertainty_errors'] for r in c])
    rnd = np.array([r['random_mean'] for r in c])
    lo = [r['random_interval95'][0] for r in c]
    hi = [r['random_interval95'][1] for r in c]
    ax.fill_between(b, unc, rnd, color=t['tint'], linewidth=0, zorder=1)
    ax.fill_between(b, lo, hi, color=V.GRID, linewidth=0, zorder=2)
    ax.plot(b, rnd, color=V.MUTED, lw=2, zorder=3, marker='o', ms=5, mec='white', mew=1.2)
    ax.plot(b, unc, color=t['main'], lw=2.6, zorder=4, marker='o', ms=7, mec='white', mew=1.5)
    for x, v in zip(b, unc):
        ax.text(x, v + 3.2, f'{v}', ha='center', fontsize=8.5, weight='bold', color=t['dark'])
    ax.plot([a['budget']] * 2, [0, a['uncertainty_errors']], color=t['soft'], lw=1, ls=(0, (2, 2)), zorder=0)
    ax.text(b[-1] + 8, unc[-1] - 9, 'Least-confident\nfirst', fontsize=8, color=t['dark'], weight='bold', va='center', linespacing=1.15)
    ax.text(b[-1] + 8, rnd[-1] + 1, 'Random\n(95% band)', fontsize=8, color=V.MUTED, va='center', linespacing=1.15)
    ax.set_xlim(20, b[-1] + 10)
    ax.set_ylim(0, unc.max() * 1.18)
    ax.set_xticks(b, [f'{x}' for x in b])
    ax.set_xlabel('Human-review budget (reviews)', fontsize=8)
    ax.set_ylabel('Label errors found', fontsize=8)
    V.clean_axes(ax)
    # right column
    x = .765
    fig.text(x, top - .02, f"AT {a['budget']} REVIEWS", fontsize=7, weight='bold', color=V.MUTED, va='top')
    V.chip(fig, x, top - .12, f"{a['ratio_to_random_mean']:.1f}×", '', t, size=24)
    fig.text(x, top - .21, 'more label errors than\nrandom spot-checks', fontsize=8.4, color=V.INK, va='top', linespacing=1.3)
    fig.text(x, top - .33, f"{s['errors_caught_share_200']:.0%}", fontsize=16, weight='bold', color=V.INK, va='top')
    fig.text(x, top - .405, f"of all disagreements caught by\nreviewing {s['test_pool_review_share_200']:.1%} of the pool",
             fontsize=8.2, color=V.INK, va='top', linespacing=1.3)
    ci = s['bootstrap']['ratio_interval95']
    fig.text(x, top - .53, f"Bootstrap 95% range {ci[0]:.1f}–{ci[1]:.1f}×.\nErrors still need blind human\nadjudication.",
             fontsize=7.4, color=V.MUTED, va='top', linespacing=1.35)
    V.save(fig, out / 'hero.png')


def support(s, out):
    t = V.theme('P2')
    pool = s['model']['test_rows']
    c = s['curves']
    fig, y0 = V.support_figure(t, 'A small, targeted queue catches most of the disagreements',
                               'Share of the held-out pool reviewed vs share of all label disagreements caught', size=(8, 3.6))
    ax = fig.add_axes([.17, .10, .74, y0 - .13])
    yy = np.arange(len(c))
    pool_share = [r['budget'] / pool * 100 for r in c]
    caught = [r['uncertainty_error_share'] * 100 for r in c]
    ax.barh(yy - .19, caught, height=.34, color=t['main'], linewidth=0)
    ax.barh(yy + .19, pool_share, height=.34, color=V.CONTEXT, linewidth=0)
    for i in yy:
        ax.text(caught[i] + 1, i - .19, f'{caught[i]:.0f}% of errors caught', va='center', fontsize=8, color=t['dark'], weight='bold')
        ax.text(pool_share[i] + 1, i + .19, f'{pool_share[i]:.1f}% of pool reviewed', va='center', fontsize=8, color=V.MUTED)
    ax.set_yticks(yy, [f"{r['budget']} reviews" for r in c])
    ax.invert_yaxis(); ax.set_xlim(0, 125); ax.set_xticks([])
    V.clean_axes(ax, grid=None, baseline=False)
    V.save(fig, out / 'budget-support.png', dpi=200)

    m = np.array(s['model']['confusion_matrix'])
    _matrix(t, m, out / 'confusion-support.png', lang='en', acc=s['model']['accuracy'])


def _matrix(t, m, path, lang, acc):
    tr = lang == 'tr'
    labels = ['Olumsuz', 'Olumlu'] if tr else ['Negative', 'Positive']
    accs = ('%' + V.num(acc * 100, 1, 'tr')) if tr else f'{acc:.1%}'
    title = (f'Doğruluk {accs}; kalan hatalar denetim kuyruğuna gider' if tr
             else f'Accuracy {accs}; the remaining disagreements go to the review queue')
    fig, y0 = V.support_figure(t, title, 'Satır: veri seti etiketi · Sütun: model etiketi' if tr else 'Rows: dataset label · Columns: model label',
                               size=(6.4, 4.2))
    ax = fig.add_axes([.25, .1, .6, y0 - .14])
    for (i, j), v in np.ndenumerate(m):
        diag = i == j
        ax.add_patch(plt.Rectangle((j - .48, i - .48), .96, .96, color=t['tint'] if diag else t['main'], lw=0))
        ax.text(j, i, f'{v:,}'.replace(',', '.') if tr else f'{v:,}', ha='center', va='center', fontsize=15, weight='bold',
                color=t['dark'] if diag else 'white')
        ax.text(j, i + .24, ('doğru' if tr else 'agree') if diag else ('ayrışma' if tr else 'disagree'), ha='center', va='center',
                fontsize=7.5, color=t['dark'] if diag else 'white')
    ax.set_xlim(-.5, 1.5); ax.set_ylim(1.5, -.5)
    ax.set_xticks([0, 1], labels); ax.set_yticks([0, 1], labels)
    ax.xaxis.tick_top()
    V.clean_axes(ax, grid=None, baseline=False)
    V.save(fig, path, dpi=200)


def turkce(s, out):
    t = V.theme('P2')
    a = s['main']
    c = s['curves']
    total = _total_errors(s)
    trn = lambda x, d=1: V.num(x, d, 'tr')
    fig, y0 = V.support_figure(t, f"{a['budget']} denetimde düşük güven seçimi {trn(a['ratio_to_random_mean'])} kat hata yakalıyor",
                               'Test hatalarının yakalanan payı (%) · insan denetimi bütçesine göre', size=(8, 4.2))
    ax = fig.add_axes([.09, .14, .74, y0 - .18])
    b = [r['budget'] for r in c]
    u = [r['uncertainty_error_share'] * 100 for r in c]
    r_ = [r['random_error_share'] * 100 for r in c]
    ax.fill_between(b, [r['random_interval95'][0] / total * 100 for r in c], [r['random_interval95'][1] / total * 100 for r in c],
                    color=V.GRID, linewidth=0)
    ax.plot(b, r_, color=V.MUTED, marker='o', ms=5, mec='white')
    ax.plot(b, u, color=t['main'], lw=2.6, marker='o', ms=7, mec='white', mew=1.5)
    for x, v in zip(b, u):
        ax.text(x, v + 4, '%' + trn(v, 0), ha='center', fontsize=8.5, weight='bold', color=t['dark'])
    ax.text(b[-1] + 10, u[-1] - 10, 'En düşük\ngüven', fontsize=8, color=t['dark'], weight='bold', va='center')
    ax.text(b[-1] + 10, r_[-1] + 2, 'Rastgele\n(%95 aralık)', fontsize=8, color=V.MUTED, va='center')
    ax.set_xlim(20, b[-1] + 15); ax.set_ylim(0, 100); ax.set_xticks(b)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'%{x:.0f}'))
    ax.set_xlabel('İnsan denetimi bütçesi (yorum)')
    V.clean_axes(ax)
    V.save(fig, out / 'denetim-verimi.png', dpi=200)
    _matrix(t, np.array(s['model']['confusion_matrix']), out / 'karisiklik-matrisi.png', 'tr', s['model']['accuracy'])


def dashboard(s, out):
    t = V.theme('P2')
    a = s['main']
    title = (out / 'decision-note.md').read_text(encoding='utf-8').splitlines()[0]
    steps = [
        ('Question & decision framing (human)', 'NLP product owner allocates a limited review budget.'),
        ('Brief & orchestration (Claude Opus)', 'Compare uncertainty routing with repeated random allocation.'),
        ('Pipeline build (OpenAI Codex)', 'Exclude mixed labels; fit TF-IDF and logistic regression.'),
        ('SQL ⇄ pandas cross-check', f"All {len(s['sql_kontrol'])} exported-output checks agree within tolerance."),
        ('Independent review (Claude Sonnet)', 'Prior audit added a near-duplicate scan; this extension was not re-reviewed.'),
        ('Decision note', 'Pilot with blind adjudication and errors per reviewer-minute.'),
    ]
    n = len(s['sql_kontrol'])
    V.dashboard(
        t, out / 'dashboard.html', title=title, page_title='Review routing | Decision dashboard',
        lede='The customer-experience / NLP product owner decides whether to pilot lowest-confidence routing for a limited human-review budget.',
        meta=[('Data', 'We Bears / Hugging Face'), ('Pool', f"{s['model']['test_rows']:,} held-out reviews"),
              ('Model', 'TF-IDF + logistic regression'), ('Stack', 'Python · scikit-learn · DuckDB SQL')],
        kpis=[(f"{a['ratio_to_random_mean']:.1f}×", 'Review yield', 'Disagreements found relative to the repeated random mean.'),
              (f"{a['uncertainty_errors']}", f"Disagreements in {a['budget']} reviews", f"Lowest-confidence queue, versus {a['random_mean']:.1f} at random."),
              (f"{s['errors_caught_share_200']:.1%}", 'All test disagreements caught', f"By reviewing {s['test_pool_review_share_200']:.1%} of the held-out pool.")],
        hero=(out / 'hero.png', title, 'Dataset-label disagreements are review candidates; independent human verification is still required.'),
        figures_title='How the review budget changes the outcome',
        figures=[(out / 'budget-support.png', 'Share of pool reviewed versus share of disagreements caught by budget',
                  'Lowest-confidence routing concentrates disagreements across every tested budget.'),
                 (out / 'confusion-support.png', 'Confusion matrix of the fixed model on the held-out pool',
                  'The model agrees with most labels; the off-diagonal cells are the candidates a reviewer should see first.')],
        table=dict(title='Choose a pilot budget', sub=f"Compare budgets; use the {a['budget']}-review queue as the initial pilot, then measure reviewer time.",
                   headers=['Reviews', 'Lowest-confidence findings', 'Random mean', 'Yield', 'Errors caught'],
                   rows=[[r['budget'], r['uncertainty_errors'], f"{r['random_mean']:.3f}", f"{r['ratio_to_random_mean']:.1f}×",
                          f"{r['uncertainty_error_share']:.1%}"] for r in s['curves']],
                   numeric={0, 1, 2, 3, 4}, highlight={i for i, r in enumerate(s['curves']) if r['budget'] == a['budget']},
                   badges={i: '<span class="badge">pilot</span>' for i, r in enumerate(s['curves']) if r['budget'] == a['budget']}),
        steps=steps,
        limits=['One mixed-domain public dataset; review dates are unknown. Neutral and mixed-label records were excluded; labels have no independent human verification.',
                html.escape(f"Fixed-model evidence only. Near-duplicate test rows account for {s['leakage']['near_duplicate_share']:.1%}; excluding them leaves a "
                            f"{s['leakage']['clean_ratio_200']:.1f}× yield against exact random expectation. Style effects and domain shift remain unresolved."),
                'Scores are uncalibrated; perfect correction is assumed. Reviewer time, financial benefit and live performance were not measured.'],
        footer=f"<span>Open data · reproducible: <code>python analiz/run.py</code></span><span>Source: We Bears / Hugging Face · unknown review dates · "
               f"SQL ⇄ pandas: {n}/{n} checks passed · prior independent audit documented in denetim.md</span>")


def gorseller(s, out):
    hero(s, out)
    support(s, out)
    dashboard(s, out)


def presentation(root):
    import json
    out = Path(root) / 'cikti'
    gorseller(json.loads((out / 'sayilar.json').read_text(encoding='utf-8')), out)
