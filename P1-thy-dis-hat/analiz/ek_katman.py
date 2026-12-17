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


def presentation(s, out):
    # Hero, support charts and dashboard live in gorsel.py (shared style: vitrin_stil.py).
    from gorsel import gorseller
    gorseller(s, out)
    audit = out/'denetim.md'
    section = '\n\n## SQL çapraz kontrolü\n\nDuckDB, 11 yerel YOLCU sayfasını yeniden okur; LAG ile aylık fark, pencere sıralamasıyla yoğun üç ay ve aday önceliği hesaplanır. SQL sonuçları `cikti/sql/` altında saklanır.\n\n| Sayı | SQL | pandas | Eşit (mutlak tolerans 1e-9) |\n|---|---:|---:|---|\n'
    section += '\n'.join(f"| {key} | {v['sql']:.12g} | {v['pandas']:.12g} | {v['esit']} |" for key,v in s['sql_kontrol'].items())
    section += '\n\nAday sırası, büyüme, yoğun üç ay payı ve skor da pandas ile karşılaştırıldı. Uyuşmazlık yok; yöntem ve önceki sayılar değişmedi. Önceki Sonnet denetimi mevcut analiz içindir; yeni SQL/görsel katmanı bağımsız Sonnet denetiminden geçmedi. README ve veri/ için yazma adımları brief sınırlarını korumak amacıyla kaldırıldı. Dashboard ekran görüntüsü tarayıcı başlatılmadığı için üretilmedi.\n'
    audit.write_text(audit.read_text(encoding='utf-8')+section,encoding='utf-8')
