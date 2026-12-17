TR: Bir ekip açık bir Türkçe haber setini benchmark olarak kullanmadan önce, Codex ajanının kurduğu ve ikinci modelin denetlediği tekrar ve sızıntı denetimiyle 1500 kaydın yalnız 15 farklı başlık içerdiğini ve 225 test satırının tamamının eğitimde görüldüğünü gösterdim; gerekçeli bir red önerisi ve yeniden kullanılabilir kabul kontrol listesi çıkardım.

EN: Before a team relied on a public Turkish news dataset as a benchmark, ran a Codex-built, cross-model-reviewed duplicate and leakage audit showing 1500 records hold only 15 distinct headlines and all 225 test rows already appear in training; delivered a reasoned rejection and a reusable acceptance checklist.

Mülakat konuşma maddeleri:
- **STAR, yapay zekânın hatasını nasıl yakaladım:** Durum: veri kartı "tekrar yok" diyordu; yalnız tam satır tekrarına bakan kontrol 89 fazlalık gösteriyordu ve bu sayıyla yetinmek yanıltıcı olurdu. Görev: modelin gerçekten gördüğü girdi, yani başlık düzeyinde denetlemek. Eylem: tüm bölümleri indirip başlık ve Türkçe-normalleştirilmiş başlık düzeyinde tekilleştirme ve bölümler arası sızıntı ölçtüm; ikinci model (Sonnet) sayıları ve kart alıntısını bağımsız yeniden denetledi. Sonuç: 1035 fazla tekrar, 225 test satırının tamamında sızıntı; karttaki "tekrar yok" beyanının yanlış olduğu belgelendi.
- **Sahte çeşitlilik:** aynı 15 başlığa 338 farklı tarih verilmişti; tam satır tekrarından başlık tekrarına geçmek bunu ortaya çıkardı.
- **Skorun neyi ölçtüğü:** eğitim başlıklarından kurulan sözlük testte 225/225 aldı; yüksek skorun tek başına genelleme kanıtı olmadığını bu basit taban çizgisiyle gösterdim.

**SQL (TR):** DuckDB SQL ile ham Parquet dosyalarını doğrudan sorgulayıp başlık tekrar ve bölümler arası sızıntı sayımlarını yaptım; dört ana sayıyı pandas ile çapraz doğruladım (hepsi eşit).

**SQL (EN):** Queried the raw Parquet files directly with DuckDB SQL for headline-repetition and split-overlap counts and cross-checked four key counts against pandas (all equal).
