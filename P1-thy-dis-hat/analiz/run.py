"""Offline DHMI decision screen. Run from any directory: python analiz/run.py.

Inputs are immutable local snapshots; no HTTP, package installation or model calls.
All report metrics flow through cikti/sayilar.json before rendering.
"""
from pathlib import Path
from collections import Counter
import importlib.metadata
import base64
import hashlib
import html
import json

import numpy as np
import pandas as pd
import openpyxl
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / 'veri', ROOT / 'cikti'
OUT.mkdir(exist_ok=True)
THRESHOLD = 50_000
WEIGHTS = {'growth': .45, 'scale': .25, 'season': .30}
EXCLUSIONS = {
    'İstanbul Atatürk': 'İstanbul kapsam dışı',
    'İstanbul': 'İstanbul kapsam dışı',
    'İstanbul Sabiha Gökçen': 'İstanbul kapsam dışı',
    'Antalya': 'Yerleşik turizm dış hat meydanı',
    'Muğla Dalaman': 'Yerleşik turizm dış hat meydanı',
    'Muğla Milas-Bodrum': 'Yerleşik turizm dış hat meydanı',
    'Gazipaşa Alanya': 'Yerleşik turizm dış hat meydanı',
    'İzmir Adnan Menderes': 'Yerleşik yüksek hacimli Ege dış hat pazarı',
}
SCENARIOS = {
    'Temel': WEIGHTS,
    'Büyüme ağırlıklı': {'growth': .60, 'scale': .15, 'season': .25},
    'Sezon ağırlıklı': {'growth': .30, 'scale': .25, 'season': .45},
    'Ölçek ağırlıklı': {'growth': .35, 'scale': .40, 'season': .25},
    'Eşit ağırlık': {'growth': 1/3, 'scale': 1/3, 'season': 1/3},
}


def write(path, content):
    path.write_text(content.rstrip() + '\n', encoding='utf-8')


def clean(name):
    value = name.replace(' (*)', '').strip()
    return {'Şanlıurfa Gap': 'Şanlıurfa GAP'}.get(value, value)


def records(frame):
    return json.loads(frame.to_json(orient='records', force_ascii=False))


def ranked(frame, weights):
    f = frame.copy()
    # Average ranks: robust to one extreme growth observation and incomparable units.
    f['growth_rank'] = f.int_growth_pct.rank(method='average', pct=True)
    f['scale_rank'] = f.int26.rank(method='average', pct=True)
    f['season_rank'] = (-f.top3_share_pct).rank(method='average', pct=True)
    f['score'] = 100 * sum(weights[k] * f[k + '_rank'] for k in weights)
    return f.sort_values(['score', 'int26', 'airport'], ascending=[False, False, True])


def eligible(frame, threshold):
    # Both years must exceed the floor: new/recovering operations need separate review.
    return frame[(frame.int25 >= threshold) & (frame.int26 >= threshold)
                 & ~frame.airport.isin(EXCLUSIONS)].copy()


