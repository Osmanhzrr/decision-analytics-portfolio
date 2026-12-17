"""Offline SQL reconciliation and English portfolio presentation."""
import base64
import html
import math
import re
from pathlib import Path

import duckdb
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'cikti'
PALETTE = {'ink': '#1F2328', 'blue': '#2F6FEB', 'orange': '#E0782F',
           'gray': '#8C959F', 'light': '#D0D7DE'}


def sql_layer(stats, prices, providers):
    """Read raw CSVs into DuckDB; reuse only the documented identity mapping/prices."""
    with duckdb.connect(':memory:') as con:
        con.execute("SET TimeZone='UTC'")
        for name, filename in [('runs', 'runs-ozet.csv'), ('quality', 'model-kayitlari.csv')]:
            con.execute(f'CREATE TABLE {name} AS SELECT * FROM read_csv_auto(?, header=true)',
                        [str(ROOT / 'veri' / filename)])
        price_frame = pd.DataFrame([
            dict(model=k, input_price=v[0], write_price=v[1], read_price=v[3], output_price=v[4])
            for k, v in prices.items()])
        mapping_frame = pd.DataFrame(stats['normalized_mapping'])
        mapping_frame['provider'] = mapping_frame.model_family.map(providers)
        con.register('prices', price_frame)
        con.register('model_mapping', mapping_frame)
        queries = re.split(r'^-- name: (\w+)\s*$',
                           (ROOT / 'analiz/sorgular.sql').read_text(encoding='utf-8'), flags=re.M)
        results = {}
        (OUT / 'sql').mkdir(exist_ok=True)
        for name, query in zip(queries[1::2], queries[2::2]):
            frame = con.execute(query).df()
            frame.to_csv(OUT / 'sql' / f'{name}.csv', index=False, encoding='utf-8-sig')
            results[name] = frame
    c = results['cost_by_model']
    p = results['provider_shift'].set_index('period')
    q = results['access_adjusted_quality'].set_index(['task', 'model'])
    a = results['sub_opus_shift'].set_index('period')
    pairs = {
        'opus_cost_share': (float(c.loc[c.model.eq('claude-opus-5-5'), 'cost'].sum()/c.cost.sum()), stats['cost']['opus_share']),
        'non_claude_share_after': (float(p.loc['after', 'non_claude_share']), stats['shift']['periods'][1]['non_claude_share']),
        'non_claude_share_before': (float(p.loc['before', 'non_claude_share']), stats['shift']['periods'][0]['non_claude_share']),
    }
    for task, model in [('denetim', 'sonnet'), ('web-arastirma', 'sol'), ('sentez', 'sonnet')]:
        cell = next(x for x in stats['adjusted']['cells'] if (x['task'], x['model']) == (task, model))
        for metric in ['success', 'n', 'rate']:
            pairs[f'{task}_{model}_{metric}'] = (float(q.loc[(task, model), metric]), cell[metric])
    for i, period in enumerate(['before', 'after']):
        pairs[f'sub_opus_share_{period}'] = (float(a.loc[period, 'opus_share']), stats['cost']['periods'][i]['sub_opus_run_share'])
    checks = {k: dict(sql=x, pandas=y, esit=math.isclose(x, y, rel_tol=0, abs_tol=1e-9)) for k, (x, y) in pairs.items()}
    assert all(x['esit'] for x in checks.values()), checks
    return checks


