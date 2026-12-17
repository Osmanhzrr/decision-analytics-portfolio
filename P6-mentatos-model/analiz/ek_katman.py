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
    # Hero, architecture, support chart and dashboard live in gorsel.py (shared style: vitrin_stil.py).
    from gorsel import gorseller
    gorseller(s, OUT)
