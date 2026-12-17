# Benchmark olarak kullanmayın: 1500 kayıt, 15 başlık

Bu veri setinin train dosyasındaki 1050 satır yalnız 15 farklı başlıktan oluşuyor ve testteki 225 satırın tamamı train'de görülmüş: NLP teknik sorumlusuna bu seti bağımsız benchmark olarak kabul etmemesini öneriyorum. Sorum, satırların bir model hakkında ne kadar yeni bilgi verdiğiydi.

Bu fark, model veya ajan seçerken önem taşıyor. Tekrarlanan örneklerle yüksek skor almak, yeni haberlerde başarılı olmakla aynı kanıtı sağlamıyor. Ekibin değerlendirme zamanını yanlış güven üreten bir ölçüte bağlamasını önlemek istedim. Çalışma açık veriyle dışarıdan bakıştır; herhangi bir şirketin iç performansını veya mali kaybını ölçtüğümü iddia etmiyorum.

Karar çerçevesi insan tarafından verilen brief ile kuruldu; Claude orkestratör görevi tarif etti. Uygulayıcı Codex ajanı veri hattını ve denetimleri yazdı. Önce yerel Parquet dosyasını okuduk, sonra veri kartında belirtilen validation ve test bölümlerini de indirdik. Dosyaları hash değerleriyle kaydettik; başlıkları hem olduğu gibi hem Türkçe harf, noktalama ve boşluk kurallarıyla normalleştirerek saydık. Son olarak sınıf kapsamını ve bölümler arasındaki ortak başlıkları karşılaştırdık.

Denetimin kritik anı veri kartındaki tekrar yok beyanıydı. Tüm sütunlarla tekrar aramak yeterli değildi: aynı başlığa farklı tarihler verilmesi farklı kayıt görünümü yaratıyordu. Analiz birimini başlığa çevirdik. Böylece gerçek soruna ulaştık: farklı kayıtlar, farklı değerlendirme girdileri anlamına gelmiyordu. Kartın satır sayıları doğruydu; bu doğruluk tekrar iddiasını doğrulamıyordu. Sonnet denetimi bir şey daha ekledi: train'de 338 farklı tarih var ama 15 başlık; tarih sütunu çeşitlilik yanılsaması yaratıyor.

Train başlıklarından etiket sözlüğü kurduğumuzda testte 225/225 doğru sonuç aldık. Bu küçük kontrol, yüksek skorun öğrenme veya genelleme gerektirmediğini somutlaştırdı. Sonuç ölçülmüş bir ticari kazanç değil, gerekçeli bir benchmark reddi önerisi ve yeniden kullanılabilir kabul kontrol listesidir. Bağımsız ikinci model (Claude Sonnet) sayıları ve kart alıntısını yeniden denetledi; insanın son kararı bekliyor. Yakın anlamlı tekrarları ve haberlerin gerçek yayın kaynaklarını da doğrulamadık. Yeni, izlenebilir başlıklar ve grup düzeyinde ayrılmış bölümler olmadan yalnız tekilleştirme sorunu çözmez.

Grafik: [Bölümlere göre tekrar dağılımı](tekrar.png).

# Reject the benchmark: 1500 records, 15 headlines

I recommend rejecting this dataset as independent evaluation evidence. Its 1050 training rows contain only 15 distinct headlines, and every test headline already appears in training. The decision matters to an NLP technical lead choosing a model or agent: a large row count can create confidence without adding new evaluation inputs.

I approached this as a public-data acceptance audit. The human-provided brief established the decision frame, Claude acted as orchestrator, and Codex implemented the acquisition and analysis pipeline. We inspected the local training file, downloaded the validation and test files listed by the repository, and recorded hashes. We counted exact headlines, repeated the count after Turkish-aware normalization, and measured class coverage and overlap between every pair of splits.

The critical finding was a mismatch with the card's duplicate-free claim. Comparing whole records would hide repeated headlines assigned different dates. We therefore audited the actual classification input, the headline. The published split sizes matched, but matching row counts did not validate content diversity. A training-only headline-to-label dictionary then predicted 225/225 test labels correctly. This demonstrates how memorization alone can produce an impressive score here.

The deliverable is a reproducible rejection recommendation and a reusable acceptance checklist, not measured business savings. Effective count means distinct normalized headlines, not independent semantic observations. We did not verify original news sources, near-duplicate meaning, or external model training contamination. An independent second model (Claude Sonnet) re-checked the numbers and the card quotes and noticed that 338 distinct dates sit on only 15 headlines, a diversity illusion; final human acceptance remains pending. Deduplicating the existing files cannot create unseen evaluation examples; a credible replacement needs new traceable inputs and group-separated splits.

Chart: [Repetitions across splits](tekrar.png).
