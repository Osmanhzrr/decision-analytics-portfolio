200 denetimi en düşük güvenli yorumlara yönlendirin: 49 hata, rastgele seçimde ortalama 2,9; 16,80 kat verim.

**TR:** AI-agent destekli iş akışında 40597 Türkçe yorumu denetleyip TF-IDF + lojistik regresyon ve 1000 tekrarlı karşılaştırmayla, 200 incelemede rastgele seçime göre 16,80 kat hata yakalayan insan denetimi yönlendirmesi geliştirdim.

**EN:** Built an AI-agent-assisted review-routing pipeline on 40597 Turkish reviews using TF-IDF, logistic regression and 1000 repeated comparisons, finding 16.80× as many label errors as random selection with 200 reviews.

## Mülakat konuşma noktaları
- **STAR:** Durum: model hataları için kısıtlı insan bütçesi vardı. Görev: aynı bütçenin yönünü ölçmekti. Eylem: Codex hattında çoklu etiketlerin ilk etikete indirgenmesi riskini yakalayıp açık filtre uyguladık, tekrarları bölmeden temizledik. Sonuç: temiz testte 49 hata; rastgele ortalama 2,9. Bu bir insan etiket doğrulaması değildir.
- Tekrar aralığı ile sabit model bootstrap aralığının farklı sorulara yanıt verdiğini, oran için [14,07, 19,48] koşullu aralığını anlatabilirim.
- Sonuç şirket içinde uygulanmadı; kör etiket doğrulaması ve yorum başına inceleme süresi pilotun açık adımlarıdır. Sonnet çapraz model QA kapısı tamamlandı: yakın kopya sızıntısı taraması ekletti, sonuç değişmedi.

**SQL (TR):** DuckDB SQL ile hata yakalama verimini ve beş ana sayıyı (CTE, pencere fonksiyonu) pandas'a karşı çapraz doğruladım; hepsi eşit.

**SQL (EN):** Used DuckDB SQL (CTEs, window functions) to recompute the review-yield metrics and cross-checked five headline numbers against pandas (all equal).
