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
    # Hero, support chart and dashboard live in gorsel.py (shared style: vitrin_stil.py).
    s = json.loads((out/'sayilar.json').read_text(encoding='utf-8'))
    from gorsel import gorseller
    gorseller(s, out, list(language.language))
