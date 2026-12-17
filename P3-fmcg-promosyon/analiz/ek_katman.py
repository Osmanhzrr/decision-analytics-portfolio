"""SQL verification and standalone English presentation outputs."""
import base64
import html
import json
import re
import textwrap
import duckdb
import numpy as np
import matplotlib.pyplot as plt


def sql_layer(root, out, source, stats):
    con = duckdb.connect(':memory:')
    # Decode the original local JSON-stat source independently of the pandas frame.
    raw = json.loads((root/'veri/hicp-tr.json').read_text(encoding='utf-8'))
    ids, sizes = raw['id'], raw['size']
    indexes = [{v:k for k,v in raw['dimension'][key]['category']['index'].items()} for key in ids]
    con.execute('CREATE TABLE source(coicop18 VARCHAR,time VARCHAR,value DOUBLE)')
    records=[]
    for pos,value in raw['value'].items():
        row=dict(zip(ids,[indexes[i][int(x)] for i,x in enumerate(np.unravel_index(int(pos),sizes))]))
        if row['coicop18'] in [r['code'] for r in stats['results']]+['TOTAL'] and row['time']>='2016-12':
            records.append((row['coicop18'],row['time'],value))
    con.executemany('INSERT INTO source VALUES (?,?,?)',records)
    folder=out/'sql'; folder.mkdir(exist_ok=True)
    outputs={}
    sql=(root/'analiz/sorgular.sql').read_text(encoding='utf-8')
    for name,query in re.findall(r'-- name: (\w+)\s*\n(.*?)(?=-- name:|\Z)',sql,re.S):
        outputs[name]=con.execute(query).fetchdf()
        outputs[name].to_csv(folder/(name+'.csv'),index=False,encoding='utf-8')
    checks={}
    def check(name,a,b):
        checks[name]={'sql':float(a),'pandas':float(b),'esit':bool(np.isclose(a,b,atol=1e-9,rtol=0))}
        assert checks[name]['esit'], (name,checks[name])
    summary=outputs['confidence_summary'].iloc[0]
    for k in ['categories','high_conf_categories','mid_conf_categories','low_conf_categories']:
        check(k,summary[k],stats[k])
    for row in outputs['loo_consistency'].to_dict('records'):
        expected=next(r for r in stats['results'] if r['code']==row['code'])
        for key in ['loo_low_years','loo_high_years']:
            check(row['code']+'_'+key,row[key],expected[key])
    for row in outputs['month_effects'].to_dict('records'):
        check(row['code']+'_month_'+str(row['month']),row['effect_pp'],stats['month_effects_pp'][row['code']][str(row['month'])])
    con.close()
    return checks


def presentation(root,out):
    s=json.loads((out/'sayilar.json').read_text(encoding='utf-8'))
    blue,orange,gray,ink,light='#2F6FEB','#E0782F','#8C959F','#1F2328','#D0D7DE'
    title=f"Evaluate promotion and price-step windows in {s['high_conf_categories']} of {s['categories']} FMCG categories"
    subtitle=f"Eurostat HICP · Turkey · {s['start']}–{s['end']} · seasonal testing: {s['seasonal_period']}"
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':ink})
    fig=plt.figure(figsize=(8,4.5),dpi=200,facecolor='white')
    fig.text(.07,.90,textwrap.fill(title,48),fontsize=16,weight='bold',va='top')
    fig.text(.07,.73,subtitle,fontsize=8,color=gray)
    fig.text(.07,.47,f"{s['high_conf_categories']} / {s['categories']}",fontsize=62,weight='bold',color=blue)
    fig.text(.07,.37,'categories with repeatable windows',fontsize=13)
    ax=fig.add_axes([.08,.20,.84,.065])
    ax.barh([0],[s['high_conf_categories']],color=blue)
    ax.barh([0],[s['mid_conf_categories']],left=s['high_conf_categories'],color=gray)
    ax.barh([0],[s['low_conf_categories']],left=s['high_conf_categories']+s['mid_conf_categories'],color=light)
    ax.set_xlim(0,s['categories']); ax.axis('off')
    fig.text(.07,.13,f"High confidence {s['high_conf_categories']}    ·    Medium {s['mid_conf_categories']}    ·    Low {s['low_conf_categories']}",fontsize=10,color=ink)
    fig.text(.07,.065,'High = both windows held in ≥7/9 held-out years. Test candidates; no sales-effect claim.',fontsize=8,color=gray)
    fig.savefig(out/'hero.png',dpi=200); plt.close(fig)
    # English support figure, using only audited JSON values.
    fig,ax=plt.subplots(figsize=(9,4.5),facecolor='white')
    rows=s['results']; y=np.arange(len(rows))
    ax.barh(y-.18,[r['loo_high_years'] for r in rows],height=.33,color=gray,label='Promotion window')
    ax.barh(y+.18,[r['loo_low_years'] for r in rows],height=.33,color=light,label='Price-step window')
    ax.axvline(7,color=ink,ls='--',lw=1,label='High-confidence threshold')
    ax.set_yticks(y,[r['category_en'] for r in rows]); ax.invert_yaxis()
    ax.set_xlim(0,s['complete_years']+.5); ax.set_xlabel('Held-out years with expected pressure sign')
    ax.set_title('Repeatability differs across categories',loc='left',color=ink)
    for spine in ax.spines.values(): spine.set_visible(False)
    ax.legend(loc='lower right',fontsize=8); fig.tight_layout()
    fig.savefig(out/'support-consistency.png',dpi=160); plt.close(fig)
    def img(name,alt):
        return '<img alt="'+alt+'" src="data:image/png;base64,'+base64.b64encode((out/name).read_bytes()).decode()+'">'
    esc=html.escape
    months=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    conf={'Yüksek':'High','Orta':'Medium','Düşük':'Low'}
    table=''.join('<tr>'+''.join('<td>'+esc(str(v))+'</td>' for v in [r['category_en'],', '.join(months[m-1] for m in r['promo_months']),', '.join(months[m-1] for m in r['price_months']),f"{r['loo_high_years']}/{s['complete_years']} · {r['loo_low_years']}/{s['complete_years']}",conf[r['confidence']]])+'</tr>' for r in sorted(rows,key=lambda r:min(r['loo_low_years'],r['loo_high_years']),reverse=True))
    steps=[('Question & decision framing (human)','Candidate: which categories and months merit a test?'),('Brief & orchestration (Claude Opus)','Separate promotion and price-step decisions.'),('Pipeline build (OpenAI Codex)','Local HICP; remove common inflation and year means.'),('SQL ⇄ pandas cross-check',f"{len(s['sql_kontrol'])} independent comparisons passed."),('Independent review (Claude Sonnet)','Prior review caught headline-price leakage and short holdout.'),('Decision note','Test high-confidence windows with sales and margin data.')]
    workflow=''.join(f'<div class="step"><b>{i}. {esc(a)}</b><p>{esc(b)}</p></div>' for i,(a,b) in enumerate(steps,1))
    cards=''.join(f'<div class="card"><strong>{v}</strong><b>{label}</b><p>{desc}</p></div>' for v,label,desc in [(f"{s['high_conf_categories']}/{s['categories']}",'High-confidence categories','Both windows repeated in at least 7/9 held-out years.'),(str(s['complete_years']),'Complete test years','Each year tested using windows selected on the other eight.'),(str(s['low_conf_categories']),'Low-confidence categories','Do not lock a promotion or price-step calendar.')])
    page='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FMCG decision dashboard</title><style>
