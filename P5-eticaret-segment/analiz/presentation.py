"""Offline SQL audit and English presentation, generated from the numeric register."""
import base64
import html
import json
import math
import re
import textwrap

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


def build_extensions(root, read, groups, physical):
    out = root / 'cikti'
    n = json.loads((out / 'sayilar.json').read_text(encoding='utf-8'))
    con = duckdb.connect()
    # Decode the local JSON-stat files independently of pandas calculations.
    for name in ('shopping', 'population', 'categories'):
        con.register(name, read(name)[1])
    con.register('age_groups', pd.DataFrame(
        [(f'Y{lo}_{hi}', lo, hi) for lo, hi in groups], columns=['ind_type', 'lo', 'hi']))
    con.register('physical_categories', pd.DataFrame({'indic_is': physical}))
    results = {}
    (out / 'sql').mkdir(exist_ok=True)
    source = (root / 'analiz/sorgular.sql').read_text(encoding='utf-8')
    for name, query in re.findall(r'-- name: (\w+)\s*\n(.*?)(?=-- name:|\Z)', source, re.S):
        results[name] = con.execute(query).df()
        results[name].to_csv(out / 'sql' / f'{name}.csv', index=False, encoding='utf-8')
    seg = results['segment_opportunity']
    latest = seg[seg.time == n['latest_year']].sort_values('priority')
    sqlcat = results['category_gap']
    # Compare the three displayed KPIs plus the category finding against pandas.
    pairs = {'combined_top2_people': (latest.head(2).opportunity_people.sum(), n['combined_top2_people']),
             'age_45_54_people': (latest.set_index('ind_type').loc['Y45_54', 'opportunity_people'],
                                 next(r['opportunity_people'] for r in n['segment_ranking'] if r['ind_type'] == 'Y45_54')),
             'age_55_64_people': (latest.set_index('ind_type').loc['Y55_64', 'opportunity_people'],
                                 next(r['opportunity_people'] for r in n['segment_ranking'] if r['ind_type'] == 'Y55_64')),
             'clothing_gap_pp': (sqlcat.set_index('indic_is').loc['I_BCLOT1', 'gap_pp'],
                                 next(r['gap_pp'] for r in n['category_ranking'] if r['indic_is'] == 'I_BCLOT1'))}
    n['sql_kontrol'] = {k: {'sql': float(s), 'pandas': float(p),
                           'esit': math.isclose(s, p, rel_tol=0, abs_tol=1e-9)}
                        for k, (s, p) in pairs.items()}
    assert all(v['esit'] for v in n['sql_kontrol'].values()), n['sql_kontrol']
    (out / 'sayilar.json').write_text(json.dumps(n, ensure_ascii=False, indent=2), encoding='utf-8')
    audit = '\n## SQL çapraz kontrolü\nDuckDB yerel JSON-stat girdilerini okur; yaş nüfuslarını SQL içinde toplar. '
    audit += 'CTE ve pencere fonksiyonlarıyla üç iş sorgusu; sonuçlar cikti/sql altında. Mutlak tolerans 1e-9.\n'
    audit += '\n'.join(f"- {k}: SQL {v['sql']:.10f} / pandas {v['pandas']:.10f}; eşit={v['esit']}" for k, v in n['sql_kontrol'].items())
    audit += '\nGerçek: dört kontrol geçti; yöntem ve önceki sonuç sayıları değişmedi. README ve veri/ yazma hedefleri korunur.\n'
    with (out / 'denetim.md').open('a', encoding='utf-8') as f:
        f.write(audit)
    con.close()

    blue, orange, grey, ink = '#2F6FEB', '#E0782F', '#8C959F', '#1F2328'
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': ink,
                         'axes.labelcolor': ink, 'xtick.color': ink, 'ytick.color': ink})
    rows = n['segment_ranking']
    ages = [r['ind_type'][1:].replace('_', '–') for r in rows]
    title = (out / 'decision-note.md').read_text(encoding='utf-8').splitlines()[0]
    source_label = f"Eurostat · Turkey vs EU-27 · {n['years'][0]}–{n['latest_year']} · population: {n['population_date']}"
    fig = plt.figure(figsize=(8, 4.5), dpi=200, facecolor='white')
    heading = fig.text(.06, .94, textwrap.fill(title, 64), fontsize=12, weight='bold', va='top')
    fig.text(.06, .77, source_label, fontsize=7, color=grey)
    ax = fig.add_axes([.13, .15, .53, .53])
    ax.barh(ages, [r['opportunity_people']/1e6 for r in rows], color=[blue, blue]+['#D0D7DE']*(len(rows)-2))
    ax.invert_yaxis()
    ax.set_xlabel('EU benchmark-equivalent people (millions)', fontsize=8)
    ax.tick_params(labelsize=8, length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    for i, r in enumerate(rows):
        ax.text(r['opportunity_people']/1e6+.04, i, f"{r['opportunity_people']/1e6:.2f}", va='center', fontsize=8)
    ax.set_xlim(0, rows[0]['opportunity_people']/1e6*1.15)
    fig.text(.73, .53, f"{n['combined_top2_people']/1e6:.2f}m", fontsize=28, color=blue, weight='bold')
    fig.text(.73, .43, 'Combined top two\nbenchmark gap', fontsize=10)
    fig.text(.06, .035, 'Prioritisation scenario; not a forecast of incremental customers or revenue.', fontsize=7, color=grey)
    fig.canvas.draw()
    assert heading.get_window_extent(fig.canvas.get_renderer()).x1 < fig.bbox.x1
    fig.savefig(out / 'hero.png', dpi=200)
    plt.close(fig)

    # English support chart; avoids embedding the existing Turkish charts.
    fig, ax = plt.subplots(figsize=(8, 3.5), dpi=160)
    selected = [r for r in n['category_ranking'] if r['indic_is'] != 'I_BOPG'][:5]
    names = {'I_BCLOT1': 'Clothes, shoes & accessories', 'I_BSPG': 'Sports goods',
             'I_BMED1': 'Medicine & supplements', 'I_BFURN1': 'Furniture & home', 'I_BHARD1': 'Computers & phones'}
    ax.barh([names[r['indic_is']] for r in selected], [r['gap_pp'] for r in selected], color=[orange]+['#D0D7DE']*(len(selected)-1))
    ax.invert_yaxis()
    ax.set_xlabel('EU − Turkey (percentage points)')
    ax.set_title(f"Physical-product benchmark gaps · {n['category_year']}", loc='left')
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.tight_layout()
    fig.savefig(out / 'category-support.png')
    plt.close(fig)

    def image(name, alt):
        encoded = base64.b64encode((out / name).read_bytes()).decode('ascii')
        return f'<img alt="{html.escape(alt)}" src="data:image/png;base64,{encoded}">'

    kpis = [(f"{n['combined_top2_people']/1e6:.2f}m", 'Combined benchmark gap', 'Ages '+ages[0]+' and '+ages[1]+'; scenario people.'),
            (f"{rows[0]['opportunity_people']/1e6:.2f}m", 'Ages '+ages[0], 'Largest population-weighted benchmark gap.'),
            (f"{rows[1]['opportunity_people']/1e6:.2f}m", 'Ages '+ages[1], 'Second-largest population-weighted gap.')]
    cards = ''.join(f'<article><strong>{v}</strong><h3>{t}</h3><p>{d}</p></article>' for v,t,d in kpis)
    table = ''.join(f"<tr><td>{i+1}</td><td>{age}</td><td>{r['gap_pp']:.2f}</td><td>{r['opportunity_people']/1e6:.2f}m</td><td>{'Prioritise controlled pilot' if i<2 else 'Secondary research'}</td></tr>" for i,(age,r) in enumerate(zip(ages,rows)))
    steps = [('Question & decision framing (human)', 'Choose where to test acquisition spend.'),
             ('Brief & orchestration (Claude Opus)', 'Specify age ranking, population alignment and audit.'),
             ('Pipeline build (OpenAI Codex)', 'Decode local Eurostat tables; use disjoint ages.'),
             ('SQL ⇄ pandas cross-check', f"All {len(n['sql_kontrol'])} key-number checks pass at 1e-9."),
             ('Independent review (Claude Sonnet)', 'Prior review caught shifting ranks and catch-all category risk.'),
             ('Decision note', 'Pilot first; measure incremental buyers and acquisition cost.')]
    flow = ''.join(f'<article><span class="step">{i+1} →</span><h3>{t}</h3><p>{d}</p></article>' for i,(t,d) in enumerate(steps))
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Acquisition testing priorities</title><style>
:root{{color:#1F2328;background:#FFFFFF;font-family:system-ui,sans-serif}}*{{box-sizing:border-box}}body{{margin:0}}main{{max-width:1100px;margin:auto;padding:30px 20px}}h1{{font-size:clamp(26px,4vw,42px);line-height:1.15}}h2{{margin-top:36px}}p{{line-height:1.5}}.muted,footer{{color:#67717c}}.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}article{{border:1px solid #D0D7DE;border-radius:12px;padding:18px}}strong{{font-size:36px;color:#2F6FEB}}h3{{font-size:15px}}img{{width:100%;height:auto}}figure{{margin:24px 0}}figcaption{{color:#67717c}}.flow{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}.step{{color:#2F6FEB;font-size:24px;font-weight:700}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:12px;border-bottom:1px solid #D0D7DE}}.scroll{{overflow:auto}}footer{{margin-top:32px;border-top:1px solid #D0D7DE;padding-top:20px}}@media(max-width:650px){{.kpis,.flow{{grid-template-columns:1fr}}main{{padding:18px 14px}}}}
</style></head><body><main>
<section id="decision"><h1>{html.escape(title)}</h1><p>The e-commerce growth lead decides which age segments enter the next controlled acquisition pilot.</p><p class="muted">{source_label}</p></section>
<section id="kpis" class="kpis">{cards}</section>
<section id="hero"><figure>{image('hero.png', title)}<figcaption>Population weighting puts ages {ages[0]} and {ages[1]} first for investigation.</figcaption></figure></section>
<section id="support"><h2>A separate category hypothesis</h2><figure>{image('category-support.png', 'Selected category benchmark gaps')}<figcaption>Clothes, shoes and accessories trail the EU by {n['category_ranking'][0]['gap_pp']:.2f} points; this does not establish an age-by-category effect. Other physical goods is excluded from recommendations because of a possible definition artefact.</figcaption></figure></section>
<section id="ranking"><h2>Age-segment test priorities · {n['latest_year']}</h2><div class="scroll"><table><thead><tr><th>Rank</th><th>Age</th><th>Gap (pp)</th><th>Scenario people</th><th>Action</th></tr></thead><tbody>{table}</tbody></table></div></section>
<section id="method"><h2>How this was built</h2><div class="flow">{flow}</div><p class="muted">The independent review refers to the previously documented analysis review; the new SQL layer was checked against pandas in this run.</p></section>
<section id="limits"><h2>Limits</h2><ul><li>Benchmark-equivalent people are not incremental buyers, revenue or causal effects; affordability and logistics are not controlled.</li><li>No survey sampling errors are available. January population and survey reference periods differ; category and age windows differ.</li><li>The top two match only in {', '.join(n['top2_stable_years'])}. Earlier second-place ages differ; no age-by-category interaction was measured.</li></ul></section>
<footer>Open data · reproducible: <code>python analiz/run.py</code></footer></main></body></html>'''
    (out / 'dashboard.html').write_text(page, encoding='utf-8')
    print('SQL cross-check:', json.dumps(n['sql_kontrol'], ensure_ascii=False))
