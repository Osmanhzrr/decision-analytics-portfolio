"""SQL verification and standalone English presentation; local inputs only."""
import base64
import html
import re
import json
import math
from pathlib import Path
import duckdb
import openpyxl
import pandas as pd
import matplotlib.pyplot as plt


def sql_layer(s, data, out, clean, excluded):
    # Read the immutable source sheets again; SQL derives monthly differences independently.
    rows = []
    for month, path in enumerate(sorted(data.glob('dhmi-2026*.xlsx')), 1):
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        for row in list(wb['YOLCU'].values)[3:]:
            if row[0] == 'DHMİ TOPLAMI':
                break
            rows.append([month, clean(row[0]), *row[1:7]])
        wb.close()
    cumulative = pd.DataFrame(rows, columns=['month','airport','dom25','int25','total25','dom26','int26','total26'])
    exclusions = pd.DataFrame({'airport': list(excluded)})
    folder = out/'sql'
    folder.mkdir(exist_ok=True)
    results = {}
    with duckdb.connect(':memory:') as con:
        con.register('cumulative', cumulative)
        con.register('exclusions', exclusions)
        source = (Path(__file__).parent/'sorgular.sql').read_text(encoding='utf-8-sig')
        parts = re.split(r'^-- name: (\w+)\s*$', source, flags=re.M)
        for name, query in zip(parts[1::2], parts[2::2]):
            frame = con.execute(query).df()
            frame.to_csv(folder/(name+'.csv'), index=False, encoding='utf-8')
            results[name] = frame
            con.register(name, frame)
    assert results['priority_ranking'].airport.head(3).tolist() == [r['airport'] for r in s['top3']]
    result = results['shortlist_summary'].iloc[0]
    s['sql_kontrol'] = {}
    for key in result.index:
        sql, pandas = float(result[key]), s[key]
        same = math.isclose(sql, pandas, abs_tol=1e-9, rel_tol=0)
        s['sql_kontrol'][key] = {'sql': sql, 'pandas': pandas, 'esit': same}
        assert same, f'SQL mismatch: {key}'
    # Verify the complete candidate ranking, not only the headline aggregates.
    for field in ['int_growth_pct','top3_share_pct','score']:
        for sql, pandas in zip(results['priority_ranking'][field], [r[field] for r in s['ranking']]):
            assert abs(sql-pandas) <= 1e-9, field


BG, TEXT, BLUE, ORANGE, GREY, LIGHT = '#FFFFFF','#1F2328','#2F6FEB','#E0782F','#8C959F','#D0D7DE'


