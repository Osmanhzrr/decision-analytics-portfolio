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
    # Hero, support chart and dashboard live in gorsel.py (shared style: vitrin_stil.py).
    from gorsel import gorseller
    s=json.loads((out/'sayilar.json').read_text(encoding='utf-8'))
    gorseller(s,out)
    audit=out/'denetim.md'
    audit.write_text(audit.read_text(encoding='utf-8')+f"\n## SQL çapraz kontrolü\nDuckDB ham yerel JSON-stat verisini bağımsız çözer; LAG ile aylık değişim, kategori − genel HICP farkı ve kategori-yıl merkezleme hesaplanır. SQL her yılı diğer sekiz yıldan seçilen iki ayla sınar. `sql/month_effects.csv`, `sql/loo_consistency.csv`, `sql/confidence_summary.csv` üretilir.\n\nKategori sayısı: 7/7; yüksek: 4/4; orta: 1/1; düşük: 2/2 (SQL/pandas). Ayrıca 84 ay etkisi ve 14 yıl dışı pencere sayımı kontrol edildi: toplam {len(s['sql_kontrol'])} karşılaştırma geçti (mutlak tolerans 1e-9). Ayrıntılar `sayilar.json → sql_kontrol`. Önceki yöntem ve sonuçlar değişmedi. README ve veri yeniden yazımları kapsam gereği kaldırıldı. Dashboard ekran görüntüsü tarayıcı başlatma yasağı nedeniyle üretilmedi.\n",encoding='utf-8')

