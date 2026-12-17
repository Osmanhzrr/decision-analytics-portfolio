"""P5 visuals: hero, support chart, Turkish report charts and the English dashboard.
Headline numbers come from cikti/sayilar.json; the per-year trend uses the run's segment-zaman.csv."""
import html
import textwrap

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import vitrin_stil as V

CAT_EN = {'I_BCLOT1': 'Clothes, shoes & accessories', 'I_BSPG': 'Sports goods',
          'I_BMED1': 'Medicine & supplements', 'I_BFURN1': 'Furniture & home', 'I_BHARD1': 'Computers & phones'}


def _age(code):
    return code[1:].replace('_', '–')


def hero(s, out):
    t = V.theme('P5')
    rows = s['segment_ranking']
    title = (out / 'decision-note.md').read_text(encoding='utf-8').splitlines()[0]
    a1, a2 = _age(rows[0]['ind_type']), _age(rows[1]['ind_type'])
    fig, top = V.hero_canvas(
        t, f"Prioritise ages {a1} and {a2} for acquisition testing:\nthe largest population-weighted gap to EU online shopping",
        f"Share of people who shopped online in the last 12 months, Turkey vs EU-27 ({s['latest_year']}) · "
        f"gap × population = EU benchmark-equivalent people",
        f"Source: Eurostat (isoc_ec_ib20, demo_pjan) · {s['years'][0]}–{s['latest_year']} · population {s['population_date']} · "
        f"prioritisation scenario, not a revenue forecast")
    y = np.arange(len(rows))
    top2 = {0, 1}
    # left: dumbbell TR -> EU
    ax = fig.add_axes([.13, .14, .40, top - .19])
    for i, r in enumerate(rows):
        hl = i in top2
        ax.plot([r['TR'], r['EU27_2020']], [i, i], color=t['soft'] if hl else V.GRID, lw=6, solid_capstyle='round', zorder=1)
        ax.scatter([r['TR']], [i], s=58, color=t['main'] if hl else V.CONTEXT, zorder=3, edgecolor='white', linewidth=1.3)
        ax.scatter([r['EU27_2020']], [i], s=58, color=V.MUTED, zorder=3, edgecolor='white', linewidth=1.3, marker='D')
        ax.text((r['TR'] + r['EU27_2020']) / 2, i - .34, f"−{r['gap_pp']:.0f} pp", ha='center', fontsize=7.2,
                color=t['dark'] if hl else V.MUTED, weight='bold' if hl else 'normal')
    ax.set_yticks(y, [_age(r['ind_type']) for r in rows])
    for lab, i in zip(ax.get_yticklabels(), y):
        if i in top2:
            lab.set_color(V.INK); lab.set_fontweight('bold')
    ax.set_ylim(len(rows) - .5, -1.1); ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:.0f}%'))
    V.clean_axes(ax, grid='x')
    ax.text(0, -.95, 'Online shoppers', fontsize=7.4, color=V.MUTED, weight='bold', va='center')
    ax.scatter([47], [-.95], s=30, color=t['main'], clip_on=False)
    ax.text(49, -.95, 'Turkey', fontsize=7.2, color=V.INK, va='center')
    ax.scatter([66], [-.95], s=26, color=V.MUTED, marker='D', clip_on=False)
    ax.text(68, -.95, 'EU-27', fontsize=7.2, color=V.INK, va='center')
    # right: opportunity bars
    bx = fig.add_axes([.58, .14, .17, top - .19])
    vals = [r['opportunity_people'] / 1e6 for r in rows]
    bx.barh(y, vals, color=[t['main'] if i in top2 else V.CONTEXT for i in y], height=.58, linewidth=0)
    bx.set_ylim(len(rows) - .5, -1.1); bx.set_xlim(0, max(vals) * 1.35)
    bx.set_yticks([]); bx.set_xticks([])
    V.clean_axes(bx, grid=None, baseline=False)
    for i, v in enumerate(vals):
        bx.text(v + max(vals) * .04, i, f'{v:.2f}m', va='center', fontsize=7.8, color=V.INK if i in top2 else V.MUTED,
                weight='bold' if i in top2 else 'normal')
    bx.text(0, -.95, 'Gap in people', fontsize=7.4, color=V.MUTED, weight='bold', va='center')
    x = .8
    fig.text(x, top - .02, 'TOP TWO, COMBINED', fontsize=7, weight='bold', color=V.MUTED, va='top')
    V.chip(fig, x, top - .12, f"{s['combined_top2_people'] / 1e6:.2f}m", '', t, size=20)
    fig.text(x, top - .205, 'EU benchmark-equivalent\npeople', fontsize=8.2, color=V.INK, va='top', linespacing=1.3)
    fig.text(x, top - .33, f"Same top two in\n{' and '.join(s['top2_stable_years'])}; earlier\nyears ranked differently.",
             fontsize=7.4, color=V.MUTED, va='top', linespacing=1.35)
    V.save(fig, out / 'hero.png')


