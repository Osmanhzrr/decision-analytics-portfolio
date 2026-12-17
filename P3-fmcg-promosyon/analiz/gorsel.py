"""P3 visuals: hero, support chart, Turkish report charts and the English dashboard.
Only reads values from the metrics dict (cikti/sayilar.json); writes PNG/HTML only."""
import html

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

import vitrin_stil as V

COOL, COOL_DARK = '#3D6FB6', '#2B5491'   # low pressure -> price-step candidate
MONTHS_EN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
MONTHS_TR = ['Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz', 'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas', 'Ara']
CONF = {'Yüksek': 'High', 'Orta': 'Medium', 'Düşük': 'Low'}


def _rows(s):
    return sorted(s['results'], key=lambda r: min(r['loo_low_years'], r['loo_high_years']), reverse=True)


def _cmap(t):
    return LinearSegmentedColormap.from_list('pressure', [COOL, '#F2F4F7', t['main']])


def _heatmap(ax, s, t, lang, rows, dim=True, numbers=False):
    eff = np.array([[s['month_effects_pp'][r['code']][str(m)] for m in range(1, 13)] for r in rows])
    lim = np.ceil(np.abs(eff).max() * 2) / 2
    norm = TwoSlopeNorm(vmin=-lim, vcenter=0, vmax=lim)
    cmap = _cmap(t)
    for i, r in enumerate(rows):
        alpha = 1 if (r['confidence'] == 'Yüksek' or not dim) else (.55 if r['confidence'] == 'Orta' else .32)
        for j in range(12):
            ax.add_patch(plt.Rectangle((j - .46, i - .44), .92, .88, color=cmap(norm(eff[i, j])), alpha=alpha, lw=0))
            if numbers:
                v = eff[i, j]
                txt = f'{v:.1f}'.replace('.', ',') if lang == 'tr' else f'{v:.1f}'
                txt = txt.lstrip('-') if txt.lstrip('-') in ('0.0', '0,0') else txt
                ax.text(j, i, txt.replace('-', '−'), ha='center', va='center', fontsize=6.4,
                        color='white' if abs(v) > lim * .55 else V.INK)
        for m in r['promo_months']:
            ax.add_patch(plt.Rectangle((m - 1 - .46, i - .44), .92, .88, fill=False, ec=V.INK, lw=1.3, alpha=max(alpha, .5)))
        for m in r['price_months']:
            ax.add_patch(plt.Rectangle((m - 1 - .46, i - .44), .92, .88, fill=False, ec=V.INK, lw=1.3, ls=(0, (2, 1.5)), alpha=max(alpha, .5)))
    ax.set_xlim(-.5, 11.5); ax.set_ylim(len(rows) - .5, -.5)
    ax.set_xticks(range(12), MONTHS_TR if lang == 'tr' else MONTHS_EN)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows)), [r['category'] if lang == 'tr' else r['category_en'] for r in rows])
    V.clean_axes(ax, grid=None, baseline=False)
    return lim, norm, cmap


def _legend(fig, x, y, t, lim, lang, w=.16):
    """Horizontal diverging key: left label, gradient bar, right label; then window outline key."""
    if lang == 'tr':
        lo, hi = 'Düşük baskı → fiyat adımı', 'promosyon ← yüksek baskı'
    else:
        lo, hi = 'Lower pressure → price step', 'promotion ← higher pressure'
    l = fig.text(x, y, lo, fontsize=7.2, color=COOL_DARK, weight='bold', va='center')
    bb = l.get_window_extent(fig.canvas.get_renderer())
    bx = bb.x1 / fig.bbox.width + .01
    cax = fig.add_axes([bx, y - .011, w, .022])
    grad = np.linspace(-lim, lim, 256)[None, :]
    cax.imshow(grad, aspect='auto', cmap=_cmap(t), extent=[-lim, lim, 0, 1])
    cax.axis('off')
    f = (lambda v: V.num(v, 1, 'tr')) if lang == 'tr' else (lambda v: f'{v:.1f}')
    fig.text(bx, y - .03, ('−' + f(lim)) + ' pp', fontsize=6.4, color=V.SUBTLE, va='center')
    fig.text(bx + w, y - .03, '+' + f(lim) + ' pp', fontsize=6.4, color=V.SUBTLE, va='center', ha='right')
    r = fig.text(bx + w + .01, y, hi, fontsize=7.2, color=t['dark'], weight='bold', va='center')
    end = r.get_window_extent(fig.canvas.get_renderer()).x1 / fig.bbox.width
    # outline key
    k = end + .035
    from matplotlib.patches import Rectangle
    for dx, ls, label in [(0, '-', 'promosyon penceresi' if lang == 'tr' else 'promotion window'),
                          (None, (0, (2, 1.5)), 'fiyat adımı penceresi' if lang == 'tr' else 'price-step window')]:
        if dx is None:
            k = k2
        fig.patches.append(Rectangle((k, y - .016), .018, .032, transform=fig.transFigure, fill=False, ec=V.INK, lw=1.2, ls=ls))
        tx = fig.text(k + .025, y, label, fontsize=7.2, color=V.INK, va='center')
        k2 = tx.get_window_extent(fig.canvas.get_renderer()).x1 / fig.bbox.width + .025