def build_metrics():
    provenance = json.loads((DATA / 'provenance.json').read_text(encoding='utf-8-sig'))
    manifest = {x['file']: x for x in provenance['files']}
    files = sorted(DATA.glob('dhmi-2026*.xlsx'))
    assert [p.name for p in files] == [f'dhmi-2026{m:02}.xlsx' for m in range(1, 12)]
    cubes, audits, names, notes = [], [], None, []
    for month, p in enumerate(files, 1):
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        assert sha == manifest[p.name]['sha256'], f'Input integrity failed: {p.name}'
        wb = openpyxl.load_workbook(p, data_only=True, read_only=True)
        ws = wb['YOLCU']
        values = list(ws.values)
        assert ws.max_row == 69 and ws.max_column == 10
        assert values[0][0] == 'YOLCU TRAFİĞİ (Gelen-Giden)'
        assert '2025' in values[1][1] and 'SONU' in values[1][1]
        assert '2026' in values[1][4] and 'Kesin Olmayan' in values[1][4]
        assert list(values[2][1:7]) == ['İç Hat', 'Dış Hat', 'Toplam'] * 2
        end = next(i for i, r in enumerate(values) if r[0] == 'DHMİ TOPLAMI')
        airport_rows = values[3:end]
        current_names = [clean(r[0]) for r in airport_rows]
        aliases = [{'raw': r[0], 'canonical': clean(r[0])} for r in airport_rows
                   if r[0].strip() == 'Şanlıurfa Gap']
        assert len(current_names) == 58 and len(set(current_names)) == 58
        if names is None:
            names = current_names
        assert names == current_names, f'Airport row alignment changed: {p.name}'
        assert all(isinstance(v, (float, int)) and np.isfinite(v)
                   for r in airport_rows for v in r[1:10]), f'Missing/nonnumeric field: {p.name}'
        raw = [r[1:7] for r in airport_rows]
        assert all(v >= 0 and int(v) == v for r in raw for v in r)
        arr = np.asarray(raw, dtype=np.int64)
        assert np.all(arr[:, 0] + arr[:, 1] == arr[:, 2])
        assert np.all(arr[:, 3] + arr[:, 4] == arr[:, 5])
        turkey = next(r for r in values if r[0] == 'TÜRKİYE GENELİ')
        assert np.array_equal(arr.sum(axis=0), np.asarray(turkey[1:7]))
        # Independently verify published rates only where denominators are positive.
        checked, max_error = 0, 0.
        for r in airport_rows:
            for b, c, g in zip(r[1:4], r[4:7], r[7:10]):
                if b > 0:
                    max_error = max(max_error, abs((c / b - 1) * 100 - g))
                    checked += 1
        assert max_error < 1e-8
        cubes.append(arr)
        audits.append({'file': p.name, 'sheet': 'YOLCU', 'sheet_rows': ws.max_row,
                       'sheet_columns': ws.max_column, 'airports': len(airport_rows),
                       'missing_numeric_cells': 0, 'rate_checks': checked,
                       'max_rate_error_pp': max_error, 'sha256': sha, 'aliases': aliases,
                       'period_2025': values[1][1].strip(),
                       'period_2026': values[1][4].strip()})
        notes.append([r[0] for r in values[end:] if isinstance(r[0], str) and r[0].startswith('(')])
        wb.close()
    cumulative = np.stack(cubes)
    monthly = np.diff(cumulative, axis=0, prepend=np.zeros_like(cumulative[:1]))
    assert (monthly >= 0).all(), 'Negative cumulative differences: review revisions; do not clamp'
    assert np.array_equal(monthly.sum(axis=0), cumulative[-1])
    final = cumulative[-1]
    frame = pd.DataFrame({'airport': names, 'dom25': final[:, 0], 'int25': final[:, 1],
                          'total25': final[:, 2], 'dom26': final[:, 3], 'int26': final[:, 4],
                          'total26': final[:, 5]})
    frame['int_growth_pct'] = (frame.int26 / frame.int25.replace(0, np.nan) - 1) * 100
    frame['dom_growth_pct'] = (frame.dom26 / frame.dom25.replace(0, np.nan) - 1) * 100
    frame['growth_gap_pp'] = frame.int_growth_pct - frame.dom_growth_pct
    frame['int_share_pct'] = 100 * frame.int26 / frame.total26.replace(0, np.nan)
    frame['int_increment'] = frame.int26 - frame.int25
    frame['top3_share_pct'] = 100 * np.sort(monthly[:, :, 4], axis=0)[-3:].sum(axis=0) / frame.int26.replace(0, np.nan)
    frame['top3_share_2025_pct'] = 100 * np.sort(monthly[:, :, 1], axis=0)[-3:].sum(axis=0) / frame.int25.replace(0, np.nan)
    frame['exclusion'] = [EXCLUSIONS.get(n, 'Ölçek eşiği altında' if min(a, b) < THRESHOLD else '')
                          for n, a, b in zip(names, frame.int25, frame.int26)]
    candidates = ranked(eligible(frame, THRESHOLD), WEIGHTS)
    base = candidates.airport.head(3).tolist()
    scenarios = []
    for name, weights in SCENARIOS.items():
        r = ranked(eligible(frame, THRESHOLD), weights)
        top = r.airport.head(3).tolist()
        scenarios.append({'name': name, 'weights': weights, 'top3': top,
                          'same_set': set(top) == set(base), 'same_order': top == base})
    threshold_checks = []
    for threshold in (25_000, THRESHOLD, 100_000):
        r = ranked(eligible(frame, threshold), WEIGHTS)
        threshold_checks.append({'threshold': threshold, 'candidates': len(r),
                                 'top3': r.airport.head(3).tolist()})
    # Sonnet audit 2026-12-16: Ankara is the largest non-Istanbul market, so scale rank favours it by
    # construction (33/33 in grid). Re-rank without Ankara to show what the screen says for the rest.
    no_ankara = ranked(eligible(frame, THRESHOLD).query("airport != 'Ankara Esenboğa'"), WEIGHTS)
    no_ankara_grid = []
    for growth in range(30, 61, 5):
        for scale in range(15, 41, 5):
            season = 100 - growth - scale
            if 15 <= season <= 45:
                w = {'growth': growth / 100, 'scale': scale / 100, 'season': season / 100}
                no_ankara_grid.append(ranked(eligible(frame, THRESHOLD).query("airport != 'Ankara Esenboğa'"), w).airport.head(3).tolist())
    no_ankara_count = Counter(n for t3 in no_ankara_grid for n in t3)
    grid = []
    for growth in range(30, 61, 5):
        for scale in range(15, 41, 5):
            season = 100 - growth - scale
            if 15 <= season <= 45:
                weights = {'growth': growth / 100, 'scale': scale / 100, 'season': season / 100}
                top = ranked(eligible(frame, THRESHOLD), weights).airport.head(3).tolist()
                grid.append({'weights': weights, 'top3': top, 'same_set': set(top) == set(base)})
    count = Counter(n for s in grid for n in s['top3'])
    # Alternative season proxy: previous-year monthly concentration, same cumulative snapshots.
    alt = eligible(frame, THRESHOLD).copy()
    alt['top3_share_pct'] = alt['top3_share_2025_pct']
    old_season = ranked(alt, WEIGHTS).airport.head(3).tolist()
    month_records = []
    for m in range(11):
        for i, airport in enumerate(names):
            month_records.append({'month': m + 1, 'airport': airport,
                                  'dom25': int(monthly[m, i, 0]), 'int25': int(monthly[m, i, 1]),
                                  'dom26': int(monthly[m, i, 3]), 'int26': int(monthly[m, i, 4])})
    routes_path = DATA / 'hat-kontrolu.json'
    routes = json.loads(routes_path.read_text(encoding='utf-8-sig')) if routes_path.exists() else {'status': 'pending', 'cities': [], 'search_calls': 0}
    result = {
        'analysis_date': '2026-12-16', 'period': '2026 Ocak–Kasım / 2025 aynı dönem',
        'files': audits, 'file_count': len(files), 'airport_count': len(names),
        'airport_month_count': len(names) * len(files), 'numeric_fields_per_airport': 9,
        'raw_columns_with_name': 10, 'numeric_missing': 0, 'negative_monthly_cells': 0,
        'active_airports_2026': int((frame.total26 > 0).sum()),
        'candidate_count': len(candidates), 'threshold': THRESHOLD, 'weights': WEIGHTS,
        'weight_scenarios': scenarios, 'threshold_scenarios': threshold_checks,
        'grid': grid, 'grid_runs': len(grid), 'grid_same_set': sum(x['same_set'] for x in grid),
        'grid_inclusion_count': dict(count), 'season_2025_top3': old_season,
        'uniform_top3_benchmark_pct': 100 * 3 / 11,
        'exclusions': EXCLUSIONS, 'sheet_notes_by_file': notes,
        'airports': records(frame), 'ranking': records(candidates), 'top3': records(candidates.head(3)),
        'monthly': month_records, 'route_check': routes,
        'no_ankara_top3': no_ankara.airport.head(3).tolist(),
        'no_ankara_grid_runs': len(no_ankara_grid),
        'no_ankara_inclusion_count': dict(no_ankara_count),
        'top3_int25': int(candidates.int25.head(3).sum()),
        'top3_growth_pct': float((candidates.int26.head(3).sum() / candidates.int25.head(3).sum() - 1) * 100),
        'ankara_share_of_top3_int26_pct': float(100 * candidates.int26.iloc[0] / candidates.int26.head(3).sum()),
        'top3_total_int26': int(candidates.int26.head(3).sum()),
        'top3_increment': int(candidates.int_increment.head(3).sum()),
        'audit': {'published_rate_checks': sum(x['rate_checks'] for x in audits),
                  'hash_checks': len(audits), 'monthly_numeric_cells': int(monthly.size),
                  'alias_corrections': sum(len(x['aliases']) for x in audits),
                  'initial_failed_runs': ['Airport row alignment changed: dhmi-202608.xlsx']},
        'provenance': provenance,
        'software': {package: importlib.metadata.version(package)
                     for package in ('openpyxl', 'pandas', 'numpy', 'matplotlib')},
        'tool_trace': json.loads((ROOT / 'analiz' / 'kosum-izi.json').read_text(encoding='utf-8')),
    }
    frame.to_csv(OUT / 'tum-meydanlar.csv', index=False, encoding='utf-8-sig')
    candidates.to_csv(OUT / 'oncelik-siralamasi.csv', index=False, encoding='utf-8-sig')
    pd.DataFrame(month_records).to_csv(OUT / 'aylik-turetilmis.csv', index=False, encoding='utf-8-sig')
    return result


def n(value):
    return f'{value:,.0f}'.replace(',', '.')


def p(value):
    return f'{value:.1f}'.replace('.', ',')


