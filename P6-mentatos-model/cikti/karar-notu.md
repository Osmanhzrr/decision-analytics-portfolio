MentatOS'u kendi ölçüm defterinden okuyup ayarladım: denetim işini Sonnet'e, web araştırmayı Codex sol'a izlemeli pilotla kaydırın; sentezi kaydırmayın.

## Soru
MentatOS, işlerimi yürüttüğüm kişisel yapay zekâ işletim sistemim: bir not kasası uzun süreli hafıza, üstünde Claude, Codex ve Gemini tek ekip gibi çalışıyor. Opus planlıyor ve sonucu denetliyor; diğerleri araştırıyor, kod yazıyor, inceliyor. Her ajan standart bir brief alıyor ve neye baktığını, nereye giremediğini yazan bir iz raporuyla dönüyor; kapsam dışı, geri alınamaz, para ya da dış yayın içeren karar bende kalıyor. Sistem iki sabit limitli abonelikte çalıştığı için kendini ölçüyor: her koşu bir deftere düşüyor. Soru: en pahalı model Opus'u hangi işlerden, kaliteyi bozmadan çekebilirim?

## Kısa cevap
1.428 kayıtlı ajan koşusuna baktım: Opus, API-karşılığı maliyetin %79,4'ünü taşıyor (notlarımdaki ~%89 tutmadı). 2026-11-06'da iş türüne göre model yönlendirme kuralını getirdikten sonra alt ajan işlerinin %30,4'ü Claude dışına çıktı (%0,0'dan) ve alt ajan koşularında Opus payı %25,5'ten %16,1'e indi. Sıradaki adım: denetim işini Sonnet'e (19/20, erişim hataları hariç; Wilson alt sınır %76,4), web araştırmayı Codex sol'a (10/11) izlemeli bir pilotla kaydırmak; sentezde kaydırma yok (Sonnet 9/18). Veri gözlemsel; işler rastgele atanmadığı için bu modellerin nedensel bir karşılaştırması değil, pilot önerisidir.

## Kanıt
- **Maliyet nerede:** tüm Opus %79,4 (ana oturum %52,9, alt ajan %26,5). Ham token payı yanıltıcı: önbellek okuması tokenların %96,4'ü ama maliyetin yalnız %45,5'i. Grafik: [kanit.png](kanit.png).
- **Kural ne değiştirdi:** takvim günü başına API-karşılığı maliyet $90 → $23, ana oturum başına $10,41 → $7,78. Aynı sürede günlük ana oturum sayısı da 8,6 → 2,9 düştü ve Codex işleri kuraldan önce deftere girmemiş olabilir; düşüşü yalnız kurala bağlamıyorum. Grafik: [kayma.png](kayma.png).
- **Denetimin yakaladığı:** ilk geçişte erişim hataları (403, bot engeli) model başarısızlığı sayılmıştı, kendi kuralıma aykırı; Haiku'nun web araştırmasındaki 15 başarısızlığın 14'ü erişimdi. Düzeltince cevap "ertele"den hedefli pilota döndü. Sıkı başarı 132/195 = %67,7; hiçbir hücre %80,0 Wilson kapısını geçmiyor.
- **Üst sınır:** alt ajan Opus maliyetinin %25'i Sonnet'e kayarsa (fiyat oranı 0,50) en fazla yaklaşık $137 API-karşılığı (toplamın %3,3'ü); kalite eşdeğerliği gösterilmeden gerçekleşmiş tasarruf sayılmaz. Ayrıca [mimari.png](mimari.png), [hero.png](hero.png).

## Bu analiz neyi söylemez
Dolar tutarları API liste fiyatından türetilmiş karşılıktır; abonelik kullanıldığı için gerçek fatura değildir. Koşu defteri ile kalite defterinin ortak kimliği yok: 227 Opus alt ajan koşusunun iş türü bilinmiyor. Aynı kalite ya da gerçekleşmiş tasarruf kanıtlanmadı; Wilson aralıkları kayıt bağımsızlığı varsayar, toplu kayıtlar bağımsız sonuç değildir. Tek kullanıcılı kişisel sistem; üretim iddiası yok.

## Sonraki adım
Denetimi Sonnet'te, web araştırmayı Codex sol'da kabul ölçütleriyle pilotlayın; aynı görevleri eşleştirin, token ve sonucu koşu kimliğiyle bağlayın ve 4 hafta sonra aynı betikle yeniden ölçün (ölç → karar ver → değiştir → yeniden ölç). Sentezi Opus/Sonnet'te tutun. Ayrıntı: [oneriler.md](oneriler.md).
