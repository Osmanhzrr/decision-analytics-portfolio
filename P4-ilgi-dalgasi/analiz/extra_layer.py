"""Offline SQL audit and presentation layer; raw data remains read-only."""
import base64
import json
import math
import re
import html
import duckdb
import pandas as pd
import matplotlib.pyplot as plt


def build(root, peaks, numbers):
    out = root / 'cikti'
    con = duckdb.connect()
    raw = []
    for q in numbers['quality']:
        # Load raw JSON observations, including the excluded short series.
        p = root / 'veri' / q['file']
        d = pd.DataFrame(json.loads(p.read_text(encoding='utf-8'))['items'])
        d['page'] = p.stem
        d['date'] = pd.to_datetime(d.timestamp.str[:8], format='%Y%m%d')
        raw.append(d[['page', 'date', 'views']])
    con.register('raw_daily', pd.concat(raw, ignore_index=True))
    con.register('selected_peaks', peaks[['page', 'peak']])
    events = pd.DataFrame(json.loads((root/'veri/events.json').read_text(encoding='utf-8')))
    con.register('events', events)
    # Selection is shared; baseline and all audited window metrics are recomputed in SQL.
    con.execute('''CREATE VIEW excess AS
    WITH baseline AS (
      SELECT *, median(views) OVER (PARTITION BY page ORDER BY date
        ROWS BETWEEN 28 PRECEDING AND 1 PRECEDING) AS base
      FROM raw_daily
    ), windows AS (
      SELECT p.page, p.peak, date_diff('day', CAST(p.peak AS DATE), d.date)+1 AS day_no,
        greatest(d.views-b.base, 0) AS extra,
        greatest(b.views-b.base, 0) AS peak_extra
      FROM selected_peaks p JOIN baseline b ON p.page=b.page AND CAST(p.peak AS DATE)=b.date
      JOIN raw_daily d ON d.page=p.page AND d.date BETWEEN b.date AND b.date+INTERVAL 27 DAY
    )
    SELECT *, sum(extra) OVER (PARTITION BY page, peak) AS total,
      sum(extra) OVER (PARTITION BY page, peak ORDER BY day_no
      ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cumulative FROM windows''')
    results = {}
    sqlout = out/'sql'
    sqlout.mkdir(exist_ok=True)
    for name, query in re.findall(r'-- name: (\w+)\s*\n(.*?)(?=-- name:|\Z)', (root/'analiz/sorgular.sql').read_text(encoding='utf-8'), re.S):
        results[name] = con.execute(query).df()
        results[name].to_csv(sqlout/f'{name}.csv', index=False, encoding='utf-8')
    event = results['event_deadline'].iloc[0]
    decay = results['peak_decay'].iloc[0]
    checks = {
        'recommend_days': (event.recommend_days, numbers['recommend_days']),
        'median_event_t70': (event.median_event_t70, numbers['event_t70']['50%']),
        'median_half_life': (decay.half_life, numbers['summary']['half_life']['median']),
        'median_share7': (decay.share7, numbers['summary']['share7']['median']),
    }
    numbers['sql_kontrol'] = {k: {'sql': float(a), 'pandas': float(b), 'esit': math.isclose(a,b,rel_tol=0,abs_tol=1e-9)} for k,(a,b) in checks.items()}
    assert all(c['esit'] for c in numbers['sql_kontrol'].values()), numbers['sql_kontrol']
    (out/'sayilar.json').write_text(json.dumps(numbers,ensure_ascii=False,indent=2),encoding='utf-8')
    audit = '\n\n## SQL çapraz kontrolü\nHam JSON günlük kayıtları DuckDB’ye yüklendi; seçilmiş tepe tarihleri ortak, önceki 28 gözlemin tabanı ve pencere ölçüleri SQL ile yeniden hesaplandı. Tepe seçiminin bağımsız denetimi değildir. Ghibli dışlama kuralı korundu. Mutlak tolerans: 1e-9.\n'
    audit += '\n'.join(f"- {k}: SQL={v['sql']}, pandas={v['pandas']}, eşit={v['esit']}" for k,v in numbers['sql_kontrol'].items())
    audit += '\nSonuç: tüm kontroller eşit; yöntem ve önceki sonuçlar değişmedi. SQL sorguları: analiz/sorgular.sql; tablolar: cikti/sql/.\n'
    with (out/'denetim.md').open('a',encoding='utf-8') as f: f.write(audit)
    con.close()
    present(out, numbers, results['language_priority'])
    print('SQL CHECK:', json.dumps(numbers['sql_kontrol']))


