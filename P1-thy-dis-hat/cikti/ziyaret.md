# Kaynak erişim izi

Bu koşuda yerel DHMİ dosyaları okundu ve önceki indirme hashleriyle doğrulandı; resmî istatistik sayfası yeniden ziyaret edilmedi. Önceki HTTP kayıtları `veri/provenance.json` içindedir. Aşağıdaki sayfalar bu çalışma ve kaynak araştırma alt ajanı tarafından kontrol edildi.

- https://esenbogaairport.com/en/pages/departure-flights | hata/kısmen açıldı | Web açılışı hata; Python HTTP200 dinamik kabuk. Resmî arama indeksi güncel AJet dış hat kaydı sunuyor.
- https://esenbogaairport.com/tr/departure-flights | açıldı | Web okunabilir satır bulamadı; işçi ajan arama indeksinde Londra örneği gördü; ana kanıt olarak kullanılmadı.
- https://esenbogaairport.com/tr-TR/yolcu-ve-ziyaretciler | açıldı | Web okunabilir satır bulamadı; ana kanıt olarak kullanılmadı.
- https://www.directflights.com/GZT-DUS | açıldı | Mevcut SunExpress/Pegasus aktarmasız hat; AJet başlangıcı gelecekte.
- https://www.flightconnections.com/flights-from-diy-to-dus | açıldı | SunExpress aktarmasız hat; çelişen frekans sayısı dışlandı.
- https://www.enuygun.com/ucak-bileti/diyarbakir-dusseldorf-diya-dusa/ | açıldı | Bilet arama içeriği; ana kanıt olarak kullanılmadı.
- https://www.anadoluajansi.gov.tr/tr/ekonomi/ajet-anadolu-ile-almanya-arasinda-yeni-direkt-hatlarin-biletlerini-satisa-sundu/4122649 | hata | Web erişim hatası; Python SSL alan adı uyuşmazlığı. İçerik okunamadı, ana kanıt olarak kullanılmadı.

TARAYICI GEREK: https://esenbogaairport.com/en/pages/departure-flights — yalnız canlı uçuş operasyonu ayrıca doğrulanacaksa. Teslim arama indeksi sınırını açıkça korur; bu tarayıcı adımı temel analiz için engel değildir.

Aşılan CAPTCHA/giriş duvarı yok. İlk kaynak araştırma shell komutu PowerShell alıntılama hatasıyla başarısız oldu; düzeltilmiş komut çalıştı. Ana akış ilk koşuda ad eşleştirme denetiminde durdu, açık alias ile düzeltildi. Bir metin yaması beklenen bağlamı bulamayınca reddedildi; daha dar yama uygulandı, başarısız yama dosya değiştirmedi.
