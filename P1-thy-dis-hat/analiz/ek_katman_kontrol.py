from pathlib import Path
import json,hashlib,re
from PIL import Image
root=Path(__file__).resolve().parents[1]
baseline=json.loads((root/'analiz/ek-katman-baseline.json').read_text(encoding='utf-8'))
s=json.loads((root/'cikti/sayilar.json').read_text(encoding='utf-8'))
assert {k:v for k,v in s.items() if k!='sql_kontrol'} == baseline['numbers'], 'Previous results changed'
for name,sha in baseline['hashes'].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha,name
assert Image.open(root/'cikti/hero.png').size==(1600,900)
page=(root/'cikti/dashboard.html').read_text(encoding='utf-8')
assert len(re.findall(r'<section\b',page))==6 # header plus six sections = required seven blocks
assert len(re.findall(r'<tr>',page))==9 # header plus eight data rows
assert not re.search(r'(?:src|href)=[\"\']https?://',page)
assert not re.search(r'<script|@import|url\(',page)
assert len(s['sql_kontrol'])>=3 and all(v['esit'] for v in s['sql_kontrol'].values())
assert len(list((root/'cikti/sql').glob('*.csv')))>=3
print('PASS: all prior JSON values unchanged; README + all veri files SHA-256 unchanged; hero 1600x900; seven dashboard blocks; eight table rows; inline assets only.')
print(json.dumps(s['sql_kontrol'],ensure_ascii=False,indent=2))
