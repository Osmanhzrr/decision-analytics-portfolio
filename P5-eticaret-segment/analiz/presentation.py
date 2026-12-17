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

    # Hero, support chart and dashboard live in gorsel.py (shared style: vitrin_stil.py).
    from gorsel import gorseller
    gorseller(n, out)
    print('SQL cross-check:', json.dumps(n['sql_kontrol'], ensure_ascii=False))
