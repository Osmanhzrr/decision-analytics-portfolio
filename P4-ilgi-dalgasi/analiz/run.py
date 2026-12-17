import json,pathlib,base64,html
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=pathlib.Path(__file__).resolve().parents[1]; V=R/'veri'; O=R/'cikti'; O.mkdir(exist_ok=True)
rows=[]; quality=[]; frames=[]
for p in sorted(V.glob('*.json')):
 if p.name in ['download-log.json','events.json','source-log.json']: continue
 d=pd.DataFrame(json.loads(p.read_text(encoding='utf-8'))['items']); d['date']=pd.to_datetime(d.timestamp.str[:8],format='%Y%m%d'); d=d.sort_values('date').set_index('date')
 eligible=len(d)>=730
 quality.append(dict(file=p.name,rows=len(d),columns=7,start=str(d.index.min().date()),end=str(d.index.max().date()),missing=int(len(pd.date_range('2024-01-01','2026-12-15'))-len(d)),duplicates=int(d.index.duplicated().sum()),eligible=eligible))
 if not eligible: continue
 d['base']=d.views.shift(1).rolling(28,min_periods=28).median(); d['ratio']=d.views/d.base.replace(0,np.nan)
 frames.append(d.assign(page=p.stem))
 candidates=d[(d.ratio>=3)&(d.views>=100)].sort_values('views',ascending=False)
 chosen=[]
 for dt,r in candidates.iterrows():
  if any(abs((dt-x).days)<=28 for x in chosen):continue
  chosen.append(dt)
  w=d.loc[dt:dt+pd.Timedelta(days=27)]
  if len(w)!=28:continue
  extra=np.maximum(w.views.to_numpy()-r.base,0); total=extra.sum()
  half=np.flatnonzero(extra[1:]<=extra[0]/2)
  rows.append(dict(page=p.stem,language=p.name[:2],peak=str(dt.date()),views=int(r.views),baseline=float(r.base),ratio=float(r.ratio),half_life=int(half[0]+1) if len(half) else None,t70=int(np.searchsorted(extra.cumsum(),total*.7)+1),share3=float(extra[:3].sum()/total*100),share7=float(extra[:7].sum()/total*100),excess28=float(total)))
peaks=pd.DataFrame(rows).sort_values('excess28',ascending=False); peaks.to_csv(O/'spikes.csv',index=False,encoding='utf-8-sig')
pd.concat(frames).to_csv(O/'daily.csv',encoding='utf-8-sig')
def summary(x):
 return {k:dict(median=float(x[k].median()),p25=float(x[k].quantile(.25)),p75=float(x[k].quantile(.75)),min=float(x[k].min()),max=float(x[k].max())) for k in ['half_life','t70','share3','share7']}
s=dict(quality=quality,pages=sum(q['eligible'] for q in quality),rows=sum(q['rows'] for q in quality if q['eligible']),start='2024-01-01',end='2026-12-15',spikes=len(peaks),summary=summary(peaks),by_language={l:dict(n=len(g),**summary(g)) for l,g in peaks.groupby('language')},parameters=dict(baseline_days=28,threshold=3,minimum_views=100,window_days=28,separation_days=28),http_requests=10)
(O/'sayilar.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
print(peaks.head(30).to_string(index=False));print(json.dumps(s['by_language'],indent=2))
from report import generate
generate(R,peaks,s)
from extra_layer import build
build(R, peaks, s)