def present(out, s, language):
    # All displayed measured values come from the serialized numbers artifact.
    s = json.loads((out/'sayilar.json').read_text(encoding='utf-8'))
    blue, ink, gray = '#2F6FEB', '#1F2328', '#8C959F'
    title = f"Publish within {s['recommend_days']} days of a dated event; start production immediately."
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':ink})
    fig = plt.figure(figsize=(8,4.5),dpi=200,facecolor='white')
    fig.text(.07,.91, f"Publish within {s['recommend_days']} days of a dated event;",fontsize=20,weight='bold')
    fig.text(.07,.84,'start production immediately.',fontsize=20,weight='bold')
    fig.text(.07,.77,f"Wikimedia daily user pageviews · {s['start']} to {s['end']}",fontsize=9,color=gray)
    fig.text(.07,.46,str(s['recommend_days']),fontsize=100,color=blue,weight='bold')
    fig.text(.29,.51,'days',fontsize=26,color=blue)
    fig.text(.07,.35,'Provisional publishing deadline',fontsize=14,weight='bold')
    fig.text(.07,.23,f"Median time to 70% of excess attention: {s['event_t70']['50%']:g} days\nBased on {s['event_aligned_n']} dated article-event matches; cross-language matches overlap.",fontsize=10,linespacing=1.6)
    fig.text(.07,.08,'A planning heuristic. Not an optimal posting day or measured reach uplift.',fontsize=9,color=gray)
    fig.savefig(out/'hero.png',dpi=200);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,3),facecolor='white')
    vals=[s['summary']['share3']['median'],s['summary']['share7']['median']]
    ax.barh(['First 3 days','First 7 days'],vals,color=['#D0D7DE',gray])
    for i,v in enumerate(vals): ax.text(v+1,i,f'{v:.1f}%',va='center',color=ink)
    ax.set_xlim(0,110);ax.set_xlabel('Median share of 28-day excess attention (%)')
    for spine in ax.spines.values():spine.set_visible(False)
    fig.tight_layout();fig.savefig(out/'attention-share.png',dpi=200);plt.close(fig)
    def img(file,alt):
        return f'<img alt="{alt}" src="data:image/png;base64,{base64.b64encode((out/file).read_bytes()).decode()}">'
    kpis=[(f"{s['recommend_days']} days",'Provisional deadline after a dated event'),(f"{s['summary']['half_life']['median']:g} days",'Median excess half-life across article peaks'),(f"{s['summary']['share7']['median']:.1f}%",'Median excess captured in the first seven peak-inclusive days')]
    steps=[('Question & decision framing (human)','Content team: allocate limited AI coverage.'),('Brief & orchestration (Claude Opus)','Separate event-aligned deadlines from peak metrics.'),('Pipeline build (OpenAI Codex)','Audit raw daily series and preserve unexplained peaks.'),('SQL ⇄ pandas cross-check','Recompute baselines and verify four key metrics.'),('Independent review (Claude Sonnet)','Earlier review caught the Musk source-date mismatch.'),('Decision note','Start immediately; test the provisional deadline prospectively.')]
    table=''.join(f"<tr><td>{lang.upper()}</td><td>{s['by_language'][lang]['n']}</td><td>{s['by_language'][lang]['t70']['median']:g} days</td></tr>" for lang in language.language)
    doc='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI attention timing</title><style>
    *{box-sizing:border-box}body{margin:0;background:#FFFFFF;color:#1F2328;font:16px/1.55 system-ui,sans-serif}main{max-width:1100px;margin:auto;padding:32px 20px}h1{font-size:clamp(28px,4vw,44px);line-height:1.15}h2{margin-top:36px}.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.card,.step{border:1px solid #D0D7DE;border-radius:12px;padding:18px}.card strong{font-size:32px;color:#2F6FEB;display:block}img{width:100%;height:auto}figure{margin:24px 0}figcaption,footer{color:#59636e;font-size:14px}.flow{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}.step{position:relative;padding:12px;font-size:13px}.step b{display:block}.step span{display:block;color:#8C959F;font-size:23px}.step:not(:last-child):after{content:'→';position:absolute;right:-12px;top:18px;color:#8C959F}table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:12px;border-bottom:1px solid #D0D7DE}@media(max-width:760px){.kpis{grid-template-columns:1fr}.flow{grid-template-columns:repeat(2,1fr)}.step:after{display:none}main{padding:20px 14px}}
    </style><main>'''
    doc+=f'<header><h1>{html.escape(title)}</h1><p>The content lead decides when to publish limited AI coverage, using a provisional deadline.</p></header><section class="kpis">'
    doc+=''.join(f'<article class="card"><strong>{v}</strong><p>{t}</p></article>' for v,t in kpis)+'</section>'
    doc+='<figure>'+img('hero.png',title)+'</figure><section><h2>Attention arrives early</h2><figure>'+img('attention-share.png','Median excess attention shares in the first three and seven days')+'<figcaption>Peak-inclusive excess is concentrated early; this is not measured social reach.</figcaption></figure></section>'
    doc+='<section><h2>Planning by language sample</h2><table><thead><tr><th>Edition</th><th>Article peaks</th><th>Median peak-inclusive 70% window</th></tr></thead><tbody>'+table+'</tbody></table><p>Shorter windows rank first for planning; editions contain different article mixes, not national audiences.</p></section>'
    doc+='<section><h2>How this was built</h2><div class="flow">'+''.join(f'<article class="step"><span>{i}</span><b>{a}</b><p>{b}</p></article>' for i,(a,b) in enumerate(steps,1))+'</div></section>'
    doc+=f'<section><h2>Limits</h2><ul><li>Wikipedia is a proxy for attention; no commercial uplift or optimal posting day is established.</li><li>The dated sample contains {s["event_aligned_n"]} article-event matches; attribution is interpretive and cross-language matches overlap. Ghibli report dates are excluded from event timing.</li><li>Peaks require hindsight; positive fixed-baseline excess is not causal lift. Validate using publication delays and reach in a prospective pilot.</li></ul></section><footer>Open data · reproducible: <code>python analiz/run.py</code></footer></main></html>'
    (out/'dashboard.html').write_text(doc,encoding='utf-8')
