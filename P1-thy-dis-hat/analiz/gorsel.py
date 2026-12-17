"""P1 visuals: hero, support charts, Turkish report charts and the English dashboard.
Only reads values from the metrics dict (cikti/sayilar.json); writes PNG/HTML only."""
import html
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import vitrin_stil as V

TITLE = 'Prioritize Ankara, Gaziantep and Diyarbakır for international route feasibility review'


def _short(name):
    return name.replace(' Hasan Polatkan', ' H. Polatkan')


def hero(s, out):
    t = V.theme('P1')
    w = s['weights']
    fig, top = V.hero_canvas(
        t, 'Prioritize Ankara, Gaziantep and Diyarbakır\nfor international route feasibility review',
        f"Screen score of {s['candidate_count']} Anatolian candidate airports · growth {w['growth']:.0%}, "
        f"scale {w['scale']:.0%}, season {w['season']:.0%}",
        'Source: DHMİ passenger statistics (provisional) · Jan–Nov 2026 vs Jan–Nov 2025 · movements, not unique passengers')
    rows = s['ranking']
    top3 = {r['airport'] for r in s['top3']}
    reserve = s['no_ankara_top3'][-1]
    ax = fig.add_axes([.235, .11, .40, top - .11])
    y = np.arange(len(rows))
    colors = [t['main'] if r['airport'] in top3 else (t['soft'] if r['airport'] == reserve else V.CONTEXT) for r in rows]
    ax.barh(y, [r['score'] for r in rows], color=colors, height=.68, linewidth=0)
    ax.set_yticks(y, [_short(r['airport']) for r in rows])
    for lab, r in zip(ax.get_yticklabels(), rows):
        if r['airport'] in top3:
            lab.set_color(V.INK); lab.set_fontweight('bold')
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xticks([])
    V.clean_axes(ax, grid=None, baseline=False)
    ax.tick_params(axis='y', labelsize=8)
    for i, r in enumerate(rows):
        strong = r['airport'] in top3
        ax.text(r['score'] + 1.2, i, f"{r['score']:.1f}", va='center', fontsize=7.8,
                weight='bold' if strong else 'normal', color=V.INK if strong else V.MUTED)
        g = r['int_growth_pct']
        ax.text(112, i, f"{g:+.1f}%".replace('-', '\u2212'), va='center', ha='right', fontsize=7.8,
                color=t['dark'] if strong else V.MUTED, weight='bold' if strong else 'normal', clip_on=False)
    ax.text(0, -1.05, 'Screen score (0–100)', fontsize=7.2, color=V.MUTED, va='center')
    ax.text(112, -1.05, 'Intl growth', fontsize=7.2, color=V.MUTED, va='center', ha='right', clip_on=False)
    ax.set_ylim(len(rows) - .5, -1.6)
    ax.text(rows[3]['score'] + 8.5, 3, 'reserve', fontsize=7, color=V.MUTED, va='center', style='italic')
    # callout column
    x = .725
    fig.text(x, top - .02, 'SHORTLIST, YEAR ON YEAR', fontsize=7, weight='bold', color=V.MUTED, va='top')
    V.chip(fig, x, top - .125, f"+{s['top3_growth_pct']:.1f}%", '', t, size=22)
    fig.text(x, top - .215, 'international growth across\nthe three recommended airports', fontsize=8.2, color=V.INK, va='top', linespacing=1.3)
    fig.text(x, top - .34, f"+{s['top3_increment']:,}", fontsize=15, weight='bold', color=V.INK, va='top')
    fig.text(x, top - .41, 'additional international movements', fontsize=8.2, color=V.INK, va='top')
    fig.text(x, top - .49, f"Ankara is {s['ankara_share_of_top3_int26_pct']:.1f}% of shortlist volume;\n"
             f"without it, Gaziantep and Diyarbakır stay\nin the top three in {s['no_ankara_inclusion_count']['Gaziantep']} of "
             f"{s['no_ankara_grid_runs']} weight runs.", fontsize=7.4, color=V.MUTED, va='top', linespacing=1.35)
    V.save(fig, out / 'hero.png')