def support(s, out):
    t = V.theme('P5')
    sel = [r for r in s['category_ranking'] if r['indic_is'] != 'I_BOPG'][:5]
    fig, y0 = V.support_figure(t, 'A separate category hypothesis: clothing has the widest physical-product gap',
                               f"Online purchases in the last 3 months, Turkey vs EU-27 · {s['category_year']} · 'other physical goods' excluded",
                               size=(8, 3.5))
    ax = fig.add_axes([.31, .12, .6, y0 - .17])
    for i, r in enumerate(sel):
        hl = i == 0
        ax.plot([r['TR'], r['EU27_2020']], [i, i], color=t['soft'] if hl else V.GRID, lw=6, solid_capstyle='round')
        ax.scatter([r['TR']], [i], s=55, color=t['main'] if hl else V.CONTEXT, zorder=3, edgecolor='white', linewidth=1.2)
        ax.scatter([r['EU27_2020']], [i], s=50, color=V.MUTED, zorder=3, edgecolor='white', linewidth=1.2, marker='D')
        ax.text(r['EU27_2020'] + 1.2, i, f"−{r['gap_pp']:.1f} pp", va='center', fontsize=7.8,
                color=t['dark'] if hl else V.MUTED, weight='bold' if hl else 'normal')
    ax.set_yticks(range(len(sel)), [CAT_EN.get(r['indic_is'], r['indic_is']) for r in sel])
    ax.set_ylim(len(sel) - .5, -.6); ax.set_xlim(0, 55)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:.0f}%'))
    V.clean_axes(ax, grid='x')
    fig.text(.06, .05, '●', color=t['main'], fontsize=10, va='center', fontfamily='DejaVu Sans')
    fig.text(.08, .05, 'Turkey', fontsize=7.8, color=V.INK, va='center')
    fig.text(.15, .05, '◆', color=V.MUTED, fontsize=9, va='center', fontfamily='DejaVu Sans')
    fig.text(.17, .05, 'EU-27', fontsize=7.8, color=V.INK, va='center')
    V.save(fig, out / 'category-support.png', dpi=200)


def turkce(s, out):
    t = V.theme('P5')
    rows = s['segment_ranking']
    fig, y0 = V.support_figure(t, f"{_age(rows[0]['ind_type'])} yaş grubu en büyük nüfus ağırlıklı açığı taşıyor",
                               f"AB oranına erişim karşılığı (milyon kişi) · {s['latest_year']}", size=(8, 3.8))
    ax = fig.add_axes([.12, .1, .8, y0 - .14])
    vals = [r['opportunity_people'] / 1e6 for r in rows]
    ax.barh(range(len(rows)), vals, color=[t['main'] if i < 2 else V.CONTEXT for i in range(len(rows))], height=.6, linewidth=0)
    for i, v in enumerate(vals):
        ax.text(v + .05, i, V.num(v, 2, 'tr') + ' milyon', va='center', fontsize=8, color=V.INK if i < 2 else V.MUTED,
                weight='bold' if i < 2 else 'normal')
    ax.set_yticks(range(len(rows)), [_age(r['ind_type']) for r in rows]); ax.invert_yaxis()
    ax.set_xlim(0, max(vals) * 1.3); ax.set_xticks([])
    V.clean_axes(ax, grid=None, baseline=False)
    V.save(fig, out / 'firsat.png', dpi=200)

    a = pd.read_csv(out / 'segment-zaman.csv')
    a['time'] = a.time.astype(int)
    order = [r['ind_type'] for r in rows]
    fig, y0 = V.support_figure(t, 'Yaş gruplarında açığın yönünü tek yıl değil zaman gösteriyor',
                               'AB-27 − Türkiye (yüzde puan), anket yılına göre · vurgulu: ilk iki öncelik', size=(8, 4.2))
    lo, hi = 0, a.gap_pp.max() * 1.15
    for k, code in enumerate(order):
        r, c = divmod(k, 3)
        ax = fig.add_axes([.07 + c * .31, y0 - .33 - r * .4, .27, .25])
        g = a[a.ind_type == code].sort_values('time')
        for other in order:
            o = a[a.ind_type == other].sort_values('time')
            ax.plot(o.time, o.gap_pp, color=V.GRID, lw=1.2, zorder=1)
        col = t['main'] if k < 2 else V.MUTED
        ax.plot(g.time, g.gap_pp, color=col, lw=2.4, marker='o', ms=4, zorder=3)
        ax.text(g.time.iloc[-1], g.gap_pp.iloc[-1] + 4, V.num(g.gap_pp.iloc[-1], 1, 'tr'), ha='center', fontsize=7,
                color=t['dark'] if k < 2 else V.MUTED, weight='bold')
        ax.set_ylim(lo, hi); ax.set_xticks(sorted(a.time.unique()))
        ax.tick_params(labelsize=6.6)
        ax.set_title(_age(code) + ' yaş', fontsize=8.5, pad=3, color=V.INK)
        V.clean_axes(ax)
        if c: ax.set_yticklabels([])
    V.save(fig, out / 'fark-trendi.png', dpi=200)