def presentation(s, out):
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':TEXT,'axes.labelcolor':TEXT,'xtick.color':TEXT,'ytick.color':TEXT})
    title = 'Prioritize Ankara, Gaziantep and Diyarbakır\nfor international route feasibility review'
    fig = plt.figure(figsize=(8,4.5), dpi=200, facecolor=BG)
    fig.text(.06,.91,title,fontsize=16,weight='bold',va='top')
    fig.text(.06,.755,'DHMİ passenger movements · Jan–Nov 2026 vs Jan–Nov 2025 · provisional',fontsize=8,color=GREY)
    fig.text(.06,.58,f"+{s['top3_growth_pct']:.1f}%",fontsize=44,weight='bold',color=BLUE)
    fig.text(.06,.49,f"+{s['top3_increment']:,} international movements across the shortlist",fontsize=10)
    ax = fig.add_axes([.30,.17,.61,.24])
    ax.barh(['2025','2026'],[s['top3_int25'],s['top3_total_int26']],color=[LIGHT,BLUE],height=.5)
    for i,v in enumerate([s['top3_int25'],s['top3_total_int26']]):
        ax.text(v+45000,i,f'{v:,}',va='center',fontsize=9)
    ax.set_xlim(0,s['top3_total_int26']*1.29); ax.set_xticks([])
    ax.tick_params(axis='y',length=0)
    for spine in ax.spines.values(): spine.set_visible(False)
    fig.text(.06,.045,f"Ankara accounts for {s['ankara_share_of_top3_int26_pct']:.1f}% of shortlisted volume. Observed activity is not incremental demand.",fontsize=8,color=GREY)
    fig.savefig(out/'hero.png',dpi=200); plt.close(fig)
    fig, axes = plt.subplots(1,2,figsize=(10,3.8),dpi=160,facecolor=BG)
    for ax,field,label in [(axes[0],'int_growth_pct','International growth (%)'),(axes[1],'top3_share_pct','Busiest three observed months (%)')]:
        ax.barh([r['airport'] for r in s['top3']],[r[field] for r in s['top3']],color=GREY)
        ax.invert_yaxis(); ax.set_title(label,fontsize=10,loc='left')
        ax.set_xlim(0,max(r[field] for r in s['top3'])*1.28)
        for i,r in enumerate(s['top3']): ax.text(r[field]+.35,i,f"{r[field]:.1f}%",va='center',fontsize=9)
        ax.set_xticks([]); ax.tick_params(length=0)
        for spine in ax.spines.values(): spine.set_visible(False)
    fig.tight_layout(); fig.savefig(out/'dashboard-support.png',dpi=160); plt.close(fig)
    def img(name, alt):
        return '<img alt="'+html.escape(alt)+'" src="data:image/png;base64,'+base64.b64encode((out/name).read_bytes()).decode()+'">'
    kpis = [(f"{s['top3_growth_pct']:.1f}%",'Combined international growth','Same observed period, year on year'),(f"+{s['top3_increment']:,}",'International movement increase','Across the three recommended airports'),(f"{s['ankara_share_of_top3_int26_pct']:.1f}%",'Ankara share of shortlist volume','Scale materially shapes this recommendation')]
    cards = ''.join(f'<article class="kpi"><strong>{v}</strong><h3>{label}</h3><p>{meaning}</p></article>' for v,label,meaning in kpis)
    rows = ''.join(f"<tr><td>{html.escape(r['airport'])}</td><td>{r['int26']:,}</td><td>{r['int_growth_pct']:.1f}%</td><td>{r['score']:.2f}</td></tr>" for r in s['ranking'][:8])
    steps = [('Question & decision framing (human)','Choose where THY/AJet should investigate international opportunities.'),('Brief & orchestration (Claude Opus)','Scope an outside-in screen of Anatolian airports.'),('Pipeline build (OpenAI Codex)','Difference cumulative DHMİ releases before measuring concentration.'),('SQL ⇄ pandas cross-check','Recompute growth, increase, volume and Ankara share from source sheets.'),('Independent review (Claude Sonnet)','Prior audit exposed Ankara scale dominance; this extension has local checks only.'),('Decision note','Recommend feasibility work; retain Konya as reserve. Human approval pending.')]
    strip = ''.join(f'<article class="step"><b>{i:02d} →</b><h3>{label}</h3><p>{detail}</p></article>' for i,(label,detail) in enumerate(steps,1))
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>THY/AJet | International feasibility priorities</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:{BG};color:{TEXT};font:16px/1.6 'DejaVu Sans',sans-serif}}main{{max-width:1100px;margin:auto;padding:40px 20px}}h1{{font-size:clamp(26px,4vw,42px);line-height:1.2;max-width:1000px}}h2{{font-size:24px}}h3{{font-size:15px;line-height:1.4}}.eyebrow,footer{{color:{GREY};font-size:13px}}section{{margin:36px 0}}.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.kpi{{border:1px solid {LIGHT};border-radius:12px;padding:22px}}.kpi strong{{font-size:36px;color:{BLUE}}}.kpi p,.step p{{font-size:13px}}img{{display:block;width:100%;height:auto}}figure{{margin:0}}figcaption{{font-size:14px;color:{TEXT};padding:12px 0}}.scroll{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;font-size:14px}}td,th{{text-align:left;padding:12px;border-bottom:1px solid {LIGHT}}}.steps{{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}}.step{{border-top:3px solid {ORANGE};background:#F6F8FA;padding:14px}}.step b{{color:{ORANGE};font-size:22px}}footer{{border-top:1px solid {LIGHT};padding-top:20px}}@media(max-width:760px){{.grid{{grid-template-columns:1fr}}.steps{{grid-template-columns:repeat(2,1fr)}}main{{padding:24px 16px}}}}
    </style></head><body><main>
    <header><div class="eyebrow">NETWORK PLANNING · DHMİ OPEN DATA · JAN–NOV 2026 / 2025</div><h1>{title.replace(chr(10),' ')}</h1><p>THY/AJet network planning and marketing decide which airports merit route, frequency and market feasibility research.</p></header>
    <section aria-label="Three key indicators" class="grid">{cards}</section>
    <section aria-label="Main finding"><figure>{img('hero.png','Shortlisted international movements grew 12.0 percent')}<figcaption>Growth supports a research priority; Ankara is an added-route or frequency question, rather than a newly discovered market.</figcaption></figure></section>
    <section><h2>Growth and seasonal concentration</h2><figure>{img('dashboard-support.png','International growth and busiest-three-month share by shortlisted airport')}<figcaption>Diyarbakır grows fastest among the shortlist; Gaziantep has the most balanced observed season.</figcaption></figure></section>
    <section><h2>Feasibility study queue</h2><p>Ordered by the stated growth, scale and season score; Konya is the reserve candidate.</p><div class="scroll"><table><thead><tr><th>Airport</th><th>International movements</th><th>Growth</th><th>Screen score</th></tr></thead><tbody>{rows}</tbody></table></div></section>
    <section><h2>How this was built</h2><div class="steps">{strip}</div></section>
    <section><h2>Limits</h2><ul><li>Arrivals plus departures are movements, not unique people or origin–destination demand. Fares, costs and capacity are unavailable.</li><li>Provisional cumulative releases include revisions. Monthly differences cover January–November; December is excluded.</li><li>The shortlist survives {s['grid_same_set']} of {s['grid_runs']} weight runs. Without Ankara, Gaziantep and Diyarbakır each remain in {s['no_ankara_grid_runs']} of {s['no_ankara_grid_runs']} runs; these are sensitivity checks, not probabilities.</li></ul></section>
    <footer>Open data · reproducible: <code>python analiz/run.py</code></footer></main></body></html>'''
    (out/'dashboard.html').write_text(page,encoding='utf-8')
    audit = out/'denetim.md'
    section = '\n\n## SQL çapraz kontrolü\n\nDuckDB, 11 yerel YOLCU sayfasını yeniden okur; LAG ile aylık fark, pencere sıralamasıyla yoğun üç ay ve aday önceliği hesaplanır. SQL sonuçları `cikti/sql/` altında saklanır.\n\n| Sayı | SQL | pandas | Eşit (mutlak tolerans 1e-9) |\n|---|---:|---:|---|\n'
    section += '\n'.join(f"| {key} | {v['sql']:.12g} | {v['pandas']:.12g} | {v['esit']} |" for key,v in s['sql_kontrol'].items())
    section += '\n\nAday sırası, büyüme, yoğun üç ay payı ve skor da pandas ile karşılaştırıldı. Uyuşmazlık yok; yöntem ve önceki sayılar değişmedi. Önceki Sonnet denetimi mevcut analiz içindir; yeni SQL/görsel katmanı bağımsız Sonnet denetiminden geçmedi. README ve veri/ için yazma adımları brief sınırlarını korumak amacıyla kaldırıldı. Dashboard ekran görüntüsü tarayıcı başlatılmadığı için üretilmedi.\n'
    audit.write_text(audit.read_text(encoding='utf-8')+section,encoding='utf-8')
