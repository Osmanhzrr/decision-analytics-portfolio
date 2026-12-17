"""Check delivery integrity and deterministic regeneration, not a mirror of scoring."""
from pathlib import Path
import base64
import hashlib
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
for repeat in range(2):
    subprocess.run([sys.executable, str(ROOT / 'analiz/run.py')], check=True)
    paths = sorted((ROOT / 'cikti').iterdir()) + [ROOT / 'README.md', ROOT / 'veri/KAYNAK.md']
    current = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    if repeat == 0:
        before = current
    else:
        assert current == before, 'Regenerated outputs differ'

required = ['README.md', 'analiz/run.py', 'veri/KAYNAK.md', 'cikti/sayilar.json',
            'cikti/karar-notu.md', 'cikti/decision-note.md', 'cikti/buyume.png',
            'cikti/sezon.png', 'cikti/pano.html', 'cikti/denetim.md',
            'cikti/cv-satiri.md', 'cikti/vaka-calismasi.md']
assert all((ROOT / p).is_file() and (ROOT / p).stat().st_size for p in required)
s = json.loads((ROOT / 'cikti/sayilar.json').read_text(encoding='utf-8'))
assert len(s['route_check']['cities']) == 3
assert all(not x['url_guessed'] for x in s['route_check']['cities'])
readme_lines = len((ROOT / 'README.md').read_text(encoding='utf-8').splitlines())
assert 25 <= readme_lines <= 45
page = (ROOT / 'cikti/pano.html').read_text(encoding='utf-8')
assert '<script' not in page and 'src="http' not in page and 'href="http' not in page
embedded = re.findall('data:image/png;base64,([A-Za-z0-9+/=]+)', page)
assert len(embedded) == 2
assert [base64.b64decode(x) for x in embedded] == [
    (ROOT / 'cikti' / name).read_bytes() for name in ['buyume.png', 'sezon.png']]
for path in [ROOT / 'README.md'] + list((ROOT / 'cikti').glob('*.md')):
    txt = path.read_text(encoding='utf-8')
    assert '\ufffd' not in txt
    for target in re.findall(r'\]\(([^)]+)\)', txt):
        if not target.startswith(('http', 'data:', '#')):
            assert (path.parent / target).exists(), (str(path), target)
print('KABUL PASS: files, route examples, word limits, offline images, local links, UTF-8, deterministic regeneration')
print('DOCUMENTS', s['document_checks'], 'README_LINES', readme_lines)
print('AUDIT', s['audit'])
print('TOOL_TRACE', s['tool_trace'])
for name, patterns in [
    ('cikti/denetim.md', ['Veri kapsamı', 'Dış hat tanımı', 'Gerçek çalışma hatası', 'Mevcut doğrudan']),
    ('cikti/duyarlilik.md', ['Ağırlık kontrolü', 'Ağırlık ızgarasında', 'Ölçek eşiği']),
    ('cikti/sonuc-tablosu.md', ['| Ankara', '| Gaziantep', '| Diyarbakır'])]:
    for i, line in enumerate((ROOT / name).read_text(encoding='utf-8').splitlines(), 1):
        if any(pat in line for pat in patterns):
            print(f'{name}:{i}: {line}')
print('DELIVERY_FILES', ', '.join(p.name for p in sorted((ROOT / 'cikti').iterdir())))
