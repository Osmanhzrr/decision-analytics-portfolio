"""Offline SQL audit and English presentation, called by run.py."""
from pathlib import Path
import base64
import html
import json
import re

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def sql_audit(root, stats):
    out = root / 'cikti'
    sql_dir = out / 'sql'
    sql_dir.mkdir(exist_ok=True)
    con = duckdb.connect(':memory:')
    # Load the original source directly; derived tables contain fixed-model outputs.
    con.execute('CREATE TABLE raw_reviews AS SELECT * FROM read_csv_auto(?)',
                [str(root / 'veri/Turkish-Review-Sentiment-Data.csv')])
    con.execute('CREATE TABLE predictions AS SELECT *, row_number() OVER () AS export_order FROM read_csv_auto(?)',
                [str(out / 'test-tahminleri.csv')])
    con.execute('CREATE TABLE draws AS SELECT * FROM read_csv_auto(?)', [str(out / 'tekrarlar.csv')])
    results = {}
    chunks = re.split(r'^-- name: (\w+)\s*$', (root / 'analiz/sorgular.sql').read_text(encoding='utf-8'), flags=re.M)
    for name, query in zip(chunks[1::2], chunks[2::2]):
        results[name] = con.execute(query).df()
        results[name].to_csv(sql_dir / f'{name}.csv', index=False, encoding='utf-8')
    con.close()
    predictions = pd.read_csv(out / 'test-tahminleri.csv')
    draws = pd.read_csv(out / 'tekrarlar.csv')
    ranked = predictions.assign(distance=(predictions.p_positive - .5).abs()).sort_values('distance', kind='stable')
    caught = int(ranked.head(stats['main']['budget']).error.sum())
    random_mean = float(draws.random_200.mean())
    main = results['review_budget_yield'].query('budget == 200').iloc[0]
    pairs = {
        'uncertainty_errors_200': (float(main.uncertainty_errors), caught),
        'random_mean_200': (float(main.random_mean), random_mean),
        'yield_ratio_200': (float(main.yield_ratio), caught / random_mean),
        'errors_caught_share_200': (float(main.errors_caught_share), caught / int(predictions.error.sum())),
        'total_errors': (float(results['error_by_label'].disagreements.sum()), int(predictions.error.sum())),
    }
    control = {name: {'sql': sql, 'pandas': pandas, 'esit': bool(np.isclose(sql, pandas, rtol=0, atol=1e-9))}
               for name, (sql, pandas) in pairs.items()}
    assert all(v['esit'] for v in control.values()), control
    assert caught == stats['main']['uncertainty_errors']
    assert abs(random_mean - stats['main']['random_mean']) < 1e-9
    assert abs(main.yield_ratio - stats['main']['ratio_to_random_mean']) < 1e-9
    assert results['raw_label_scope'].source_rows.sum() == stats['raw']['rows']
    stats['sql_kontrol'] = control
    stats['versions']['duckdb'] = duckdb.__version__
    (out / 'sayilar.json').write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding='utf-8')