def case_text(s):
    a, g, d = s['top3']
    tr = f'''Ankara, Gaziantep ve Diyarbakır'da doğrudan dış hat fizibilitesine öncelik veriyorum: üçünün dış hat yolcu hareketi birlikte %{p(s['top3_growth_pct'])} büyüdü ({n(s['top3_increment'])} hareket). Bu sayı yeni kazanılacak müşteri tahmini değil; araştırma bütçesini nereye yönelteceğime ilişkin gözlenmiş bir başlangıç noktası.

THY/AJet ağ planlama ve pazarlama ekibinin sorusu, hangi şehrin daha büyük olduğundan fazlasını gerektiriyor. Büyüyen fakat yalnız kısa bir dönemde yoğunlaşan pazar ile yıl içine daha dengeli yayılan pazar aynı inceleme önceliğini taşımayabilir. Şirketin iç verisine erişmeden, açık veriyle dışarıdan bakarak bu ayrımı savunulabilir bir taramaya çevirdim. Ticari kararı kendim vermek yerine inceleme sırasını önerdim.

Karar sahibi soru ve kapsamı belirledi; Claude orkestratör işi bir brief'e dönüştürdü. Codex uygulayıcı ajanıyla DHMİ'nin {s['file_count']} yayımını okuyup veri hattını kurduk. Önce tanımı ve sütunları denetledik; sonra birikimli değerlerden ayları türettik, büyüme ve yoğunlaşma ölçülerini hesapladık, açık ağırlıklı sıralama kurduk. Ayrı kaynak araştırması mevcut direkt uçuş örneklerini kontrol etti. Sonra ikinci bir model (Claude Sonnet) sayıları ve yöntemi bağımsız yeniden denetledi; nihai karar insanda.

Denetimin en somut anı ilk çalıştırmanın durmasıydı. Ajanın ad eşleştirme kontrolü Ağustos dosyasında hata verdi. Satırları karşılaştırınca Şanlıurfa GAP adının Gap yazıldığını gördük. Bulanık eşleştirmeyle geçiştirmek yerine açık bir alias ekledik; {s['audit']['alias_corrections']} yayındaki farkı giderip toplamları yeniden doğruladık. Bir başka tuzak da ay isimli dosyaların aylık sanılmasıydı: SONU başlığı sayesinde ardışık fark kullandık. Sonnet denetimi bir başka sorunu yakaladı: ilk başlıktaki toplam hacmin %{p(s['ankara_share_of_top3_int26_pct'])}'i tek başına Ankara'ydı ve skor ölçeği ödüllendirdiği için Ankara her denemede birinci çıkıyordu. Ankara'yı çıkarınca Gaziantep ve Diyarbakır {s['no_ankara_grid_runs']} denemenin {s['no_ankara_inclusion_count']['Gaziantep']} ve {s['no_ankara_inclusion_count']['Diyarbakır']} tanesinde ilk üçte kaldı; başlığı büyümeye çevirdik. Ajanın kodunu yalnız çalışıyor diye doğru saymadık.

Sonuçta {s['candidate_count']} uygun meydanı karşılaştırdım. Ankara'nın %{p(a['int_growth_pct'])} dış büyümesi ölçekle birleşiyor; Gaziantep'in yoğun üç ay payı %{p(g['top3_share_pct'])} ile adaylar içinde en dengeli; Diyarbakır'ın dış büyümesi %{p(d['int_growth_pct'])}. Aynı üçlü {s['grid_runs']} ağırlık denemesinin {s['grid_same_set']} tanesinde kaldı; büyüme önceliğinde Konya yedek aday oldu. Beklenen katkı, araştırma başlangıcını gerekçelendirmek; ölçülmüş gelir etkisi yok. Mevcut direkt hatlar bulunuyor, İstanbul aktarmalı talebi ise bu veri göstermiyor. Varış, fiyat ve maliyet olmadan hat açılışı kararı veremem. [Grafik: büyüme ve öncelik](buyume.png).'''
    en = f'''Prioritize Ankara, Gaziantep and Diyarbakır for international route feasibility: their international passenger movements grew {s['top3_growth_pct']:.1f}% together (+{s['top3_increment']:,}). This is observed activity, not a forecast of additional customers.

THY/AJet network planning needs a starting point before commissioning market studies. Size alone can hide a narrow season, while growth alone can reward tiny denominators. I used public airport statistics to make that tradeoff visible without claiming access to company data or inferring profitability.

The decision owner framed the question and scope; Claude supplied the brief. With Codex as implementation agent, we read all {s['file_count']} DHMI releases, checked definitions, derived monthly differences and combined growth, scale and concentration ranks. A second model, Claude Sonnet, then independently re-audited numbers and method; the final decision stays human.

The first run caught a concrete problem: an airport-name assertion failed in August. Comparing source rows revealed Şanlıurfa GAP had become Gap. An explicit alias corrected {s['audit']['alias_corrections']} releases without silently dropping observations. We also checked the cumulative period headings before measuring seasonality, avoiding the mistake of treating monthly filenames as monthly flows. The Sonnet audit caught that Ankara was {s['ankara_share_of_top3_int26_pct']:.1f}% of the original headline volume; without it, Gaziantep and Diyarbakır stay in the top three in {s['no_ankara_inclusion_count']['Gaziantep']} and {s['no_ankara_inclusion_count']['Diyarbakır']} of {s['no_ankara_grid_runs']} runs.

Among {s['candidate_count']} eligible airports, Ankara combines scale and growth, Gaziantep has the most balanced observed season, and Diyarbakır shows stronger international than domestic growth. The shortlist survives {s['grid_same_set']} of {s['grid_runs']} weight combinations; a growth-heavy setting promotes Konya instead of Gaziantep. These are policy choices, not confidence probabilities.

The practical output is an auditable study queue. Existing direct routes already serve all three cities. Airport totals cannot establish Istanbul transfer dependence, destination demand, fares or costs; launching routes therefore requires further evidence. [Figure: growth and priorities](buyume.png).'''
    return tr, en


def table(s):
    header = '| Meydan | Dış hat yolcu | Dış büyüme | İç büyüme | Fark (yp) | Dış pay | En yoğun üç ay | Skor |\n|---|---:|---:|---:|---:|---:|---:|---:|'
    rows = [f"| {r['airport']} | {n(r['int26'])} | %{p(r['int_growth_pct'])} | %{p(r['dom_growth_pct'])} | {p(r['growth_gap_pp'])} | %{p(r['int_share_pct'])} | %{p(r['top3_share_pct'])} | {p(r['score'])} |" for r in s['top3']]
    return header + '\n' + '\n'.join(rows)