def hero(s, out):
    t = V.theme('P3')
    rows = _rows(s)
    fig, top = V.hero_canvas(
        t, f"Evaluate promotion and price-step windows\nin {s['high_conf_categories']} of {s['categories']} FMCG categories",
        f"Relative price pressure by calendar month (category minus headline HICP, pp) · Turkey · seasonal testing {s['seasonal_period']}",
        f"Source: Eurostat HICP · {s['start']}–{s['end']} · High = both windows held in ≥7 of 9 held-out years · test candidates, not a sales-effect claim")
    ax = fig.add_axes([.215, .2, .555, top - .255])
    lim, _, _ = _heatmap(ax, s, t, 'en', rows)
    for lab, r in zip(ax.get_yticklabels(), rows):
        if r['confidence'] == 'Yüksek':
            lab.set_color(V.INK); lab.set_fontweight('bold')
        else:
            lab.set_color(V.SUBTLE)
    ax.tick_params(axis='y', labelsize=8)
    # right column: held-out evidence
    ax.text(11.85, -.95, 'Held out\npromo · price', fontsize=6.8, color=V.MUTED, va='bottom', linespacing=1.1, clip_on=False)
    ax.text(14.2, -.95, 'Confidence', fontsize=6.8, color=V.MUTED, va='bottom', clip_on=False)
    for i, r in enumerate(rows):
        hi = r['confidence'] == 'Yüksek'
        ax.text(11.85, i, f"{r['loo_high_years']}/9 · {r['loo_low_years']}/9", va='center', fontsize=7.8,
                color=V.INK if hi else V.SUBTLE, clip_on=False)
        ax.text(14.2, i, CONF[r['confidence']], va='center', fontsize=7.8, weight='bold' if hi else 'normal',
                color=t['dark'] if hi else V.SUBTLE, clip_on=False)
    _legend(fig, .055, .128, t, lim, 'en', w=.13)
    V.save(fig, out / 'hero.png')


def _consistency(s, t, lang, path):
    rows = _rows(s)
    tr = lang == 'tr'
    n = s['complete_years']
    title = (f"{s['high_conf_categories']} kategoride takvim yıldan yıla tutuyor; {s['low_conf_categories']} kategoride tutmuyor" if tr
             else f"Repeatability differs: the calendar holds in {s['high_conf_categories']} categories, not in {s['low_conf_categories']}")
    sub = ('Pencerenin dışarıda bırakılan yılda beklenen işareti koruduğu yıl sayısı (9 yıldan)' if tr
           else f'Held-out years (of {n}) in which each window kept its expected pressure sign')
    fig, y0 = V.support_figure(t, title, sub, size=(8, 4.2))
    ax = fig.add_axes([.27, .14, .62, y0 - .19])
    y = np.arange(len(rows))
    ax.axvspan(7 - .5, n + .5, color=V.GRID, lw=0, zorder=0)
    ax.text(n + .45, -.75, 'yüksek güven bölgesi (≥7)' if tr else 'high-confidence zone (≥7)', ha='right', fontsize=7, color=V.MUTED)
    for i, r in enumerate(rows):
        a, b = r['loo_high_years'], r['loo_low_years']
        ax.plot([a, b], [i, i], color=V.CONTEXT, lw=2.2, zorder=1)
        ax.scatter([a], [i], s=70, color=t['main'], zorder=3, edgecolor='white', linewidth=1.4)
        ax.scatter([b], [i], s=70, color=COOL, zorder=3, edgecolor='white', linewidth=1.4, marker='D')
    ax.set_yticks(y, [r['category'] if tr else r['category_en'] for r in rows]); ax.set_ylim(len(rows) - .4, -1.1)
    ax.set_xlim(0, n + .6); ax.set_xticks(range(0, n + 1))
    V.clean_axes(ax, grid='x')
    lx = .27
    fig.text(lx, .055, '●', color=t['main'], fontsize=10, va='center', fontfamily='DejaVu Sans')
    fig.text(lx + .022, .055, 'promosyon penceresi' if tr else 'promotion window', fontsize=7.8, color=V.INK, va='center')
    fig.text(lx + .22, .055, '◆', color=COOL, fontsize=9, va='center', fontfamily='DejaVu Sans')
    fig.text(lx + .242, .055, 'fiyat adımı penceresi' if tr else 'price-step window', fontsize=7.8, color=V.INK, va='center')
    V.save(fig, path, dpi=200)


