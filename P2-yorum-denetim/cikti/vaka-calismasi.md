200 insan incelemesini modelin en emin olmadığı yorumlara yönlendirin: 49 hata bulunuyor, rastgele seçimde ortalama 2,9; 16,8 kat verim.

Bir müşteri deneyimi ekibini düşünün. Binlerce Türkçe yorumu bir duygu modeli etiketliyor; model %98,5 doğru ama kalan hatalar raporlara karışıyor ve kimsenin her yorumu yeniden okuyacak vakti yok. Ekibin elinde 200 kontrollük bir insan bütçesi var. Benim sorum basitti: bu 200 kontrol nereye giderse en çok hatayı bulur? Amacım modeli parlatmak değil, insanın önce hangi çıktıya bakacağını savunulabilir bir kurala bağlamaktı.

Karar sorusunu ve başarı ölçütünü ben koydum. Claude Opus bunu brief'e çevirdi, Codex ajanı veri hattını ve deneyi kurdu. İlk kaynağın tam arşivinde duygu etiketi yoktu; etiket varmış gibi davranmak yerine onaylı alternatif We Bears verisinin tamamına geçtik: 40.597 yorum. TF-IDF ve lojistik regresyonla model kurduk, test etiketlerine bakmadan en kararsız tahminleri kuyruğun başına aldık ve aynı bütçeyi 1.000 kez rastgele dağıtarak karşılaştırdık.

Denetimin kritik anı etiket alanındaydı: bazı hücreler farklı markaların duygularını virgülle birleştiriyordu. İlk etiketi almak kolaydı ama görevi sessizce değiştirirdi. Bu satırları dışladık, tekrarları ve etiket çelişkilerini bölmeden önce temizledik; geriye 20.150 yorum kaldı. Bağımsız Sonnet denetimi bir soru daha ekledi: testteki yorumlar eğitimdekilerin kopyası olabilir mi? Test satırlarının %1,4'ü eğitimdeki bir yoruma çok benziyordu; bunları çıkarınca doğruluk %98,5, verim 16,7 kat kaldı.

Sonuç: 200 inceleme kararsız tahminlere gidince 49 hata bulunuyor, rastgele seçim ortalama 2,9 buluyor; bu 200 inceleme test setindeki tüm hataların %66'sını yakalıyor. Sabit model için oranın bootstrap aralığı [14,07, 19,48].

Ekibe kalan şey, yeni bir model kurmadan aynı insan saatini daha iyi kullanmanın yolu. Sınırlar da açık: karışık alanlar, tarihsiz veri, doğrulanmamış etiketler. Bu bir canlı sistem tasarrufu değil; sonraki adım kör etiket doğrulaması ve inceleme süresinin ölçülmesi.

Grafik: `denetim-verimi.png`.

---

Route 200 human reviews to the predictions the model is least sure about: 49 errors found versus 2.9 at random, a 16.8× yield.

Picture a customer-experience team whose sentiment model labels thousands of Turkish reviews. It is right 98.5% of the time, but the misses still reach reports, and nobody can reread everything. The team can afford about 200 checks. My question was simple: where do those checks find the most mistakes? The goal was not a fancier model but a defensible rule for what a person looks at first.

I set the question and what success means. Claude Opus turned it into a brief and a Codex agent built the pipeline. The first archive had no sentiment labels, so instead of inventing a target we moved to the approved We Bears dataset: 40,597 reviews. We trained TF-IDF with logistic regression, queued the least confident predictions without peeking at test labels, and compared against 1,000 random allocations of the same budget.

The key catch was in the labels: some cells joined several brands' sentiments with commas. Taking the first would have quietly changed the task, so we excluded those rows and cleaned duplicates before splitting, leaving 20,150 reviews. The independent Sonnet review then asked whether test reviews were near-copies of training ones: 1.4% were, and removing them left accuracy at 98.5% and the yield at 16.7×.

Those 200 reviews catch 66% of all errors in the test set. The team gets the same human hours, aimed better, with no new model. It is not a measured saving; the next step is blind label adjudication and timing the reviewers.

Figure: `denetim-verimi.png`.