def support(s, out):
    """Growth / season of the shortlist + robustness across the weight grid."""
    t = V.theme('P1')
    top3 = [r['airport'] for r in s['top3']]
    reserve = s['no_ankara_top3'][-1]
    pick = [r for r in s['ranking'] if r['airport'] in top3 + [reserve]]
    fig, y0 = V.support_figure(t, 'Shortlist strengths differ: Diyarbakır grows fastest, Gaziantep has the most even season',
                               f'Recommended airports and the reserve ({reserve}) · Jan–Nov 2026', size=(8, 3.6))
    for k, (field, label, note) in enumerate([('int_growth_pct', 'International growth vs 2025', 'higher is better'),
                                              ('top3_share_pct', 'Share of volume in busiest three months', 'lower = more balanced')]):
        ax = fig.add_axes([.20 + k * .42, .10, .30, y0 - .17])
        vals = [r[field] for r in pick]
        cols = [t['main'] if r['airport'] in top3 else t['soft'] for r in pick]
        yy = np.arange(len(pick))
        ax.barh(yy, vals, color=cols, height=.62, linewidth=0)
        ax.invert_yaxis()
        ax.set_yticks(yy, [_short(r['airport']) for r in pick] if k == 0 else [''] * len(pick))
        ax.set_xlim(0, max(vals) * 1.32); ax.set_xticks([])
        V.clean_axes(ax, grid=None, baseline=False)
        for i, v in enumerate(vals):
            ax.text(v + max(vals) * .03, i, f'{v:.1f}%', va='center', fontsize=8, color=V.INK)
        ax.set_title(label, fontsize=9, pad=4)
        ax.text(0, len(pick) - .35, note, fontsize=7, color=V.MUTED, va='top')
    V.save(fig, out / 'dashboard-support.png', dpi=200)

    counts = s['grid_inclusion_count']
    names = sorted(counts, key=counts.get, reverse=True)
    fig, y0 = V.support_figure(t, f"Robust to weighting: the shortlist holds in {s['grid_same_set']} of {s['grid_runs']} weight scenarios",
                               'Times each airport lands in the top three across the weight grid', size=(8, 3.6))
    ax = fig.add_axes([.20, .10, .66, y0 - .14])
    yy = np.arange(len(names))
    ax.barh(yy, [s['grid_runs']] * len(names), color=V.GRID, height=.62, linewidth=0)
    ax.barh(yy, [counts[n] for n in names], color=[t['main'] if n in top3 else t['soft'] if n == reserve else V.CONTEXT for n in names], height=.62, linewidth=0)
    ax.invert_yaxis(); ax.set_yticks(yy, [_short(n) for n in names])
    ax.set_xlim(0, s['grid_runs'] * 1.12); ax.set_xticks([])
    V.clean_axes(ax, grid=None, baseline=False)
    for i, n in enumerate(names):
        ax.text(s['grid_runs'] + .6, i, f"{counts[n]} / {s['grid_runs']}", va='center', fontsize=8,
                color=V.INK if n in top3 else V.MUTED, weight='bold' if n in top3 else 'normal')
    V.save(fig, out / 'dashboard-robustness.png', dpi=200)


def turkce(s, out):
    """Turkish report charts used by pano.html (decimal comma)."""
    t = V.theme('P1')
    p = lambda x: V.num(x, 1, 'tr')
    top = s['top3']
    names = [r['airport'] for r in top]
    fig, y0 = V.support_figure(t, 'Dış hat büyümesi iç hattın önünde: üç meydanda da fark pozitif',
                               'Yolcu büyümesi (%) · Ocak–Kasım 2026, önceki yılın aynı dönemine göre', size=(8, 4.2))
    ax = fig.add_axes([.20, .16, .72, y0 - .2])
    y = np.arange(len(top))
    ax.barh(y - .19, [r['int_growth_pct'] for r in top], height=.34, color=t['main'], linewidth=0)
    ax.barh(y + .19, [r['dom_growth_pct'] for r in top], height=.34, color=V.CONTEXT, linewidth=0)
    for i, r in enumerate(top):
        ax.text(r['int_growth_pct'] + .25, i - .19, f"%{p(r['int_growth_pct'])} dış hat", va='center', fontsize=8, color=t['dark'], weight='bold')
        ax.text(r['dom_growth_pct'] + .25, i + .19, f"%{p(r['dom_growth_pct'])} iç hat", va='center', fontsize=8, color=V.MUTED)
    ax.set_yticks(y, names); ax.invert_yaxis()
    ax.set_xlim(0, max(r['int_growth_pct'] for r in top) * 1.4); ax.set_xticks([])
    V.clean_axes(ax, grid=None, baseline=False)
    fig.text(.06, .05, 'Kaynak: DHMİ YOLCU · gelen–giden hareketleri; benzersiz kişi veya aktarmalı talep değildir.', fontsize=7, color=V.SUBTLE)
    V.save(fig, out / 'buyume.png', dpi=200)

    monthly = pd.DataFrame(s['monthly'])
    months = ['Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz', 'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas']
    fig, y0 = V.support_figure(t, f"Gaziantep daha dengeli: en yoğun üç ayın payı %{p(top[1]['top3_share_pct'])}",
                               '2026 dış hat yolcusunun aylara dağılımı (%) · kesikli çizgi = eşit yayılım', size=(8, 3.6))
    even = 100 / s['file_count']
    axes = [fig.add_axes([.06 + k * .31, .17, .27, y0 - .24]) for k in range(3)]
    peak = 0
    series = []
    for name in names:
        vals = monthly[monthly.airport == name].sort_values('month').int26.to_numpy()
        series.append(vals / vals.sum() * 100); peak = max(peak, series[-1].max())
    for k, (ax, name, v) in enumerate(zip(axes, names, series)):
        ax.fill_between(range(11), v, color=t['tint'], linewidth=0)
        ax.plot(range(11), v, color=t['main'], lw=2)
        ax.axhline(even, color=V.MUTED, ls=(0, (3, 3)), lw=1)
        ax.set_ylim(0, peak * 1.15)
        ax.set_xticks([0, 5, 10], [months[0], months[5], months[10]])
        V.clean_axes(ax)
        if k: ax.set_yticklabels([])
        else: ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'%{x:.0f}'))
        ax.set_title(f"{name}  ·  yoğun 3 ay %{p(top[k]['top3_share_pct'])}", fontsize=8.5, pad=4)
    fig.text(.06, .05, 'Aralık yoktur; birikimli dosyaların farkından türetilen aylar. Takvim yılı sezon uzunluğu değildir.', fontsize=7, color=V.SUBTLE)
    V.save(fig, out / 'sezon.png', dpi=200)