def presentation(s):
    p = PALETTE
    pct = lambda x: f'{100*x:.1f}%'
    title = 'Pilot audit on Sonnet and web research on Codex sol'
    before, after = s['shift']['periods']
    cost_before, cost_after = s['cost']['periods']
    cells = [next(x for x in s['adjusted']['cells'] if x['task']==t and x['model']==m)
             for t, m in [('denetim', 'sonnet'), ('web-arastirma', 'sol'), ('sentez', 'sonnet')]]
    audit, web, synthesis = cells
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': p['ink'],
                         'axes.labelcolor': p['ink'], 'axes.edgecolor': p['light'],
                         'xtick.color': p['gray'], 'ytick.color': p['ink']})
    fig = plt.figure(figsize=(8, 4.5), dpi=200, facecolor='white')
    fig.text(.07, .92, 'Pilot audit on Sonnet and\nweb research on Codex sol', fontsize=19, weight='bold', va='top')
    fig.text(.07, .715, f"Personal agent ledgers · {s['period']['runs_start']} to {s['period']['runs_end']}", fontsize=8, color=p['gray'])
    fig.text(.07, .56, pct(after['non_claude_share']), fontsize=49, weight='bold', color=p['blue'])
    fig.text(.07, .49, 'of logged outcome-ledger jobs outside Claude after the rule', fontsize=9)
    ax = fig.add_axes([.21, .24, .72, .17])
    ax.barh(['Before rule', 'After rule'], [100*before['non_claude_share'], 100*after['non_claude_share']], color=[p['light'], p['blue']], height=.48)
    for i, value in enumerate([before['non_claude_share'], after['non_claude_share']]):
        ax.text(100*value+1, i, pct(value), va='center', fontsize=9, weight='bold')
    ax.set_xlim(0, 100); ax.invert_yaxis(); ax.set_xticks([]); ax.tick_params(axis='y', length=0)
    for spine in ax.spines.values(): spine.set_visible(False)
    fig.text(.07, .10, 'Observed shift, not a causal effect. Earlier Codex work may be unlogged.', fontsize=8, color=p['gray'])
    fig.text(.07, .055, 'Pilot with acceptance checks; keep synthesis routing unchanged.', fontsize=8)
    fig.savefig(OUT / 'hero.png', dpi=200); plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7), facecolor='white')
    labels = ['Audit / Sonnet', 'Web / Codex sol', 'Synthesis / Sonnet']
    for i, x in enumerate(cells):
        axes[0].errorbar(100*x['rate'], i, xerr=[[100*(x['rate']-x['lower'])], [100*(x['upper']-x['rate'])]], fmt='o', color=p['gray'], capsize=4)
    axes[0].set_yticks(range(len(labels)), labels); axes[0].invert_yaxis()
    axes[0].axvline(100*s['threshold'], color=p['orange'], linestyle='--')
    axes[0].set(xlim=(0, 105), xlabel='Success (%) · Wilson 95% interval', title='Access errors excluded')
    axes[1].bar(['Before', 'After'], [100*cost_before['sub_opus_run_share'], 100*cost_after['sub_opus_run_share']], color=[p['light'], p['gray']])
    for i, x in enumerate([cost_before, cost_after]):
        axes[1].text(i, 100*x['sub_opus_run_share']+1, pct(x['sub_opus_run_share']), ha='center')
    axes[1].set(ylim=(0, 40), ylabel='Share of sub-agent runs (%)', title='Opus routing in telemetry')
    for ax in axes:
        ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout(); fig.savefig(OUT / 'dashboard-support.png', dpi=160); plt.close(fig)
    encode = lambda name: base64.b64encode((OUT / name).read_bytes()).decode('ascii')
    kpis = [(pct(after['non_claude_share']), 'Outside Claude', 'Post-rule share of logged outcome-ledger jobs.'),
            (pct(s['cost']['opus_share']), 'Opus cost share', 'All Opus runs at fixed API list prices; not a bill.'),
            (f"{audit['success']}/{audit['n']}", 'Audit on Sonnet', 'Observed successes, excluding access errors; pilot only.')]
    cards = ''.join(f'<article class="kpi"><strong>{v}</strong><h2>{label}</h2><p>{meaning}</p></article>' for v, label, meaning in kpis)
    rows = ''.join(f"<tr><td>{label}</td><td>{x['success']}/{x['n']}</td><td>{pct(x['lower'])}</td><td>{action}</td></tr>" for label, x, action in zip(labels, cells, ['Monitored pilot', 'Monitored pilot; no superiority claim', 'Keep current routing']))
    steps = [('Question & decision framing (human)', 'Which sub-agent tasks can leave Opus?'),
             ('Brief & orchestration (Claude Opus)', 'Scope: personal telemetry and outcome ledgers.'),
             ('Pipeline build (OpenAI Codex)', 'Fixed prices, provider shift and Wilson intervals.'),
             ('SQL ⇄ pandas cross-check', f"{len(s['sql_kontrol'])} reconciliations pass at absolute tolerance 1e-9."),
             ('Independent review (Claude Sonnet)', 'Prior review caught access errors counted as failures; new layer not yet independently reviewed.'),
             ('Decision note', 'Pilot audit and web research; retain synthesis routing.')]
    flow = ''.join(f'<article class="step"><span>{i:02}</span><h3>{a}</h3><p>{b}</p></article>' for i, (a, b) in enumerate(steps, 1))
    text = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><style>
