from pathlib import Path
import json,hashlib
root=Path.cwd()
snapshot={'numbers':json.loads((root/'cikti/sayilar.json').read_text(encoding='utf-8')),'hashes':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [root/'README.md',*sorted((root/'veri').rglob('*'))] if p.is_file()}}
(root/'analiz/ek-katman-baseline.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding='utf-8')
p=root/'analiz/run.py'
s=p.read_text(encoding='utf-8')
a=s.index("    write(ROOT / 'README.md'")
b=s.index('    # Standalone HTML:',a)
s=s[:a]+s[b:]
a=s.index("    write(DATA / 'KAYNAK.md'")
b=s.index('\n\ndef main():',a)
s=s[:a]+s[b:]
s=s.replace('    s = build_metrics()','    s = build_metrics()\n    from ek_katman import sql_layer, presentation\n    sql_layer(s, DATA, OUT, clean, EXCLUSIONS)')
s=s.replace('    render(s)','    render(s)\n    presentation(s, OUT)')
p.write_text(s,encoding='utf-8')
p=root/'analiz/requirements.txt'
s=p.read_text(encoding='utf-8'); import duckdb
p.write_text(s.rstrip()+'\nduckdb=='+duckdb.__version__+'\n',encoding='utf-8')
