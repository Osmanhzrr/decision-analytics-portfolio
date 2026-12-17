# Kaynak ve kullanım
Ölçüm defterleri adayın kişisel, tek kullanıcılı sisteminin anonimleştirilmiş kayıtlarıdır; açık veri veya şirket iç verisi iddiası yoktur.

| Dosya | Sahip / kurum | Sayfa URL | Doğrudan URL | Teslim tarihi | Lisans / kullanım |
|---|---|---|---|---|---|
| runs-ozet.csv | Adayın kişisel sistemi | Yok; yerel kaynak | Yok | 2026-12-16 brief | Lisans belirtilmedi; bu analiz için sağlandı |
| model-kayitlari.csv | Adayın kişisel sistemi | Yok; yerel kaynak | Yok | 2026-12-16 brief | Lisans belirtilmedi; bu analiz için sağlandı |
| SISTEM.md | Adayın anonimleştirilmiş sistem açıklaması | Yok; yerel kaynak | Yok | 2026-12-16 brief | Lisans belirtilmedi; bu analiz için sağlandı |
| Anthropic API fiyatları (veri dosyası değil, `run.py` içinde sabit) | Anthropic | https://platform.claude.com/docs/en/about-claude/pricing | aynı sayfa (docs.claude.com/en/docs/about-claude/pricing buraya 302 yönlendirir) | 2026-12-16 erişildi | Herkese açık fiyat sayfası; yalnız liste fiyatı okundu |

Fiyatlar (USD / MTok), model sütunlarıyla `runs-ozet.csv`'deki model kimlikleri eşleşir:

| Model | Girdi | Önbellek yazma 5 dk | Önbellek yazma 1 sa | Önbellek okuma | Çıktı |
|---|---|---|---|---|---|
| claude-opus-5-5 | 4 | 5 | 8 | 0.2 | 20 |
| claude-sonnet-5-5 | 2 | 2.5 | 4 | 0.1 | 10 |
| claude-haiku-5-5 | 0.1 | 0.125 | 0.2 | 0.01 | 0.5 |
| claude-fable-5-2 | 8 | 10 | 16 | 0.2 | 40 |

Notlar: Haiku 5.5 için tabloda 100k tokena kadar istek fiyatı kullanıldı; 100k üstü istekler daha pahalıdır (girdi 0.50, çıktı 2.50) ve koşu bazında istek uzunluğu bilinmediği için yalnız duyarlılıkta denendi. Önbellek yazma için 5 dakikalık fiyat esas, 1 saatlik duyarlılık. Tüm hesap "API-equivalent cost"tur: abonelik kullanıldığı için gerçek fatura değildir. Opus 5.5, Sonnet 5.5, Haiku 5.5 ve Fable 5.2 fiyatları sayfada bulundu; bulunamayan model yok. Sayfa 2026-12-16 itibarıyla geçerlidir, fiyatlar değişebilir.

Açıklama sütunları gizlilik için kaynakta çıkarılmıştır. Kaynak hashleri `cikti/sayilar.json` içinde; ham dosyalar değişmez. Boyutlar: 1428×13 ve 195×7. Dönem: 2026-10-01–2026-12-15 (telemetri); 2026-10-20–2026-12-15 (kalite).
