import json,pathlib,urllib.request,time
R=pathlib.Path(__file__).resolve().parents[1]
spec=[
('en-ChatGPT','2024-06-11','2024-06-10','Apple ortaklığı','https://openai.com/index/openai-and-apple-announce-partnership/'),
('en-ChatGPT','2025-01-23','2025-01-23','ChatGPT kesintisi','https://www.channelnewsasia.com/world/openai-chatgpt-down-outage-january-2025-4892466'),
('en-ChatGPT','2025-04-08','2025-04-01','Ghibli görselleri ilgi dalgası (haber tarihi; başlangıç değil)','https://en.yna.co.kr/view/AEN20250401001700320'),
('tr-ChatGPT','2025-04-08','2025-04-01','Ghibli görselleri ilgi dalgası (haber tarihi; başlangıç değil)','https://en.yna.co.kr/view/AEN20250401001700320'),
('en-Gemini_(chatbot)','2025-09-14','2025-09-14','Nano Banana / uygulama mağazası zirvesi','https://www.business-standard.com/amp/technology/tech-news/nano-banana-trends-push-gemini-to-lead-position-on-apple-google-app-stores-125091700899_1.html'),
('en-OpenAI','2025-02-11','2025-02-10','Musk satın alma teklifi','https://www.aljazeera.com/economy/2025/2/10/elon-musk-led-group-makes-97-4bn-bid-for-openai'),
('tr-OpenAI','2025-02-11','2025-02-10','Musk satın alma teklifi','https://www.aljazeera.com/economy/2025/2/10/elon-musk-led-group-makes-97-4bn-bid-for-openai'),
('en-Claude_(language_model)','2024-03-07','2024-03-04','Claude 3 duyurusu','https://www.anthropic.com/news/claude-3-family?trk=article-ssr-frontend-pulse_little-text-block'),
('tr-OpenAI','2024-02-16','2024-02-15','Sora duyurusu','https://openai.com/index/video-generation-models-as-world-simulators/'),
('tr-OpenAI','2024-05-14','2024-05-13','GPT-4o duyurusu','https://openai.com/index/gpt-4o-and-more-tools-to-chatgpt-free/')]
events=[dict(page=p,peak=t,event_date=d,event=e,url=u,assessment='Tarihsel eşleşme; nedensellik kanıtı değil') for p,t,d,e,u in spec]
(R/'veri/events.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
log=[]
urls=list(dict.fromkeys(x[-1] for x in spec))+['https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/access-policy.html']
for i,u in enumerate(urls):
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'InterestWindowResearch/1.0'}),timeout=30) as r: b=r.read()
  name=f'source-{i}.html';(R/'veri'/name).write_bytes(b);log.append(dict(url=u,status='açıldı',file=name,bytes=len(b)))
 except Exception as e:log.append(dict(url=u,status='engel/hata',error=str(e)))
 time.sleep(1)
(R/'veri/source-log.json').write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(log,ensure_ascii=False,indent=2))