def dashboard(s, out):
    t = V.theme('P1')
    top3 = [r['airport'] for r in s['top3']]
    reserve = s['no_ankara_top3'][-1]
    rows = s['ranking'][:8]
    steps = [('Question & decision framing (human)', 'Choose where THY/AJet should investigate international opportunities.'),
             ('Brief & orchestration (Claude Opus)', 'Scope an outside-in screen of Anatolian airports.'),
             ('Pipeline build (OpenAI Codex)', 'Difference cumulative DHMİ releases before measuring concentration.'),
             ('SQL ⇄ pandas cross-check', 'Recompute growth, increase, volume and Ankara share from source sheets.'),
             ('Independent review (Claude Sonnet)', 'Prior audit exposed Ankara scale dominance; this extension has local checks only.'),
             ('Decision note', 'Recommend feasibility work; retain Konya as reserve. Human approval pending.')]
    V.dashboard(
        t, out / 'dashboard.html', title=TITLE, page_title='THY/AJet | International feasibility priorities',
        lede='THY/AJet network planning and marketing decide which airports merit route, frequency and market feasibility research.',
        meta=[('Data', 'DHMİ open data'), ('Period', 'Jan–Nov 2026 vs 2025'), ('Candidates', f"{s['candidate_count']} airports"),
              ('Stack', 'Python · pandas · DuckDB SQL')],
        kpis=[(f"+{s['top3_growth_pct']:.1f}%", 'Combined international growth', 'Same observed period, year on year'),
              (f"+{s['top3_increment']:,}", 'International movement increase', 'Across the three recommended airports'),
              (f"{s['ankara_share_of_top3_int26_pct']:.1f}%", 'Ankara share of shortlist volume', 'Scale materially shapes this recommendation')],
        hero=(out / 'hero.png', f"Shortlisted international movements grew {s['top3_growth_pct']:.1f} percent",
              'Growth supports a research priority; Ankara is an added-route or frequency question, rather than a newly discovered market.'),
        figures_title='Why these three', figures_sub='Growth, season balance and robustness to the scoring weights.',
        figures=[(out / 'dashboard-support.png', 'International growth and busiest-three-month share by shortlisted airport',
                  'Diyarbakır grows fastest among the shortlist; Gaziantep has the most balanced observed season.'),
                 (out / 'dashboard-robustness.png', 'Top-three inclusion count across weight scenarios',
                  f"The same three airports are selected in {s['grid_same_set']} of {s['grid_runs']} weight runs; Konya is the strongest alternative.")],
        table=dict(title='Feasibility study queue', sub='Ordered by the stated growth, scale and season score; Konya is the reserve candidate.',
                   headers=['Airport', 'International movements', 'Growth', 'Screen score'],
                   rows=[[r['airport'], f"{r['int26']:,}", f"{r['int_growth_pct']:.1f}%", f"{r['score']:.2f}"] for r in rows],
                   numeric={1, 2, 3}, highlight={i for i, r in enumerate(rows) if r['airport'] in top3},
                   badges={i: ('<span class="badge">shortlist</span>' if r['airport'] in top3 else '<span class="badge alt">reserve</span>')
                           for i, r in enumerate(rows) if r['airport'] in top3 + [reserve]}),
        steps=steps,
        limits=['Arrivals plus departures are movements, not unique people or origin–destination demand. Fares, costs and capacity are unavailable.',
                'Provisional cumulative releases include revisions. Monthly differences cover January–November; December is excluded.',
                html.escape(f"The shortlist survives {s['grid_same_set']} of {s['grid_runs']} weight runs. Without Ankara, Gaziantep and Diyarbakır each remain in "
                            f"{s['no_ankara_grid_runs']} of {s['no_ankara_grid_runs']} runs; these are sensitivity checks, not probabilities.")],
        footer='<span>Open data · reproducible: <code>python analiz/run.py</code></span><span>Source: DHMİ passenger statistics (provisional)</span>')


def gorseller(s, out):
    hero(s, out)
    support(s, out)
    dashboard(s, out)
