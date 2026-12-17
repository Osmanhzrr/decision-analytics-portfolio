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

    # Hero, support chart and dashboard live in gorsel.py (shared style: vitrin_stil.py).
    from gorsel import gorseller
    gorseller(n, out)
    print(json.dumps({'sql_kontrol': n['sql_kontrol'], 'hero': '1600x900', 'dashboard': '7 sections; embedded images'}, ensure_ascii=False))