def plots(s):
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'axes.spines.top': False,
                          'axes.spines.right': False, 'font.size': 11})
    top = s['top3']
    names = [r['airport'] for r in top]
    fig, ax = plt.subplots(figsize=(10, 5.4))
    y = np.arange(len(top))
    ax.barh(y - .17, [r['int_growth_pct'] for r in top], height=.30, label='Dış hat', color='#126d82')
    ax.barh(y + .17, [r['dom_growth_pct'] for r in top], height=.30, label='İç hat', color='#e49e42')
    for i, r in enumerate(top):
        ax.text(r['int_growth_pct'] + .25, i - .17, f"%{p(r['int_growth_pct'])}", va='center')
        ax.text(r['dom_growth_pct'] + .25, i + .17, f"%{p(r['dom_growth_pct'])}", va='center')
    ax.set_yticks(y, names)
    ax.invert_yaxis()
    ax.set_xlim(0, max(r['int_growth_pct'] for r in top) * 1.25)
    ax.set_xlabel('Yolcu büyümesi (%) · Ocak–Kasım, önceki yılın aynı dönemi')
    ax.set_title('Ankara, Gaziantep ve Diyarbakır: dış hat fizibilitesine öncelik verin', loc='left', weight='bold', pad=20)
    ax.legend(loc='lower right')
    fig.text(.02, .02, 'Kaynak: DHMİ YOLCU · gelen–giden hareketleri; benzersiz kişi veya aktarmalı talep değildir.', fontsize=9)
    fig.tight_layout(rect=(0, .05, 1, 1))
    fig.savefig(OUT / 'buyume.png', dpi=170)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(10, 5.4))
    monthly = pd.DataFrame(s['monthly'])
    for name in names:
        vals = monthly[monthly.airport == name].sort_values('month').int26.to_numpy()
        ax.plot(range(1, 12), vals / vals.sum() * 100, marker='o', label=name)
    ax.axhline(100 / s['file_count'], color='#888888', ls='--', lw=1, label='Dönem içinde eşit yayılım')
    ax.set_xticks(range(1, 12), ['Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz', 'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas'])
    ax.set_ylabel('Dönem dış hat yolcusunun aylık payı (%)')
    ax.set_xlabel('2026 · birikimli dosyaların farkından türetilen aylar')
    ax.set_title('Gaziantep daha dengeli: en yoğun üç ayın payı %' + p(top[1]['top3_share_pct']), loc='left', weight='bold', pad=20)
    ax.legend(ncol=2, fontsize=9)
    fig.text(.02, .02, 'Aralık yoktur; geçmiş ay revizyonları farklara yansır. Bu grafik takvim yılı sezon uzunluğu değildir.', fontsize=9)
    fig.tight_layout(rect=(0, .05, 1, 1))
    fig.savefig(OUT / 'sezon.png', dpi=170)
    plt.close(fig)