def dashboard(s, out):
    t = V.theme('P5')
    rows = s['segment_ranking']
    ages = [_age(r['ind_type']) for r in rows]
    title = (out / 'decision-note.md').read_text(encoding='utf-8').splitlines()[0]
    source_label = f"Eurostat · Turkey vs EU-27 · {s['years'][0]}–{s['latest_year']} · population: {s['population_date']}"
    steps = [('Question & decision framing (human)', 'Choose where to test acquisition spend.'),
             ('Brief & orchestration (Claude Opus)', 'Specify age ranking, population alignment and audit.'),
             ('Pipeline build (OpenAI Codex)', 'Decode local Eurostat tables; use disjoint ages.'),
             ('SQL ⇄ pandas cross-check', f"All {len(s['sql_kontrol'])} key-number checks pass at 1e-9."),
             ('Independent review (Claude Sonnet)', 'Prior review caught shifting ranks and catch-all category risk.'),
             ('Decision note', 'Pilot first; measure incremental buyers and acquisition cost.')]
    V.dashboard(
        t, out / 'dashboard.html', title=title, page_title='Acquisition testing priorities',
        lede='The e-commerce growth lead decides which age segments enter the next controlled acquisition pilot.',
        meta=[('Data', 'Eurostat ICT survey + population'), ('Period', f"{s['years'][0]}–{s['latest_year']}"),
              ('Segments', f"{s['segments']} age groups"), ('Stack', 'Python · pandas · DuckDB SQL')],
        kpis=[(f"{s['combined_top2_people']/1e6:.2f}m", 'Combined benchmark gap', f'Ages {ages[0]} and {ages[1]}; scenario people.'),
              (f"{rows[0]['opportunity_people']/1e6:.2f}m", f'Ages {ages[0]}', 'Largest population-weighted benchmark gap.'),
              (f"{rows[1]['opportunity_people']/1e6:.2f}m", f'Ages {ages[1]}', 'Second-largest population-weighted gap.')],
        hero=(out / 'hero.png', title, f'Population weighting puts ages {ages[0]} and {ages[1]} first for investigation. {html.escape(source_label)}.'),
        figures_title='A separate category hypothesis',
        figures=[(out / 'category-support.png', 'Selected category benchmark gaps',
                  f"Clothes, shoes and accessories trail the EU by {s['category_ranking'][0]['gap_pp']:.2f} points; this does not establish an "
                  'age-by-category effect. Other physical goods is excluded from recommendations because of a possible definition artefact.')],
        table=dict(title=f"Age-segment test priorities · {s['latest_year']}", sub='Ranked by population-weighted gap to the EU-27 rate.',
                   headers=['Rank', 'Age', 'Gap (pp)', 'Scenario people', 'Action'],
                   rows=[[i + 1, age, f"{r['gap_pp']:.2f}", f"{r['opportunity_people']/1e6:.2f}m",
                          'Prioritise controlled pilot' if i < 2 else 'Secondary research'] for i, (age, r) in enumerate(zip(ages, rows))],
                   numeric={0, 2, 3}, highlight={0, 1}),
        steps=steps,
        built_sub='The independent review refers to the previously documented analysis review; the new SQL layer was checked against pandas in this run.',
        limits=['Benchmark-equivalent people are not incremental buyers, revenue or causal effects; affordability and logistics are not controlled.',
                'No survey sampling errors are available. January population and survey reference periods differ; category and age windows differ.',
                html.escape(f"The top two match only in {', '.join(s['top2_stable_years'])}. Earlier second-place ages differ; no age-by-category interaction was measured.")],
        footer='<span>Open data · reproducible: <code>python analiz/run.py</code></span><span>Source: Eurostat</span>')


def gorseller(s, out):
    hero(s, out)
    support(s, out)
    dashboard(s, out)
