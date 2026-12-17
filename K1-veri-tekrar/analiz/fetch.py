"""Download data only, never remote code. Run separately from offline analysis."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://huggingface.co/datasets/tugrulkaya/turkish-news-headlines'
jobs = [('card.html', BASE), ('README-source.md', BASE + '/resolve/main/README.md')]
files = json.loads((ROOT / 'veri/news-files.json').read_text(encoding='utf-8-sig'))
jobs += [('news-' + x['path'].split('/')[1].split('-')[0] + '.parquet', BASE + '/resolve/main/' + x['path']) for x in files if 'train-' not in x['path']]
logs = []
for filename, url in jobs:
    response = requests.get(url, timeout=60)
    entry = dict(url=url, status=response.status_code, redirects=len(response.history),
                 retrieved_at=datetime.now(timezone.utc).isoformat(), file=filename,
                 url_origin='search result' if filename == 'card.html' else 'URL tahmini: resolve template + known repository path')
    if response.ok:
        (ROOT / 'veri' / filename).write_bytes(response.content)
        entry.update(bytes=len(response.content), sha256=hashlib.sha256(response.content).hexdigest())
    logs.append(entry)
    print(json.dumps(entry, ensure_ascii=False))
(ROOT / 'veri/http-log.json').write_text(json.dumps(logs, ensure_ascii=False, indent=2), encoding='utf-8')
if any(x['status'] != 200 for x in logs):
    raise SystemExit('Download failed; see HTTP log')