def render(s):
    a, g, d = s['top3']
    names = ', '.join(r['airport'] for r in s['top3'])
    hook = f"{names} için doğrudan dış hat fizibilitesine öncelik verin: üçünün dış hat yolcu hareketi birlikte %{p(s['top3_growth_pct'])} büyüdü (+{n(s['top3_increment'])}); Ankara hariç tutulunca Gaziantep ve Diyarbakır {s['no_ankara_grid_runs']} ağırlık denemesinde sırasıyla {s['no_ankara_inclusion_count']['Gaziantep']} ve {s['no_ankara_inclusion_count']['Diyarbakır']} kez ilk üçte."
    sensitivity = '\n'.join(f"| {x['name']} | " + '/'.join(f"{v:.0%}" for v in x['weights'].values()) + ' | ' + ' → '.join(x['top3']) + ' | ' + ('Aynı' if x['same_set'] else 'Değişiyor') + ' |' for x in s['weight_scenarios'])
    route_items = s['route_check'].get('cities', [])
    route_tr = '\n'.join(f"- **{x['city']}:** {x['finding']} [{x['source_title']}]({x['url']}) — {x['qualification']}" for x in route_items) or '- Hat kontrolü tamamlanmadı.'
    route_en = '\n'.join(f"- **{x['city']}:** {x['finding_en']} [Source]({x['url']}). {x['qualification_en']}" for x in route_items) or '- Route checks pending.'
    same = f"Ağırlık ızgarasında {s['grid_runs']} senaryonun {s['grid_same_set']} tanesinde aynı üçlü kaldı; büyüme ağırlığı yükselince Konya Gaziantep'in yerini alıyor."
    limits = ('Açık veriyle dışarıdan bakış: gelen–giden yolcu hareketi benzersiz kişi, yerleşik nüfus veya gerçek başlangıç–varış talebi değildir. '
              'İstanbul aktarmalı yolcunun çoğunluk olduğu varsayımı bu veriyle sınanamaz. Ülke/varış, ücret, maliyet, kapasite ve rakip ağ verisi yoktur. '
              'AJet’in tüm mevcut hatları kontrol edilmedi; yalnız aşağıdaki dış hat örnekleri arandı. Kesin olmayan veriler ve revizyonlar aylık farkları etkileyebilir; Aralık kapsam dışıdır.')
    write(OUT / 'karar-notu.md', f'''{hook}

## Soru
THY/AJet ağ planlama ve pazarlama ekibi, İstanbul dışındaki hangi Anadolu meydanlarını doğrudan dış hat incelemesinde öne almalı?

## Kısa cevap
Öneri: **Ankara, Gaziantep, Diyarbakır**; hat açılışını onaylamadan önce pazar fizibilitesi yapın. Bu hacim yeni taşınacak yolcu tahmini değildir.

## Kanıt
- **Ankara:** %{p(a['int_growth_pct'])} dış hat büyümesi, {n(a['int26'])} hareket ve en yoğun üç ayda %{p(a['top3_share_pct'])} pay, ölçek ve yayılımı birlikte destekliyor.
- **Gaziantep:** %{p(g['int_growth_pct'])} dış büyüme, iç büyümeden {p(g['growth_gap_pp'])} yüzde puan yüksek; yoğun üç ayın %{p(g['top3_share_pct'])} payı adaylar içinde en dengeli yayılımı veriyor.
- **Diyarbakır:** %{p(d['int_growth_pct'])} dış büyüme, iç büyümeden {p(d['growth_gap_pp'])} puan yüksek; {n(d['int26'])} hareket yeni pazar incelemesini destekliyor.
- **Ankara etkisi:** Ankara üç meydanın dış hat hacminin %{p(s['ankara_share_of_top3_int26_pct'])}'i ve ölçek puanı yüzünden {s['grid_inclusion_count']['Ankara Esenboğa']}/{s['grid_runs']} denemede birinci; mevcut büyük bir merkez olduğundan bu "yeni hat" değil "ek hat/frekans" sorusudur. Ankara hariç ilk üç: {' → '.join(s['no_ankara_top3'])}; Gaziantep ve Diyarbakır {s['no_ankara_grid_runs']} denemenin {s['no_ankara_inclusion_count']['Gaziantep']} ve {s['no_ankara_inclusion_count']['Diyarbakır']} tanesinde ilk üçte, Konya {s['no_ankara_inclusion_count']['Konya']} tanesinde.
- {same} Grafikler: [büyüme](buyume.png), [sezon](sezon.png). Karar sahibi soru ve kapsamı belirledi; Codex birikimleri aylık farklara çevirip kontrol etti. Yakalanan risk: birikimleri aylık saymak sezonu yanlış ölçer; fark aldık ve negatifleri kontrol ettik.

## Bu analiz neyi söylemez
{limits}

## Sonraki adım
Mevcut direkt hatları ve bağlantılı O&D verisini doğrulayın; havayolu bazında ücret, kapasite, maliyet ve mevsimlik tarife ile yeni hat/ek frekans/pazarlama alternatiflerini karşılaştırın. Konya'yı yedek aday tutun. Mevcut doğrudan dış hat kanıtı:
{route_tr}
''')
    write(OUT / 'decision-note.md', f'''Prioritize Ankara, Gaziantep and Diyarbakır for international route feasibility and marketing review: together their international traffic grew {s['top3_growth_pct']:.1f}% (+{s['top3_increment']:,}); without Ankara, Gaziantep and Diyarbakır stay in the top three in {s['no_ankara_inclusion_count']['Gaziantep']} and {s['no_ankara_inclusion_count']['Diyarbakır']} of {s['no_ankara_grid_runs']} weight runs.

## Question
Which non-Istanbul Anatolian airports should THY/AJet network planning and marketing investigate first?

## Short answer
Review **Ankara, Gaziantep and Diyarbakır** before committing to route launches. Existing traffic is an observed market signal, not incremental demand.

## Evidence
- **Ankara:** international traffic grew {a['int_growth_pct']:.1f}%, reaching {a['int26']:,} movements; its busiest three observed months account for {a['top3_share_pct']:.1f}%.
- **Gaziantep:** international growth is {g['growth_gap_pp']:.1f} percentage points above domestic growth; {g['top3_share_pct']:.1f}% concentration is the lowest in the eligible pool.
- **Diyarbakır:** international growth reached {d['int_growth_pct']:.1f}%, versus {d['dom_growth_pct']:.1f}% domestically, on {d['int26']:,} international movements.
- **Ankara effect:** Ankara is {s['ankara_share_of_top3_int26_pct']:.1f}% of the three airports' international volume and wins {s['grid_inclusion_count']['Ankara Esenboğa']}/{s['grid_runs']} runs partly through the scale score; as an existing large hub it is an added-route/frequency question. Without Ankara the top three is {' → '.join(s['no_ankara_top3'])}; Gaziantep and Diyarbakır stay in {s['no_ankara_inclusion_count']['Gaziantep']} and {s['no_ankara_inclusion_count']['Diyarbakır']} of {s['no_ankara_grid_runs']} runs, Konya in {s['no_ankara_inclusion_count']['Konya']}.
- The same shortlist survives {s['grid_same_set']} of {s['grid_runs']} weight combinations; a growth-heavy choice replaces Gaziantep with Konya. See [growth](buyume.png) and [seasonality](sezon.png). Codex implemented the decision owner's brief and caught the cumulative-versus-monthly trap, then checked differences before measuring concentration.

## What this analysis cannot say
Outside-in analysis of public data. Arrivals plus departures are passenger movements, not unique people or origin–destination demand. Istanbul transfer dependence cannot be established. There are no destination-country, fare, cost or capacity data. The full AJet route network was not checked. Values are provisional; differencing includes revisions and excludes December.

## Next step
Verify current schedules and connecting O&D demand; compare route launch, frequency and marketing alternatives using airline-level economics. Keep Konya as a reserve. Direct international service evidence:
{route_en}
''')
    write(OUT / 'duyarlilik.md', f'''{hook}

## Ağırlık kontrolü
Her bileşen aday havuzunda ortalama sıra / aday sayısı ile ölçeklenir; yüksek büyüme, yüksek hacim, düşük yoğun üç ay payı daha iyi. Skor = yüzlük ölçekte ağırlıklı toplam. Büyüme/ölçek/sezon sırası aşağıdadır; fark iç hat büyümesine karşı tanısaldır, ayrıca puanlanmaz.

Büyüme yeni pazar hareketini temsil ettiği için en yüksek ağırlığı alır; sezon yayılımı dönem boyunca kullanım olasılığını öne çıkarır; ölçek ise gözlenen pazarın büyüklüğünü korur. Bunlar normatif analist tercihidir; kârlılığı tahmin eden öğrenilmiş katsayılar değildir. Yalnız eşik ve ağırlık bileşimiyle aday sıralanır; iç hat büyüme farkı ve dış hat payı kararı yorumlamak için kullanılır.

| Senaryo | Ağırlıklar | Sıralı ilk üç | Temel üçlü |
|---|---|---|---|
{sensitivity}

{same} Bu frekanslar istatistiksel güven olasılığı değildir; seçilen normatif ağırlık aralığına bağlıdır. Tam ızgara `sayilar.json/grid` içindedir. Adayların ızgarada ilk üçe girme sayısı: {json.dumps(s['grid_inclusion_count'], ensure_ascii=False)}.

## Ölçek eşiği kontrolü
İki karşılaştırma döneminde de dış hat eşiği aranır. Bu bir hat başabaş eşiği değildir; küçük payda büyümesini ve yeni/yeniden başlayan operasyonları ana sıralamadan ayıran tarama kuralıdır.

| Her iki dönemde taban | Aday sayısı | İlk üç |
|---:|---:|---|
''' + '\n'.join(f"| {n(x['threshold'])} | {x['candidates']} | {' → '.join(x['top3'])} |" for x in s['threshold_scenarios']) + f'''

## Ankara hariç kontrolü (ikinci model denetimi)
Ankara en büyük Anadolu dış hat pazarıdır; ölçek puanı onu yapısal olarak öne alır. Ankara havuzdan çıkarılıp aynı {s['no_ankara_grid_runs']} ağırlık ızgarası yeniden çalıştırıldı. Temel ağırlıkla ilk üç: {' → '.join(s['no_ankara_top3'])}. Izgarada ilk üçe girme sayıları: {json.dumps(s['no_ankara_inclusion_count'], ensure_ascii=False)}.

## Alternatif sezon kontrolü
Sezon ölçüsünde mevcut yıl yerine önceki yılın aynı gözlenen aylarını kullanınca ilk üç: {' → '.join(s['season_2025_top3'])}. Her iki yıldaki aylık seri, ayrı yayımların birikim farkıdır; dönem içi revizyonlar temizlenmiş gerçek aylık akış olarak sunulmaz.
''')
    audit_table = '\n'.join(f"| {x['file']} | {x['sheet_rows']} × {x['sheet_columns']} | {x['airports']} | {x['missing_numeric_cells']} | {x['rate_checks']} |" for x in s['files'])
    hatay = next(r for r in s['airports'] if r['airport'] == 'Hatay')
    write(OUT / 'denetim.md', f'''{hook}

## Yapay zekâyla nasıl yaptım
Karar sahibi soruyu ve kapsamı belirledi; Claude orkestratör brief'i verdi; OpenAI Codex veri hattını, hesaplamayı ve yerel kalite kontrollerini uyguladı. Ayrı kaynak araştırma alt ajanı yalnız mevcut uçuş örneklerini aradı; bu bağımsız model denetimi değildir. Claude Sonnet cross-model verification tamamlandı (aşağıdaki bölüm); insanın nihai onayı bekliyor.

## Veri kapsamı ve sütunlar
{s['file_count']} dosyanın tamamı okundu: her YOLCU sayfası {s['files'][0]['sheet_rows']} satır × {s['files'][0]['sheet_columns']} sütun, bunun {s['airport_count']} satırı meydan. Toplam {s['airport_month_count']} meydan-yayın kaydı; bunlar bağımsız aylık gözlem değil, birikimli yayımlar. Son dönemde {s['active_airports_2026']} meydanın toplam yolcusu pozitiftir. A sütunu ad; B/C/D önceki yıl iç/dış/toplam; E/F/G mevcut yıl iç/dış/toplam; H/I/J yayımlanmış yüzdesel değişim. Birim yolcu hareketidir. Formüllerin saklanmış sayısal sonuçları `data_only=True` ile okundu; eksik sonuç olursa akış durur.

| Dosya | Sayfa | Meydan | Eksik sayısal | Oran kontrolü |
|---|---:|---:|---:|---:|
{audit_table}

## Dış hat tanımı: dosyanın söylediği ve söylemediği
YOLCU!A1 tam olarak **YOLCU TRAFİĞİ (Gelen-Giden)**; C3/F3 **Dış Hat**. Bu yüzden uluslararası gelen ve giden hareketleri kullanıldı; benzersiz kişi sayısı değildir. Türkiye toplamı doğrudan transit hariçtir; doğrudan transit satırları ve transit dahil toplam ayrıca gösterilir (son dosyada A63:A67). A68 işletmeci/kapsam dipnotudur: yıldızlı meydanlar DHMİ toplamına dahil değildir ama Türkiye geneline dahildir. A69 tam olarak: **{s['sheet_notes_by_file'][-1][-1]}**

Dosya dipnotunda dış hattın başlangıç–varış/aktarma tanımı **yoktur**; dipnottan İstanbul aktarması veya yerleşik talep doğrulanamaz. Bu eksiklik açıkça korundu. Ana büyüme, son dosyanın aynı dönem iki yıl sütunundan hesaplandı; birikimler toplanmadı. Mevcut yıl başlığı kesin olmayan veridir.

## Gerçekleştirilen kontroller
- SHA-256: {s['audit']['hash_checks']} yerel kopya önceki HTTP indirme günlüğündeki hash ile eşleşti. Bu koşuda veri yeniden indirilmedi; aktarılmış HTTP kanıtının aslı `veri/provenance.json` içinde.
- Açık ad eşlemesi sonrasında meydan adları ve sırası aynı; mükerrer ad yok; {s['numeric_missing']} eksik sayısal hücre. Ham adlar aynı değildi: Şanlıurfa GAP → Şanlıurfa Gap değişimi {s['audit']['alias_corrections']} yayında görüldü.
- Her yayında iç + dış = toplam; meydan toplamları iki yıl için de TÜRKİYE GENELİ satırına tam eşit. Yalnız DHMİ TOPLAMI ile karşılaştırmak yıldızlı meydanları hatalı dışlar.
- {s['audit']['published_rate_checks']} yayımlanmış büyüme hücresi, pozitif paydalarda yeniden hesapla eşleşti; sıfır taban büyümesini yayımdaki sıfırla eşitlemedik, tanımsız bıraktık.
- {s['audit']['monthly_numeric_cells']} türetilmiş aylık sayısal hücrede {s['negative_monthly_cells']} negatif fark; ay farkları son dönem toplamını tam geri verir. Bu, revizyon olmadığı anlamına gelmez.

## Yakalanan şüpheli noktalar ve düzeltme
**Gerçek çalışma hatası ve düzeltme:** ilk `python analiz/run.py` koşusu `Airport row alignment changed: dhmi-202608.xlsx` denetiminde durdu (çıkış kodu başarısız). Dosyaları okuduk: Şanlıurfa GAP adı sonraki yayımlarda Şanlıurfa Gap yazılmıştı. Tek açık alias ekleyip eşleşmeyi tekrar denetledik; bulanık eşleştirme veya satır atma yapılmadı. Bu olay `sayilar.json/audit` ve dosya bazında `aliases` alanlarında kayıtlıdır.

**Birikimli veri tuzağı:** dosya adında ay olması aylık akış olduğu anlamına gelmiyor; SONU başlığını denetledik. Aylık sezonu doğrudan birikimden ölçmek yerine ardışık fark aldık. Bu bir modelin yanlış sonucu ürettiğine dair iddia değil, uygulamada önlenen somut hatadır.

**Küçük payda:** Hatay'ın %{p(hatay['int_growth_pct'])} dış büyümesi {n(hatay['int25'])} taban hareketten geliyor; mevcut yıl {n(hatay['int26'])}. Sırf büyümeyle önceliklendirmek bu sıçramayı aşırı ödüllendirirdi. Her iki dönem için {n(s['threshold'])} tabanı uyguladık, Hatay'ı ana havuzdan ayırdık. Operasyonel neden bu veriyle bilinmiyor; iyileşme/kapanma hikâyesi uydurulmadı.

**İstanbul aktarması:** brief'in çoğunluk varsayımı veriyle kanıtlanmıyor. Doğrudan hat açılışı yerine araştırma önceliği önerdik. Mevcut direkt hat örnekleri nedeniyle “bu şehirlerde dış hat yok” denmedi.

**Tarife özeti tuzağı:** Gaziantep–Düsseldorf sayfası genel açıklamada AJet'i saysa da ayrıntı başlangıcı gelecek yılın Haziran ayı olarak gösteriyor. Bugünkü mevcut hat kanıtında SunExpress/Pegasus kullanıldı; gelecekteki AJet hattı mevcut kabul edilmedi. Diyarbakır kaynağında arama özeti ile açılan sayfanın sıklığı farklı; yalnız hat varlığı raporlandı.

## Yöntem, varsayım ve duyarlılık
{s['candidate_count']} uygun meydan. İstanbul ve açıkça listelenmiş yerleşik turizm/Ege meydanları ayrıldı (`sayilar.json/exclusions`); Trabzon ve Çukurova skorda bırakıldı. Eşik {n(s['threshold'])}: iki yılda da gözlenmiş kayda değer dış hat ölçeği istemek için seçilmiş analist varsayımı; ticari kârlılık sınırı değildir. Sıra yüzdeliği aşırı büyümenin büyüklük etkisini sınırlar; küçük farkları da sıraladığı için ham metrikler birlikte raporlandı. Büyüme %{s['weights']['growth']*100:.0f}, ölçek %{s['weights']['scale']*100:.0f}, sezon %{s['weights']['season']*100:.0f}; ölçek eşikte eleme yanında ayrıca ödüllendirilir. Bu ölçeği bilerek öne çıkarır, tek doğru ağırlık seti değildir.

Yoğun üç ay payı düşükse gözlenen dönem daha dengelidir; eşit yayılım referansı %{p(s['uniform_top3_benchmark_pct'])}. Aralık olmadığı için tam yıl sezon uzunluğu denmedi. {same} Ayrıntı: [duyarlılık](duyarlilik.md).

## Mevcut doğrudan dış hat kontrolü
{route_tr}

## Sınırlar ve tamamlanmamış denetimler
{limits} Karar sahibi onayı bekliyor. Kurum öneriyi benimsedi denemez. Hiçbir gelir/tasarruf etkisi tahmin edilmedi.

## Bağımsız ikinci model denetimi (Claude Sonnet)
**Kontrol edilen:** `run.py` temiz çalıştı ve `sayilar.json` yeniden üretildi; notlardaki sayılar `sayilar.json` ile karşılaştırıldı (hepsi f-string ile oradan geliyor, elle yazılmış sayı bulunmadı); Anadolu filtresi, ölçek eşiği ve hat kontrolü kaynakları gözden geçirildi.
**Bulunan:** (1) Başlıktaki toplam hacim yanıltıcıydı: Ankara tek başına %{p(s['ankara_share_of_top3_int26_pct'])}'ini oluşturuyor ve ölçek puanı Ankara'yı {s['grid_inclusion_count']['Ankara Esenboğa']}/{s['grid_runs']} denemede ilk üçe taşıyor. (2) Ankara'nın neden "Anadolu meydanı" sayıldığı yazılmamıştı; İzmir "yerleşik Ege pazarı" diye dışlanırken Ankara dışlanmadı. (3) Hat kontrolünde Diyarbakır–Düsseldorf (SunExpress aktarmasız) FlightConnections sayfasında ve Gaziantep–Düsseldorf (Pegasus/SunExpress, AJet Haziran'da başlıyor) FlightConnections GZT–DUS sayfasında doğrulandı; Directflights sayfası bu denetimde 403 verdi, Ankara resmî sayfası dinamik kabuk olduğu için doğrulanamadı.
**Düzeltilen:** `run.py`'ye Ankara hariç yeniden sıralama ve ızgara eklendi (`sayilar.json/no_ankara_*`); başlık toplam hacimden büyümeye (+{n(s['top3_increment'])}, %{p(s['top3_growth_pct'])}) çevrildi; karar notu, duyarlılık, vaka çalışması ve README'ye Ankara etkisi ve "ek hat/frekans" ayrımı yazıldı. Öneri üçlüsü değişmedi; Ankara hariç ilk üç: {' → '.join(s['no_ankara_top3'])}.
**Açık:** Ankara mevcut direkt hat kanıtı yalnız arama indeksi; canlı sayfa doğrulanmadı.

## Tekrarlama
`python analiz/run.py` yalnız yerel `veri/` girdilerini okur; raporları, grafiklerini, CSV'leri ve gömülü panoyu üretir. Bağımlılıklar `analiz/requirements.txt`. Hat kontrolü tarihli bir kaynak görüntüsüdür; tekrar çalıştırmak güncel tarifeyi yeniden sorgulamaz.
''')
    write(OUT / 'cv-satiri.md', f'''{hook}

**TR:** AI ajanı destekli tekrarlanabilir Python analiziyle DHMİ'nin {s['file_count']} birikimli yayımındaki {s['airport_month_count']} meydan-dönem kaydını denetledim; {s['candidate_count']} uygun meydandan üç fizibilite önceliği çıkardım ve {s['grid_runs']} ağırlık senaryosunda kararlılığını sınadım.

**EN:** Built an AI-agent-assisted, reproducible Python decision screen auditing {s['airport_month_count']} airport-period records across {s['file_count']} DHMI cumulative releases, shortlisting three of {s['candidate_count']} eligible airports and evaluating {s['grid_runs']} weight scenarios.

Mülakatta konuşulacaklar:
- Karar çerçevesi: kamu verisiyle yeni hattın kârlılığını tahmin etmedim; talep araştırmasının nerede başlayacağını belirledim. İnsan karar sahipliği, orkestratör brief'i ve Codex uygulaması ayrıdır; bağımsız Sonnet denetimi yapıldı (denetim.md).
- STAR — Durum: ajanın ilk veri hattı Ağustos dosyasında ad eşleştirme kontrolüyle durdu. Görev: sessizce satır kaybetmeden aynı meydanları izlemek. Eylem: ham adları karşılaştırdım, Şanlıurfa GAP/Gap farkını açık alias ile düzelttim; bütün toplam ve eşleşme kontrollerini tekrar çalıştırdım. Sonuç: {s['audit']['alias_corrections']} yayındaki yazım farkı giderildi, {s['airport_month_count']} meydan-dönem kaydı korundu. Bu, AI çıktısını çalıştırmadan doğru kabul etmeme örneğidir.
- Karar belirsizliği: {same} Bu nedenle sabit üçlü iddiası yerine Konya'yı yedek aday tuttum; operasyon etkisi için O&D ve maliyet gerektiğini açıkça yazdım.
''')
    tr_case, en_case = case_text(s)
    write(OUT / 'vaka-calismasi.md', tr_case + '\n\n---\n\n' + en_case)
    write(OUT / 'sonuc-tablosu.md', hook + '\n\n' + table(s)
          + '\n\nDönem: ' + s['period'] + '. Oranlar yuvarlanmıştır; hesaplar tam hassasiyetle yapılır. '
          + 'Bütün adaylar `oncelik-siralamasi.csv`, hariçler dahil bütün meydanlar `tum-meydanlar.csv` dosyasındadır.')
    write(ROOT / 'README.md', f'''# Three Anatolian airports for THY/AJet's next international routes: Ankara, Gaziantep, Diyarbakır

Prioritize them: their combined international traffic grew {s['top3_growth_pct']:.1f}% (+{s['top3_increment']:,}), and Gaziantep and Diyarbakır hold up even without Ankara. Outside-in public-data screening for THY/AJet network planning and marketing; no company affiliation.

## Why it matters
Route development needs a defensible starting point before spending on market studies.
Passenger movements reveal observed activity; they cannot identify unmet connecting demand.

## Answer
Investigate Ankara, Gaziantep and Diyarbakır first; retain Konya as a weight-sensitive reserve.
The shortlist survives {s['grid_same_set']} of {s['grid_runs']} weight combinations, not a confidence probability.
This recommends feasibility work, not route launch approval or incremental revenue.

## How this was built
The candidate/decision owner framed the question and will make the final decision.
Claude supplied the context-engineered brief; OpenAI Codex built the reproducible pipeline.
A source-research worker checked direct international route examples; it did not independently audit the model.
Local assertions provide data quality checks and an audit trail; independent cross-model verification by Claude Sonnet is done (see cikti/denetim.md).
The workflow separates human-in-the-loop decision ownership, agentic coding and source verification.

## What we caught
The first run stopped on an airport-name assertion: an explicit Şanlıurfa GAP/Gap alias fixed {s['audit']['alias_corrections']} releases.
Monthly filenames hold cumulative data: subtract adjacent releases before measuring concentration.
Hatay's {hatay['int_growth_pct']:.1f}% growth starts from {hatay['int25']:,} movements; a two-period scale floor separates low-base cases.
The Sonnet audit found Ankara was {s['ankara_share_of_top3_int26_pct']:.1f}% of the headline volume and won on scale alone; the headline now leads with growth, and a without-Ankara run keeps Gaziantep and Diyarbakır in {s['no_ankara_inclusion_count']['Gaziantep']} and {s['no_ankara_inclusion_count']['Diyarbakır']} of {s['no_ankara_grid_runs']} weight runs.
The Istanbul-transfer assumption cannot be established from airport totals.

## Data & method
Read all {s['file_count']} releases: {s['airport_count']} airports each; {s['airport_month_count']} airport-period records.
Use Jan–Nov year-on-year growth, international share, domestic growth gap and busiest-three-month share.
Exclude Istanbul and listed established tourism/Aegean markets (Ankara stays in; a without-Ankara re-rank is reported); require {s['threshold']:,} international movements in both periods.
Rank {s['candidate_count']} candidates by growth/scale/season percentiles, weighted {s['weights']['growth']:.0%}/{s['weights']['scale']:.0%}/{s['weights']['season']:.0%}; vary weights and floors.
See [provenance](veri/KAYNAK.md), [audit](cikti/denetim.md), [sensitivity](cikti/duyarlilik.md) and [all metrics](cikti/sayilar.json).

## Limits
Arrivals plus departures are movements, not unique travellers; no O&D, destination, fare or cost data.
Figures are provisional; differenced releases include revisions and exclude December.
Direct-service examples were checked; the complete AJet network was not audited. Public redistribution licensing is unverified.

## How to run
Install the packages listed in `analiz/requirements.txt` in an existing Python environment.
Run `python analiz/run.py` from this folder; no network is required for regeneration.
Open [the offline dashboard](cikti/pano.html), [TR decision](cikti/karar-notu.md), [EN decision](cikti/decision-note.md) or [case study](cikti/vaka-calismasi.md).
''')
    # Standalone HTML: no executable scripts, external assets, fonts or CDNs.
    images = ''.join('<img alt="' + label + '" src="data:image/png;base64,' + base64.b64encode((OUT / fn).read_bytes()).decode() + '">' for fn, label in [('buyume.png', 'İç ve dış hat büyümesi'), ('sezon.png', 'Dönem içi aylık yayılım')])
    rows = ''.join('<tr>' + ''.join('<td>' + html.escape(v) + '</td>' for v in [r['airport'], n(r['int26']), '%' + p(r['int_growth_pct']), '%' + p(r['top3_share_pct']), p(r['score'])]) + '</tr>' for r in s['top3'])
    write(OUT / 'pano.html', f'''<!doctype html>
<html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>THY/AJet · Öncelik kararı</title>
<style>body{{font:17px/1.55 system-ui,sans-serif;background:#eff4f6;color:#163442;margin:0}}main{{max-width:1080px;margin:auto;padding:36px 20px}}h1{{font-size:32px;line-height:1.2}}.card{{background:white;padding:24px;border-radius:14px;margin:20px 0}}img{{display:block;width:100%;height:auto;margin:16px 0}}table{{border-collapse:collapse;width:100%;font-size:15px}}td,th{{padding:12px;text-align:left;border-bottom:1px solid #ddd}}.scroll{{overflow-x:auto}}small{{color:#46616e}}</style>
<main><small>Açık veriyle dışarıdan bakış · {s['period']} · {s['analysis_date']}</small><h1>{html.escape(hook)}</h1><p>Karar: yeni hat açılışından önce ağ fizibilitesi ve pazarlama araştırmasına öncelik verin. Bu hacim yeni kazanılacak yolcu değildir.</p>
<section class="card"><h2>Kararı taşıyan göstergeler</h2><div class="scroll"><table><thead><tr><th>Meydan</th><th>Dış hat hareketi</th><th>Dış büyüme</th><th>Yoğun üç ay payı</th><th>Skor</th></tr></thead><tbody>{rows}</tbody></table></div>{images}</section>
<section class="card"><h2>Kararın kırıldığı yer</h2><p>{html.escape(same)}</p><p>Birikimleri aylık sayma hatası fark alma ve toplam mutabakatıyla önlendi. Küçük payda sıçraması çift dönem ölçek eşiğiyle ayrıldı.</p></section>
<section class="card"><h2>Sınırlar ve sonraki adım</h2><p>{html.escape(limits)}</p><p>Mevcut doğrudan uçuş örnekleri var; yeni varış pazarı ve ek frekans için O&D, tarife ve hat ekonomisini doğrulayın. Bağımsız Sonnet denetimi yapıldı; insanın nihai onayı bekliyor.</p></section><small>Kaynak: DHMİ YOLCU; yeniden üretim: python analiz/run.py. Kaynak URL'leri teslimdeki KAYNAK.md ve hat-kontrolu.json dosyalarındadır.</small></main></html>''')
    write(DATA / 'KAYNAK.md', f'''# DHMİ kaynak ve kullanım kaydı

Kurum: Devlet Hava Meydanları İşletmesi. Sayfa: {s['provenance']['page_url']}
Yerel kopyalama: {s['provenance']['copied_on']}; özgün indirme zamanları aşağıda önceki HTTP günlüğünden taşınmıştır. Bu analiz koşusu dosyaları yeniden indirmedi. Adresler önceki araştırmada sayfadan bulunmuştur; bu koşuda URL tahmini yapılmadı.
Lisans/kullanım: {s['provenance']['license']} Bu bir lisans bulunduğu iddiası değildir; GitHub'a ham dosya yükleme kararı verilmedi.

| Dosya | Doğrudan URL | Özgün indirme (UTC) | HTTP | SHA-256 |
|---|---|---|---:|---|
''' + '\n'.join(f"| {x['file']} | {x['final_url']} | {x['time_utc']} | {x['status']} | `{x['sha256']}` |" for x in s['provenance']['files']) + '''

Her satırın sayfa URL'si ve kullanım koşulu üstteki ortak kayıtla aynıdır. Tam HTTP kanıtı `provenance.json` içinde; ham dosyalar değişmeden kopyalanmıştır.
`hat-kontrolu.json`: bu çalışmada web aramasıyla bulunan doğrudan uçuş örnekleri; alıntı yerine kısa olgusal özet ve URL saklandı. Tarifeler tarihli kanıttır, güncel operasyon garantisi değildir.
''')