:root{{--ink:{p['ink']};--blue:{p['blue']};--gray:{p['gray']};--line:{p['light']}}}
*{{box-sizing:border-box}}body{{margin:0;background:#FFFFFF;color:var(--ink);font:16px/1.6 'DejaVu Sans',sans-serif}}
main{{max-width:1100px;margin:auto;padding:48px 24px}}header{{border-top:5px solid var(--blue);padding-top:22px}}
h1{{font-size:clamp(28px,4.5vw,48px);line-height:1.14;max-width:950px;margin:12px 0 20px}}h2{{font-size:22px}}h3{{font-size:15px;line-height:1.4}}
.eyebrow{{color:var(--gray);font-size:13px;letter-spacing:.12em;text-transform:uppercase}}
.kpis{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin:32px 0}}.kpi{{border:1px solid var(--line);padding:22px;border-radius:12px}}
.kpi strong{{font-size:42px;color:var(--blue);line-height:1.2}}.kpi h2{{font-size:17px;margin:10px 0}}.kpi p{{font-size:14px;margin:0}}
section{{margin:40px 0}}figure{{margin:0}}img{{width:100%;height:auto;display:block}}figcaption{{color:var(--gray);font-size:14px;padding-top:10px}}
.table-wrap{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:14px}}th,td{{text-align:left;padding:14px 10px;border-bottom:1px solid var(--line)}}
.flow{{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:16px}}.step{{position:relative;border-top:3px solid var(--line);padding:14px 8px;background:#FFFFFF}}.step:not(:last-child)::after{{content:'→';position:absolute;right:-15px;top:22px;color:var(--gray)}}
.step span{{font-size:24px;color:var(--blue);font-weight:bold}}.step p{{font-size:12px}}footer{{border-top:1px solid var(--line);padding-top:20px;color:var(--gray);font-size:13px}}code{{overflow-wrap:anywhere}}
@media(max-width:800px){{.flow{{grid-template-columns:repeat(3,minmax(0,1fr))}}}}@media(max-width:560px){{main{{padding:24px 16px}}.kpis{{grid-template-columns:1fr}}.flow{{grid-template-columns:1fr}}.step:not(:last-child)::after{{content:'↓';right:12px;top:auto;bottom:-20px}}}}
</style></head><body><main>
<section aria-label="Decision"><header><div class="eyebrow">MentatOS · measured model routing</div><h1>{title}</h1>
<p>Osman decides task routing and acceptance; the orchestrator assigns work and models return auditable outputs.</p></header></section>
<section class="kpis" aria-label="Three key metrics">{cards}</section>
<section aria-label="Main finding"><figure><img alt="Observed share of logged jobs outside Claude before and after the routing rule" src="data:image/png;base64,{encode('hero.png')}"></figure></section>
<section><h2>Evidence behind the pilot</h2><figure><img alt="Access-adjusted quality intervals and Opus share of telemetry sub-agent runs" src="data:image/png;base64,{encode('dashboard-support.png')}"><figcaption>Quality intervals remain uncertain and Opus's telemetry share declined; neither comparison establishes a causal effect or model superiority.</figcaption></figure></section>
<section><h2>Routing recommendation</h2><div class="table-wrap"><table><thead><tr><th>Task / model</th><th>Successes / records</th><th>Wilson lower bound</th><th>Action</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section><h2>How this was built</h2><div class="flow">{flow}</div></section>
<section><h2>Limits</h2><ul><li>Observational, single-user records; task assignment was not random and earlier Codex work may be unlogged.</li><li>Telemetry and outcomes have no shared run ID; grouped entries are not independent outcomes. No cell clears the {pct(s['threshold'])} Wilson lower-bound gate.</li><li>Costs are fixed API list-price equivalents, not subscription bills or realized savings; quality parity remains unproven.</li></ul></section>
<footer>Open data: not claimed (personal anonymised ledgers) · reproducible: <code>python analiz/run.py</code><br>Source: local run ledger {s['period']['runs_start']}–{s['period']['runs_end']}; quality ledger {s['period']['quality_start']}–{s['period']['quality_end']}. No external assets.</footer>
</main></body></html>'''
    (OUT / 'dashboard.html').write_text(text, encoding='utf-8')