def presentation(root):
    out = root / 'cikti'
    s = json.loads((out / 'sayilar.json').read_text(encoding='utf-8'))
    a = s['main']
    title = (out / 'decision-note.md').read_text(encoding='utf-8').splitlines()[0]
    blue, orange, ink, gray, light = '#2F6FEB', '#E0782F', '#1F2328', '#8C959F', '#D0D7DE'
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': ink,
                         'axes.labelcolor': ink, 'xtick.color': ink, 'ytick.color': ink})
    fig = plt.figure(figsize=(8, 4.5), dpi=200, facecolor='#FFFFFF')
    fig.text(.07, .92, f"Route {a['budget']} reviews to the lowest-confidence predictions:", fontsize=15, weight='bold')
    fig.text(.07, .865, f"{a['uncertainty_errors']} errors found versus {a['random_mean']:.1f} at random, a {a['ratio_to_random_mean']:.1f}× yield.", fontsize=14, weight='bold')
    fig.text(.07, .81, 'We Bears / Hugging Face · Turkish review sentiment · Review dates unknown', fontsize=8, color=gray)
    ax = fig.add_axes([.25, .26, .63, .42])
    ax.barh([1, 0], [a['uncertainty_errors'], a['random_mean']], color=[blue, light], height=.42)
    ax.set_yticks([1, 0], ['Lowest confidence', 'Random mean'], fontsize=10)
    ax.set_xlim(0, a['uncertainty_errors'] * 1.18)
    for y, val, label in [(1, a['uncertainty_errors'], str(a['uncertainty_errors'])), (0, a['random_mean'], f"{a['random_mean']:.1f}")]:
        ax.text(val + .9, y, label, va='center', fontsize=17, weight='bold', color=blue if y else ink)
    ax.set_xticks([])
    ax.tick_params(axis='y', length=0, pad=10)
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.text(.07, .14, f"{a['ratio_to_random_mean']:.1f}×", fontsize=32, weight='bold', color=blue)
    fig.text(.30, .16, 'more dataset-label disagreements found', fontsize=11)
    fig.text(.30, .11, f"Same {a['budget']}-review budget · {s['random_repetitions']:,} random allocations", fontsize=9, color=gray)
    fig.text(.07, .045, 'Fixed model and held-out pool; label errors require blind human adjudication.', fontsize=8, color=gray)
    fig.savefig(out / 'hero.png', dpi=200, facecolor='white')
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=160, facecolor='white')
    budgets = [r['budget'] for r in s['curves']]
    ax.plot(budgets, [r['uncertainty_errors'] for r in s['curves']], '-o', color=blue, label='Lowest confidence')
    ax.plot(budgets, [r['random_mean'] for r in s['curves']], '-o', color=gray, label='Random mean')
    ax.fill_between(budgets, [r['random_interval95'][0] for r in s['curves']],
                    [r['random_interval95'][1] for r in s['curves']], color=light, alpha=.6, label='Random central 95% range')
    ax.set(xlabel='Review budget (reviews)', ylabel='Dataset-label disagreements found')
    ax.legend(frameon=False, fontsize=8)
    ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / 'budget-support.png', dpi=160)
    plt.close(fig)

    def picture(filename, alt):
        data = base64.b64encode((out / filename).read_bytes()).decode('ascii')
        return f'<img src="data:image/png;base64,{data}" alt="{html.escape(alt)}">'

    rows = ''.join(f"<tr><td>{r['budget']}</td><td>{r['uncertainty_errors']}</td><td>{r['random_mean']:.3f}</td><td>{r['ratio_to_random_mean']:.1f}×</td><td>{r['uncertainty_error_share']:.1%}</td></tr>" for r in s['curves'])
    steps = [
        ('Question & decision framing (human)', 'NLP product owner allocates a limited review budget.'),
        ('Brief & orchestration (Claude Opus)', 'Compare uncertainty routing with repeated random allocation.'),
        ('Pipeline build (OpenAI Codex)', 'Exclude mixed labels; fit TF-IDF and logistic regression.'),
        ('SQL ⇄ pandas cross-check', f"All {len(s['sql_kontrol'])} exported-output checks agree within tolerance."),
        ('Independent review (Claude Sonnet)', 'Prior audit added a near-duplicate scan; this extension was not re-reviewed.'),
        ('Decision note', 'Pilot with blind adjudication and errors per reviewer-minute.'),
    ]
    strip = ''.join(f'<li><span class="stepno">{i}</span><h3>{html.escape(label)}</h3><p>{html.escape(detail)}</p></li>' for i, (label, detail) in enumerate(steps, 1))
    document = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Review routing | Decision dashboard</title>
