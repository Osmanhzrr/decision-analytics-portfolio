# Benchmark olarak kullanmayın: 1500 kayıt, 15 başlık

Bu veri setinin eğitim bölümündeki 1050 satır yalnız 15 farklı başlıktan oluşuyor ve testteki 225 satırın tamamı eğitimde zaten görülmüş. Bu yüzden bir NLP ekibine bu seti bağımsız benchmark olarak kabul etmemesini öneriyorum.

Bir ekip liderini düşünün: hangi metin sınıflandırıcıyı ya da hangi yapay zekâ ajanını kullanacağına açık bir Türkçe haber başlığı setindeki skora bakarak karar verecek. Set kullanıma hazır görünüyor: 1500 satır, beş dolu kategori ve "tekrar yok" diyen bir veri kartı. Böyle bir sette yüksek skor güven verir; ama satırlar modele yeni bir şey sormuyorsa o güven boştur. Ben kimse bu setin üstüne bir şey kurmadan önce içinde gerçekte ne olduğunu saymak istedim.

Soruyu ve kabul ölçütünü ben koydum; Claude Opus görevi bir kabul denetimi olarak tarif etti, Codex ajanı veri hattını ve kontrolleri yazdı. Eğitim dosyasının yanına veri kartında adı geçen doğrulama ve test bölümlerini de indirdik, dosyaları hash değerleriyle kaydettik. Başlıkları hem olduğu gibi hem Türkçe harf, noktalama ve boşluk kurallarıyla normalleştirerek saydık; sonra kategori kapsamını ve bölümler arasındaki ortak başlıkları karşılaştırdık.

Denetimin kritik anı veri kartındaki "tekrar yok" beyanıydı. Tüm sütunlarla tekrar aramak yalnız 89 fazlalık gösteriyordu, çünkü aynı başlığa farklı tarihler verilmişti. Analiz birimini modelin gerçekten gördüğü şeye, başlığa çevirdik ve eğitimde 1035 fazla tekrar bulduk. Sonnet denetimi bir ayrıntı daha ekledi: eğitimde 338 farklı tarih var ama yalnız 15 başlık; tarih sütunu çeşitlilik yanılsaması yaratıyor.

Son kontrol işin özünü gösterdi: eğitim başlıklarından basit bir sözlük kurduk ve testte 225/225 doğru aldık. Hiçbir şey öğrenmeyen bir tablo tam puan alıyorsa, buradaki yüksek skor ezberi ölçer.

Ekibe kalan şey, haftalarını ezberi ödüllendiren bir teste harcamadan önce verilmiş net bir "hayır" ve bir sonraki açık veri setinde de kullanılabilecek kısa bir kabul kontrol listesi. Yakın anlamlı tekrarları ve haberlerin gerçek kaynaklarını doğrulamadık; ticari kazanç da iddia etmiyoruz.

Grafik: [Bölümlere göre tekrar dağılımı](tekrar.png).

# Reject the benchmark: 1500 records, 15 headlines

Its 1050 training rows contain only 15 distinct headlines, and every one of the 225 test rows repeats a training headline. I recommend that an NLP team not accept this dataset as independent evaluation evidence.

Picture a team lead choosing a text classifier, or an AI agent, by its score on a public Turkish headline dataset. It looks ready: 1500 rows, five populated categories, a card that says there are no duplicates. A high score on it would feel reassuring, but if the rows ask the model nothing new, that reassurance is empty. Before anyone built on it, I wanted to count what was really inside.

I set the question and the acceptance bar; Claude Opus framed it as an acceptance audit, and a Codex agent built the pipeline. We downloaded the validation and test splits named on the card, recorded hashes, counted headlines exactly and after Turkish-aware normalisation, and measured class coverage and overlap between splits.

The turning point was the card's duplicate-free claim. A whole-row check found only 89 repeats because identical headlines carried different dates. Counting the headline itself, the thing a model actually reads, gave 1035 excess repeats in training. The Sonnet review added that 338 distinct dates sit on 15 headlines: a diversity illusion.

A training-only headline dictionary then scored 225/225 on test. When a table that learns nothing gets full marks, the score measures memory. What the team gets is a clear "no" before weeks go into it, plus a reusable acceptance checklist. We did not check near-duplicate meaning or original sources, and claim no savings.

Chart: [Repetitions across splits](tekrar.png).
