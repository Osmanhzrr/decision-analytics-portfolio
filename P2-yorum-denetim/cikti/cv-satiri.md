200 denetimi en düşük güvenli yorumlara yönlendirin: 49 hata, rastgele seçimde ortalama 2,9; 16,8 kat verim.

**TR:** Sınırlı insan inceleme bütçesini en çok hatanın olduğu yere yönlendiren bir kural geliştirdim: Codex ajanının kurduğu, ikinci modelin denetlediği TF-IDF + lojistik regresyon hattında 40.597 Türkçe yorumu işledim; 200 inceleme kararsız tahminlere gidince rastgele seçime göre 16,8 kat fazla etiket hatası buldu ve test setindeki hataların %66'sını yakaladı.

**EN:** Designed a rule that points a limited human-review budget where the errors are: on a Codex-built, cross-model-reviewed TF-IDF and logistic-regression pipeline over 40,597 Turkish reviews, sending 200 reviews to the least confident predictions found 16.8× more label errors than random and caught 66% of all test-set errors.

## Mülakat konuşma noktaları
- **STAR, yapay zekânın hatasını nasıl yakaladım:** Durum: bazı etiket hücreleri birden çok markanın duygusunu virgülle birleştiriyordu; ajanın ilk etiketi alması kolay yoldu. Görev: görevi değiştirmeden temiz bir hedef kurmak. Eylem: çoklu ve nötr satırları açıkça dışladım, tekrarları bölmeden temizledim; ikinci model (Sonnet) yakın kopya sızıntı taramasını ekletti. Sonuç: temiz testte 49 hata, rastgele ortalama 2,9; yakın kopyalar çıkınca verim 16,7 kat kaldı.
- **İki aralık, iki soru:** 1.000 tekrarlı rastgele dağıtım "şans ne kadar bulur?" sorusunu, sabit model bootstrap aralığı [14,07, 19,48] "oran ne kadar sağlam?" sorusunu cevaplıyor.
- **Dürüst sınır:** sonuç şirket içinde uygulanmadı; kör etiket doğrulaması ve yorum başına inceleme süresi pilotun açık adımları.

**SQL (TR):** DuckDB SQL ile hata yakalama verimini ve beş ana sayıyı (CTE, pencere fonksiyonu) pandas'a karşı çapraz doğruladım; hepsi eşit.

**SQL (EN):** Used DuckDB SQL (CTEs, window functions) to recompute the review-yield metrics and cross-checked five headline numbers against pandas (all equal).