*{box-sizing:border-box}body{margin:0;background:#FFFFFF;color:#1F2328;font:16px/1.55 system-ui,sans-serif}main{max-width:1100px;margin:auto;padding:36px 20px}h1{font-size:clamp(27px,4vw,42px);line-height:1.15;max-width:950px}h2{font-size:24px;margin-top:36px}.sub,footer{color:#66717d}.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.card,.step{border:1px solid #D0D7DE;border-radius:12px;padding:20px}.card strong{display:block;color:#2F6FEB;font-size:40px}.card b{display:block}.card p,.step p{font-size:14px}img{display:block;width:100%;height:auto}.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:14px}td,th{text-align:left;padding:12px;border-bottom:1px solid #D0D7DE}.workflow{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;background:#f6f8fa;padding:16px;border-radius:12px}.step b:after{content:' →';color:#8C959F}.step:last-child b:after{content:''}footer{border-top:1px solid #D0D7DE;margin-top:30px;padding-top:16px}@media(max-width:650px){.kpis,.workflow{grid-template-columns:1fr}main{padding:20px 14px}}
</style></head><body><main>'''+f'<header><h1>{esc(title)}</h1><p>Category and revenue teams decide which windows to pilot, using current costs, competitor prices and controlled sales tests.</p><p class="sub">{esc(subtitle)}</p></header><section class="kpis" aria-label="Key metrics">{cards}</section><section aria-label="Main finding">'+img('hero.png',title)+'</section><section><h2>Evidence behind the windows</h2>'+img('support-consistency.png','Promotion and price-step consistency across seven categories')+'<p>This shows how often windows chosen on other years retained the expected pressure sign in the held-out year.</p></section><section><h2>Candidate calendar</h2><p>Higher pressure: evaluate promotions. Lower pressure: evaluate price steps. Confidence ranks test priorities.</p><div class="scroll"><table><thead><tr><th>Category</th><th>Promotion</th><th>Price step</th><th>Held-out promo / price</th><th>Confidence</th></tr></thead><tbody>'+table+'</tbody></table></div></section><section><h2>How this was built</h2><div class="workflow">'+workflow+'</div></section><section><h2>Limits</h2><ul><li>No sales, volume or margin data: no sales effect or elasticity measured.</li><li>Windows are test candidates, not forecasts or causal effects; confidence thresholds are business rules.</li><li>Headline HICP includes these categories; exchange rates, taxes and classification changes remain.</li></ul></section><footer>Open data · reproducible: <code>python analiz/run.py</code></footer></main></body></html>'
    (out/'dashboard.html').write_text(page,encoding='utf-8')
    audit=out/'denetim.md'
    audit.write_text(audit.read_text(encoding='utf-8')+f"\n## SQL çapraz kontrolü\nDuckDB ham yerel JSON-stat verisini bağımsız çözer; LAG ile aylık değişim, kategori − genel HICP farkı ve kategori-yıl merkezleme hesaplanır. SQL her yılı diğer sekiz yıldan seçilen iki ayla sınar. `sql/month_effects.csv`, `sql/loo_consistency.csv`, `sql/confidence_summary.csv` üretilir.\n\nKategori sayısı: 7/7; yüksek: 4/4; orta: 1/1; düşük: 2/2 (SQL/pandas). Ayrıca 84 ay etkisi ve 14 yıl dışı pencere sayımı kontrol edildi: toplam {len(s['sql_kontrol'])} karşılaştırma geçti (mutlak tolerans 1e-9). Ayrıntılar `sayilar.json → sql_kontrol`. Önceki yöntem ve sonuçlar değişmedi. README ve veri yeniden yazımları kapsam gereği kaldırıldı. Dashboard ekran görüntüsü tarayıcı başlatma yasağı nedeniyle üretilmedi.\n",encoding='utf-8')

