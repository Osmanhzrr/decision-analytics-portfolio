"""Verify the extension against the pre-extension snapshot, without a browser."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib
import json
import re
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'cikti'


class Dashboard(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sections = self.cards = self.table_rows = self.images = 0
        self.external = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.sections += tag == 'section'
        self.cards += attrs.get('class') == 'card'
        self.table_rows += tag == 'tr'
        self.images += tag == 'img'
        for key in ('src', 'href'):
            if key in attrs and not attrs[key].startswith(('data:', '#')):
                self.external.append(attrs[key])


before = json.loads((ROOT / 'analiz/ek-katman-oncesi.json').read_text(encoding='utf-8'))
stats = json.loads((OUT / 'sayilar.json').read_text(encoding='utf-8'))
new = {k: v for k, v in stats.items() if k != 'sql_kontrol'}
new['versions'] = {k: v for k, v in new['versions'].items() if k != 'duckdb'}
protected = [ROOT / 'README.md', *sorted((ROOT / 'veri').glob('*'))]
hashes = {str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest() for f in protected if f.is_file()}
image = Image.open(OUT / 'hero.png')
html = (OUT / 'dashboard.html').read_text(encoding='utf-8')
page = Dashboard()
page.feed(html)
legacy = json.loads((OUT / 'dogrulama.json').read_text(encoding='utf-8'))
checks = {
    'previous_statistics_unchanged': before['sayilar'] == new,
    'README_and_veri_hashes_unchanged': before['hashes'] == hashes,
    'hero_1600x900': image.size == (1600, 900),
    'hero_200dpi': all(abs(v - 200) < .1 for v in image.info['dpi']),
    'dashboard_seven_sections': page.sections == 7,
    'dashboard_three_KPIs': page.cards == 3,
    'dashboard_one_support_chart': page.images == 2,
    'table_at_most_eight_data_rows': 1 < page.table_rows <= 9,
    'dashboard_no_external_resources': not page.external and not re.search(r'@import|url\(', html),
    'responsive_grid_and_1100px': all(x in html for x in ['max-width:1100px', '@media(max-width:560px)', 'display:grid']),
    'all_legacy_checks': all(legacy.values()),
    'all_SQL_checks': all(v['esit'] for v in stats['sql_kontrol'].values()),
    'SQL_three_named_outputs': len(list((OUT / 'sql').glob('*.csv'))) == 3,
}
result = {'checks': checks, 'sql_kontrol': stats['sql_kontrol'], 'hero_px': image.size,
          'hero_dpi': image.info['dpi'], 'dashboard_screenshot': 'skipped: browser launch prohibited',
          'shell_failure': 'Inline verification failed PowerShell quote parsing; replaced with this script. First script run caught six section tags plus header; decision header now has its own section, matching all seven required blocks.'}
(OUT / 'ek-katman-dogrulama.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
assert all(checks.values()), checks