<style>
:root{{--ink:{ink};--blue:{blue};--orange:{orange};--gray:{gray};--line:{light}}}
*{{box-sizing:border-box}}body{{margin:0;background:#FFFFFF;color:var(--ink);font:16px/1.55 'DejaVu Sans',Arial,sans-serif}}
main{{max-width:1100px;margin:auto;padding:42px 24px}}h1{{font-size:clamp(27px,4vw,43px);line-height:1.16;letter-spacing:-.035em;max-width:1000px}}h2{{font-size:23px;margin:0 0 18px}}h3{{font-size:14px;line-height:1.4}}
.eyebrow{{font-size:12px;color:var(--gray);text-transform:uppercase;letter-spacing:.15em}}.intro{{max-width:880px}}section{{margin-top:32px}}.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.card{{padding:24px;border:1px solid var(--line);border-radius:14px}}.card strong{{font-size:42px;display:block;line-height:1.2}}.card:first-child strong{{color:var(--blue)}}.card p{{margin:8px 0 0;font-size:14px}}img{{display:block;width:100%;height:auto}}figure{{margin:0}}figcaption{{font-size:14px;color:#57606A;margin:10px 0}}.chart{{border:1px solid var(--line);border-radius:14px;padding:16px}}
.tablewrap{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:14px}}caption{{text-align:left;margin-bottom:10px;color:#57606A}}th,td{{padding:12px;text-align:left;border-bottom:1px solid var(--line)}}th{{background:#F6F8FA}}.workflow{{background:#F6F8FA;padding:24px;border-radius:16px}}.steps{{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:18px;list-style:none;padding:0;margin:0}}.steps li{{background:white;border:1px solid var(--line);border-radius:12px;padding:14px;position:relative}}.steps li:not(:last-child)::after{{content:'→';position:absolute;right:-17px;top:22px;color:var(--gray)}}.stepno{{display:inline-grid;place-items:center;width:28px;height:28px;background:var(--ink);color:white;border-radius:50%;font-size:13px}}.steps p{{font-size:12px;margin:0}}.limits{{border-left:4px solid var(--orange);padding-left:20px}}.limits li{{margin:8px 0}}footer{{margin-top:32px;padding-top:16px;border-top:1px solid var(--line);font-size:13px;color:#57606A}}code{{overflow-wrap:anywhere}}
@media(max-width:850px){{.steps{{grid-template-columns:repeat(3,1fr)}}.steps li:nth-child(3)::after{{display:none}}}}@media(max-width:560px){{main{{padding:24px 16px}}.kpis,.steps{{grid-template-columns:1fr}}.steps li:not(:last-child)::after{{display:none}}.card strong{{font-size:36px}}th,td{{padding:9px}}}}
</style></head><body><main>
<section aria-label="Decision and owner"><header><p class="eyebrow">Decision brief / Human review routing</p><h1>{html.escape(title)}</h1>
<p class="intro">The customer-experience / NLP product owner decides whether to pilot lowest-confidence routing for a limited human-review budget.</p></header></section>
<section class="kpis" aria-label="Three key metrics">
<article class="card"><strong>{a['ratio_to_random_mean']:.1f}×</strong><h3>Review yield</h3><p>Disagreements found relative to the repeated random mean.</p></article>
<article class="card"><strong>{a['uncertainty_errors']}</strong><h3>Disagreements in {a['budget']} reviews</h3><p>Lowest-confidence queue, versus {a['random_mean']:.1f} at random.</p></article>
<article class="card"><strong>{s['errors_caught_share_200']:.1%}</strong><h3>All test disagreements caught</h3><p>By reviewing {s['test_pool_review_share_200']:.1%} of the held-out pool.</p></article></section>
<section aria-label="Main finding"><figure>{picture('hero.png', title)}<figcaption>Dataset-label disagreements are review candidates; independent human verification is still required.</figcaption></figure></section>
<section><h2>How the review budget changes the outcome</h2><figure class="chart">{picture('budget-support.png', 'Disagreements found by review budget for uncertainty and random routing')}<figcaption>Lowest-confidence routing concentrates disagreements across every tested budget; the gray band shows random-allocation variability.</figcaption></figure></section>
<section><h2>Choose a pilot budget</h2><div class="tablewrap"><table><caption>Compare budgets; use the {a['budget']}-review queue as the initial pilot, then measure reviewer time.</caption><thead><tr><th>Reviews</th><th>Lowest-confidence findings</th><th>Random mean</th><th>Yield</th><th>Errors caught</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section class="workflow"><h2>How this was built</h2><ol class="steps">{strip}</ol></section>
<section class="limits"><h2>Limits</h2><ul>
<li>One mixed-domain public dataset; review dates are unknown. Neutral and mixed-label records were excluded; labels have no independent human verification.</li>
<li>Fixed-model evidence only. Near-duplicate test rows account for {s['leakage']['near_duplicate_share']:.1%}; excluding them leaves a {s['leakage']['clean_ratio_200']:.1f}× yield against exact random expectation. Style effects and domain shift remain unresolved.</li>
<li>Scores are uncalibrated; perfect correction is assumed. Reviewer time, financial benefit and live performance were not measured.</li>
</ul></section><footer>Open data · reproducible: <code>python analiz/run.py</code><br>Source: We Bears / Hugging Face · Unknown review dates · SQL ⇄ pandas: {len(s['sql_kontrol'])}/{len(s['sql_kontrol'])} checks passed · Prior independent audit documented in denetim.md.</footer>
</main></body></html>'''
    (out / 'dashboard.html').write_text(document, encoding='utf-8')
    audit = '\n\n## SQL çapraz kontrolü\n\nDuckDB ham CSV’yi doğrudan, tahmin ve rastgele tekrar CSV’lerini ayrı tablolara yükler. '
    audit += 'Model SQL’de yeniden eğitilmez. Bağımsız SQL sıralaması olasılığın 0,5’e uzaklığını ve eşitlikte dışa aktarım sırasını kullanır; pandas aynı kararlı sırayı yeniden hesaplar. '
    audit += 'Mutlak tolerans 1e-9; uyuşmazlıkta betik durur. Ana oran tekrarlı rastgele ortalamayı payda alır.\n\n'
    audit += '| Sayı | SQL | pandas | Eşit |\n|---|---:|---:|---|\n'
    for name, v in s['sql_kontrol'].items():
        audit += f"| {name} | {v['sql']:.12g} | {v['pandas']:.12g} | {v['esit']} |\n"
    audit += '\nSonuç: tüm kontroller geçti; yöntem ve önceki analiz sonuçları değişmedi. Sorgu çıktıları `sql/` altında. '
    audit += 'Bu SQL/görsel eklemesi için yeni Claude Sonnet incelemesi yapılmadı. '
    audit += '`dashboard.png` tarayıcı başlatmama sınırı nedeniyle üretilmedi; HTML bağımsız ve çevrimdışıdır.\n'
    with (out / 'denetim.md').open('a', encoding='utf-8') as file:
        file.write(audit)
