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
    # Hero, support charts and dashboard live in gorsel.py (shared style: vitrin_stil.py).
    from gorsel import gorseller
    out = root / 'cikti'
    s = json.loads((out / 'sayilar.json').read_text(encoding='utf-8'))
    gorseller(s, out)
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