def support(s, out):
    _consistency(s, V.theme('P3'), 'en', out / 'support-consistency.png')


def turkce(s, out):
    t = V.theme('P3')
    rows = _rows(s)
    fig, y0 = V.support_figure(t, 'Göreli fiyat baskısı: turuncu aylar promosyon, mavi aylar fiyat adımı adayı',
                               f"Takvim ayı · {s['seasonal_period']} ortalaması (kategori − genel HICP, yüzde puan; yıl ortalaması çıkarılmış)",
                               size=(9, 4.6))
    ax = fig.add_axes([.27, .17, .69, y0 - .22])
    lim, _, _ = _heatmap(ax, s, t, 'tr', rows, dim=False, numbers=True)
    _legend(fig, .06, .07, t, lim, 'tr', w=.13)
    V.save(fig, out / 'ay-etkisi.png', dpi=200)
    _consistency(s, t, 'tr', out / 'tutarlilik.png')


def dashboard(s, out):
    t = V.theme('P3')
    rows = _rows(s)
    title = f"Evaluate promotion and price-step windows in {s['high_conf_categories']} of {s['categories']} FMCG categories"
    subtitle = f"Eurostat HICP · Turkey · {s['start']}–{s['end']} · seasonal testing: {s['seasonal_period']}"
    steps = [('Question & decision framing (human)', 'Candidate: which categories and months merit a test?'),
             ('Brief & orchestration (Claude Opus)', 'Separate promotion and price-step decisions.'),
             ('Pipeline build (OpenAI Codex)', 'Local HICP; remove common inflation and year means.'),
             ('SQL ⇄ pandas cross-check', f"{len(s['sql_kontrol'])} independent comparisons passed."),
             ('Independent review (Claude Sonnet)', 'Prior review caught headline-price leakage and short holdout.'),
             ('Decision note', 'Test high-confidence windows with sales and margin data.')]
    ms = lambda xs: ', '.join(MONTHS_EN[m - 1] for m in xs)
    V.dashboard(
        t, out / 'dashboard.html', title=title, page_title='FMCG decision dashboard',
        lede='Category and revenue teams decide which windows to pilot, using current costs, competitor prices and controlled sales tests.',
        meta=[('Data', 'Eurostat HICP, Turkey'), ('Period', f"{s['start']} – {s['end']}"), ('Validation', f"leave-one-year-out, {s['complete_years']} years"),
              ('Stack', 'Python · pandas · DuckDB SQL')],
        kpis=[(f"{s['high_conf_categories']}/{s['categories']}", 'High-confidence categories', 'Both windows repeated in at least 7/9 held-out years.'),
              (str(s['complete_years']), 'Complete test years', 'Each year tested using windows selected on the other eight.'),
              (str(s['low_conf_categories']), 'Low-confidence categories', 'Do not lock a promotion or price-step calendar.')],
        hero=(out / 'hero.png', title, html.escape(subtitle) + '. Orange months: higher relative pressure, evaluate promotions; blue months: lower pressure, evaluate price steps.'),
        figures_title='Evidence behind the windows',
        figures=[(out / 'support-consistency.png', 'Promotion and price-step consistency across seven categories',
                  'This shows how often windows chosen on other years retained the expected pressure sign in the held-out year.')],
        table=dict(title='Candidate calendar', sub='Higher pressure: evaluate promotions. Lower pressure: evaluate price steps. Confidence ranks test priorities.',
                   headers=['Category', 'Promotion', 'Price step', 'Held-out promo / price', 'Confidence'],
                   rows=[[r['category_en'], ms(r['promo_months']), ms(r['price_months']),
                          f"{r['loo_high_years']}/{s['complete_years']} · {r['loo_low_years']}/{s['complete_years']}", CONF[r['confidence']]] for r in rows],
                   numeric={3}, highlight={i for i, r in enumerate(rows) if r['confidence'] == 'Yüksek'},
                   badges={i: '<span class="badge">pilot</span>' for i, r in enumerate(rows) if r['pilot']}),
        steps=steps,
        limits=['No sales, volume or margin data: no sales effect or elasticity measured.',
                'Windows are test candidates, not forecasts or causal effects; confidence thresholds are business rules.',
                'Headline HICP includes these categories; exchange rates, taxes and classification changes remain.'],
        footer='<span>Open data · reproducible: <code>python analiz/run.py</code></span><span>Source: Eurostat HICP, Turkey</span>')


def gorseller(s, out):
    hero(s, out)
    support(s, out)
    dashboard(s, out)
