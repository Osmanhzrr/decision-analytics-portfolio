TR: AI ajan destekli tekrar ve veri sızıntısı denetimiyle 1500 Türkçe haber kaydının yalnız 15 farklı başlık içerdiğini ve test satırlarının tamamının train'de görüldüğünü ölçerek benchmark reddi önerisi geliştirdim.

EN: Built an AI-agent-assisted duplicate and leakage audit, finding only 15 distinct headlines across 1500 records and complete test-to-train headline overlap, supporting benchmark rejection.

Mülakat konuşma maddeleri:
- STAR. Durum: veri kartı "tekrar yok" diyordu; yalnız tam satır tekrarına bakan kontrol 89 fazlalık gösterir, ajan çıktısını bu sayıyla kabul etmek yanıltıcı olurdu. Görev: değerlendirme girdisi olan başlık düzeyinde denetlemek. Eylem: tüm bölümleri indirip başlık ve Türkçe-normalleştirilmiş başlık düzeyinde tekilleştirme ve bölümler arası sızıntı ölçümü; ikinci model (Sonnet) sayıları ve kart alıntısını bağımsız yeniden denetledi. Sonuç: 1035 fazla tekrar, 225 test satırının tamamında sızıntı, karttaki "tekrar yok" beyanının yanlışlığı; kaynak sorunu veri kartındadır.
- Tüm satır tekrarından başlık tekrarına geçiş, farklı tarihlerin yarattığı sahte çeşitliliği ortaya çıkardı.
- Sözlük taban çizgisi yüksek skorun neden tek başına genelleme kanıtı olmadığını gösterdi; insanın nihai kabulü ve yakın anlamlı tekrar taraması sonraki adımdır; bağımsız Sonnet denetimi sayıları ve kart alıntısını doğruladı.

**SQL (TR):** DuckDB SQL ile ham Parquet dosyalarını doğrudan sorgulayıp başlık tekrar ve bölümler arası sızıntı sayımlarını yaptım; dört ana sayıyı pandas ile çapraz doğruladım (hepsi eşit).

**SQL (EN):** Queried the raw Parquet files directly with DuckDB SQL for headline-repetition and split-overlap counts and cross-checked four key counts against pandas (all equal).
