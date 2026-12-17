import requests,json,pathlib,datetime
p=pathlib.Path('veri');p.mkdir(exist_ok=True)
base='https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/'
queries={'shopping':('isoc_ec_ib20','geo=TR&geo=EU27_2020&unit=PC_IND&indic_is=I_BLT12&sinceTimePeriod=2022'),'population':('demo_pjan','geo=TR&sex=T&unit=NR&sinceTimePeriod=2022'),'categories':('isoc_ec_ibgs','geo=TR&geo=EU27_2020&unit=PC_IND&ind_type=IND_TOTAL&sinceTimePeriod=2022')}
logs=[]
for name,(table,q) in queries.items():
 u=base+table+'?lang=EN&'+q
 r=requests.get(u,timeout=120);r.raise_for_status();(p/(name+'.json')).write_bytes(r.content)
 d=r.json(); print(name,len(r.content),d.get('size'),d.get('error'));logs.append(dict(file=name+'.json',url=u,time=datetime.datetime.now().isoformat(),bytes=len(r.content)))
(p/'http-log.json').write_text(json.dumps(logs,indent=2),encoding='utf-8')