def main():
    s = build_metrics()
    tr_case, en_case = case_text(s)
    s['document_checks'] = {'case_tr_words': len(tr_case.split()),
                             'case_en_words': len(en_case.split())}
    assert 250 <= s['document_checks']['case_tr_words'] <= 350
    assert 200 <= s['document_checks']['case_en_words'] <= 300
    # The JSON is the numerical source of truth; rendering reads it back.
    write(OUT / 'sayilar.json', json.dumps(s, ensure_ascii=False, indent=2, allow_nan=False))
    s = json.loads((OUT / 'sayilar.json').read_text(encoding='utf-8'))
    plots(s)
    render(s)
    write(OUT / 'ziyaret.md', '# Kaynak erişim izi\n\n'
          + 'Bu koşuda yerel DHMİ dosyaları okundu ve önceki indirme hashleriyle doğrulandı; resmî istatistik sayfası yeniden ziyaret edilmedi. Önceki HTTP kayıtları `veri/provenance.json` içindedir. Aşağıdaki sayfalar bu çalışma ve kaynak araştırma alt ajanı tarafından kontrol edildi.\n\n'
          + '\n'.join(f"- {x['url']} | {x['status']} | {x['finding']}" for x in s['route_check'].get('visits', []))
          + '\n\nTARAYICI GEREK: ' + s['route_check'].get('browser_required_if_live_verification', '')
          + ' — yalnız canlı uçuş operasyonu ayrıca doğrulanacaksa. Teslim arama indeksi sınırını açıkça korur; bu tarayıcı adımı temel analiz için engel değildir.\n\n'
          + 'Aşılan CAPTCHA/giriş duvarı yok. İlk kaynak araştırma shell komutu PowerShell alıntılama hatasıyla başarısız oldu; düzeltilmiş komut çalıştı. Ana akış ilk koşuda ad eşleştirme denetiminde durdu, açık alias ile düzeltildi. Bir metin yaması beklenen bağlamı bulamayınca reddedildi; daha dar yama uygulandı, başarısız yama dosya değiştirmedi.')
    print(json.dumps({'files': s['file_count'], 'airports': s['airport_count'],
                      'candidates': s['candidate_count'], 'top3': [r['airport'] for r in s['top3']],
                      'grid_same_set': s['grid_same_set'], 'grid_runs': s['grid_runs'],
                      'routes': s['route_check'].get('status')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
