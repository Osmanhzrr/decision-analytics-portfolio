import json,time,datetime,urllib.request,urllib.parse,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
pages={'en':['ChatGPT','OpenAI','Gemini_(chatbot)','Claude_(language_model)','Artificial_intelligence'], 'tr':['ChatGPT','OpenAI','Yapay_zekâ','Büyük_dil_modeli','Gemini_(sohbet_robotu)']}
log=[]
for lang,titles in pages.items():
 for title in titles:
  url=f'https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{lang}.wikipedia.org/all-access/user/{urllib.parse.quote(title)}/daily/2024010100/2026121500'
  name=f'{lang}-{title}.json'
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'InterestWindowResearch/1.0 (public educational analysis)'})
   with urllib.request.urlopen(req,timeout=90) as r: data=r.read()
   obj=json.loads(data); (ROOT/'veri'/name).write_bytes(data)
   log.append(dict(url=url,file=name,status='açıldı',rows=len(obj['items']),downloaded=datetime.datetime.now().isoformat()))
   print(name,len(obj['items']),flush=True)
  except Exception as e:
   log.append(dict(url=url,file=name,status='hata',error=str(e)));print(name,str(e),flush=True)
  time.sleep(1)
(ROOT/'veri/download-log.json').write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf-8')
