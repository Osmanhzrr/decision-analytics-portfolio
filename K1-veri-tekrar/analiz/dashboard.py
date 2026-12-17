"""SQL audit and self-contained English presentation, generated offline."""
import base64
import html
import json
import math
import re
import textwrap
import duckdb
import matplotlib.pyplot as plt


def build(root, normalize):
    out = root / 'cikti'
    n = json.loads((out / 'sayilar.json').read_text(encoding='utf-8'))
    con = duckdb.connect(':memory:')
    # Read raw Parquet independently of pandas. Share only the documented
    # Turkish normalization function; SQL checks aggregation and split logic.
    con.create_function('normalize_headline', normalize, ['VARCHAR'], 'VARCHAR')
    parts = []
    for split in ('train', 'validation', 'test'):
        path = str(root / 'veri' / f'news-{split}.parquet').replace("'", "''")
        parts.append(f"SELECT *, '{split}' AS split, normalize_headline(headline) AS normalized FROM read_parquet('{path}')")
    con.execute('CREATE TABLE news AS ' + ' UNION ALL '.join(parts))
    results = {}
    (out / 'sql').mkdir(exist_ok=True)
    sql = (root / 'analiz/sorgular.sql').read_text(encoding='utf-8')
    for name, query in re.findall(r'-- name: (\w+)\s*\n(.*?)(?=-- name:|\Z)', sql, re.S):
        frame = con.execute(query).df()
        frame.to_csv(out / 'sql' / f'{name}.csv', index=False, encoding='utf-8')
        results[name] = frame.set_index(frame.columns[0])
    diversity = results['split_diversity'].loc['train']
    pairs = {
        'train_rows': (int(diversity['rows']), n['splits']['train']['rows']),
        'train_distinct_headlines': (int(diversity['distinct_headlines']), n['splits']['train']['normalized_unique']),
        'train_excess_repetitions': (int(diversity['excess_repetitions']), n['splits']['train']['normalized_excess']),
        'test_seen_rows': (int(results['evaluation_leakage'].loc['test', 'seen_rows']), n['lookup_baseline']['test']['seen_rows']),
    }
    n['sql_kontrol'] = {k: dict(sql=a, pandas=b, esit=math.isclose(a, b, rel_tol=0, abs_tol=1e-9)) for k, (a, b) in pairs.items()}
    assert all(v['esit'] for v in n['sql_kontrol'].values()), n['sql_kontrol']
    n['versions']['duckdb'] = duckdb.__version__
    (out / 'sayilar.json').write_text(json.dumps(n, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    con.close()
    audit = out / 'denetim.md'
    checks = '\n'.join(f"- {k}: SQL={a}, pandas={b}; eşit." for k, (a, b) in pairs.items())
    audit.write_text(audit.read_text(encoding='utf-8') + '\n## SQL çapraz kontrolü\n\n'
                     + checks + '\n\nDuckDB ham Parquet dosyalarını doğrudan okur. SQL ve pandas sayımları 1e-9 mutlak toleransla karşılaştırılır; uyuşmazlık çalışmayı durdurur. Türkçe normalleştirme işlevi ortaktır: bu kontrol normalleştirme algoritmasının bağımsız doğrulaması değildir. Üç sorgu sonuçları `sql/` altındadır; kategori sıralaması pencere fonksiyonu kullanır. Önceki sonuçlar ve karar değişmedi. Dashboard bu ek katmanda üretildi; yukarıdaki pano yok ifadesi önceki brief kapsamını anlatır.\n', encoding='utf-8')

    plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': '#1F2328', 'axes.labelcolor': '#1F2328', 'figure.facecolor': '#FFFFFF'})
    t = n['splits']['train']; test = n['splits']['test']
    decision = (out / 'decision-note.md').read_text(encoding='utf-8').splitlines()[0]
    source = f"Tuğrul Kaya · Hugging Face · observed row dates {n['pooled']['date_min']}–{n['pooled']['date_max']}"
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=200)
    fig.subplots_adjust(left=.16, right=.94, bottom=.24, top=.57)
    fig.text(.06, .93, '\n'.join(textwrap.wrap(decision, 62)), fontsize=14, weight='bold', va='top')
    fig.text(.06, .68, source, fontsize=7, color='#8C959F')
    ax.barh([1, 0], [t['rows'], t['normalized_unique']], color=['#D0D7DE', '#2F6FEB'], height=.45)
    ax.set_yticks([1, 0], ['Training rows', 'Distinct\nheadlines'], fontsize=9)
    ax.set_xlim(0, t['rows'] * 1.12); ax.set_xticks([])
    for spine in ax.spines.values(): spine.set_visible(False)
    ax.tick_params(axis='y', length=0)
    ax.text(t['rows']+15, 1, f"{t['rows']:,}", va='center', fontsize=12, color='#8C959F')
    ax.text(t['normalized_unique']+18, 0, f"{t['normalized_unique']} distinct inputs", va='center', fontsize=20, weight='bold', color='#2F6FEB')
    fig.text(.06, .10, f"All {test['rows']} test rows repeat training headlines.\nRecommendation: use for smoke checks, not independent evaluation.", fontsize=10)
    fig.savefig(out / 'hero.png', dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 3.2), dpi=160)
    labels = ['Train', 'Validation', 'Test']
    values = [n['splits'][s]['rows'] for s in ('train', 'validation', 'test')]
    ax.bar(labels, values, color='#D0D7DE', label='Rows')
    unique = [n['splits'][s]['normalized_unique'] for s in ('train', 'validation', 'test')]
    ax.scatter(labels, unique, color='#2F6FEB', zorder=3, label='Distinct headlines')
    for i, (rows, distinct) in enumerate(zip(values, unique)):
        ax.text(i, rows+20, f'{rows:,} rows', ha='center', fontsize=9)
        ax.annotate(f'{distinct} distinct', (i, distinct), xytext=(15, 8), textcoords='offset points', fontsize=9)
    ax.set_ylim(0, max(values)*1.2); ax.set_ylabel('Count'); ax.legend(frameon=False)
    for spine in ('top', 'right'): ax.spines[spine].set_visible(False)
    fig.tight_layout(); fig.savefig(out / 'split-diversity.png'); plt.close(fig)

    def img(name, alt):
        data = base64.b64encode((out / name).read_bytes()).decode('ascii')
        return f'<img alt="{html.escape(alt)}" src="data:image/png;base64,{data}">'
    kpis = [(f"{t['rows']:,}", 'Training rows', 'Apparent size before headline deduplication.'),
            (str(t['normalized_unique']), 'Distinct training headlines', 'The number of different normalized inputs.'),
            (f"{n['lookup_baseline']['test']['seen_rows']}/{test['rows']}", 'Test rows seen in training', 'No held-out test row brings an unseen headline.')]
    cards = ''.join(f'<article class="kpi"><strong>{v}</strong><h2>{label}</h2><p>{desc}</p></article>' for v, label, desc in kpis)
    steps = [('Question & decision framing (human)', 'Should a technical lead accept this benchmark?'),
             ('Brief & orchestration (Claude Opus)', 'Frame a public-data acceptance audit.'),
             ('Pipeline build (OpenAI Codex)', 'Audit headline diversity and split overlap.'),
             ('SQL ⇄ pandas cross-check', f"{len(pairs)} core counts agree; raw Parquet read twice."),
             ('Independent review (Claude Sonnet)', f"Prior audit caught {n['train_distinct_dates']} dates masking headline repetition; SQL addition not re-reviewed."),
             ('Decision note', 'Recommend rejection; final human sign-off pending.')]
    flow = ''.join(f'<article><b>{i:02d}</b><h3>{title}</h3><p>{desc}</p></article>' for i, (title, desc) in enumerate(steps, 1))
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Benchmark acceptance audit</title>
<style>*{{box-sizing:border-box}}body{{margin:0;background:#FFFFFF;color:#1F2328;font:16px/1.5 system-ui,sans-serif}}main{{max-width:1100px;margin:auto;padding:40px 22px}}h1{{font-size:clamp(26px,4vw,43px);line-height:1.15;max-width:1000px}}h2{{font-size:21px}}p{{margin:8px 0}}.eyebrow{{color:#8C959F;letter-spacing:.12em;text-transform:uppercase}}section{{margin:34px 0}}.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.kpi,.flow article{{border:1px solid #D0D7DE;border-radius:12px;padding:20px}}.kpi strong{{font-size:38px;color:#2F6FEB}}.kpi h2{{font-size:16px}}img{{width:100%;height:auto;display:block}}figure{{margin:0}}figcaption,.muted{{color:#626b75;font-size:14px}}.flow{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.flow article{{background:#f6f8fa;position:relative}}.flow b{{font-size:26px;color:#2F6FEB}}.flow h3{{font-size:16px}}.flow article:not(:last-child):after{{content:'→';position:absolute;right:6px;top:20px;color:#8C959F}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:12px;border-bottom:1px solid #D0D7DE}}footer{{border-top:1px solid #D0D7DE;padding-top:20px;color:#626b75}}@media(max-width:650px){{.kpis,.flow{{grid-template-columns:1fr}}main{{padding:24px 16px}}table{{font-size:14px}}}}</style></head><body><main>
<header><p class="eyebrow">Public data · benchmark acceptance audit</p><h1>{html.escape(decision)}</h1><p>An NLP/AI technical lead decides whether to accept this dataset as independent evaluation evidence.</p></header>
<section class="kpis" aria-label="Key metrics">{cards}</section>
<section aria-label="Main finding">{img('hero.png', decision)}</section>
<section><h2>More rows do not add new inputs</h2><figure>{img('split-diversity.png', 'Rows and distinct headlines across train, validation and test')}<figcaption>Every split contains the same small headline inventory; row counts overstate input diversity.</figcaption></figure></section>
<section><h2>Recommended use</h2><table><thead><tr><th>Priority</th><th>Action</th><th>Reason</th></tr></thead><tbody><tr><td>First</td><td>Reject as an independent benchmark</td><td>Every test row overlaps training.</td></tr><tr><td>Next</td><td>Acquire traceable new headlines</td><td>Deduplication cannot create unseen inputs.</td></tr><tr><td>Then</td><td>Separate whole headline groups</td><td>Prevent leakage across evaluation splits.</td></tr><tr><td>Retain</td><td>Use for pipeline smoke checks</td><td>Useful for mechanics, without generalization claims.</td></tr></tbody></table></section>
<section><h2>How this was built</h2><p class="muted">Prior roles follow the existing audit; the SQL and presentation additions were built by Codex.</p><div class="flow">{flow}</div></section>
<section><h2>Limits</h2><ul><li>Distinct normalized headlines are not statistical effective sample size or verified semantic diversity.</li><li>Near-duplicates, true publication dates, source rights and external model contamination were not verified.</li><li>Lookup accuracy demonstrates memorization capacity; final human acceptance remains pending.</li></ul></section>
<footer>Open data · reproducible: <code>python analiz/run.py</code><p>{html.escape(source)} · card license: CC BY 4.0 (unverified rights chain).</p></footer>
</main></body></html>'''
    (out / 'dashboard.html').write_text(page, encoding='utf-8')
    print(json.dumps({'sql_kontrol': n['sql_kontrol'], 'hero': '1600x900', 'dashboard': '7 sections; embedded images'}, ensure_ascii=False))
