# Papyon bağımsız arayüz ve kullanılabilirlik test raporu

**Tarih:** 2 Aralık 2026. **Hedef:** `http://localhost:5080`. **Ortam:** gerçek ASP.NET Core MVC uygulaması, projeye özel PostgreSQL (`55432`), Playwright ve bilgisayarda kurulu Google Chrome. Masaüstü 1440×1000, mobil 390×844.

## Sonuç

Takvim düzeltmesinden sonraki son tur, tarayıcı dili **en-US** iken çalıştırıldı. Türkçe ay/gün adları, Pazartesi başlangıcı ve ISO form değerleri mevcut senaryolarda doğrulandı.

**23 tarayıcı senaryosu geçti; 1 test verisi temizliği kontrolü geçti. Toplam 24 geçti, 0 başarısız.** Makine tarafından yazılan ayrıntılı kanıt: `verification/ui-tests.json`. Yazılımcının ayrı `verification/backend-tests.json` kaydında 55 backend kontrolü bulunur; bunlar bu rapordaki 24 kontrolün içinde sayılmamıştır. Postman kontrolleri ayrıca raporlanır.

Son kaynak derlemesi `dotnet build src/Papyon --no-restore` ile **0 uyarı, 0 hata** verdi. Bu rapor bütün olası güvenlik/erişilebilirlik senaryolarının tüketildiği veya üretim sertifikasyonu yapıldığı anlamına gelmez.

## Gerçekten uygulanan arayüz kontrolleri

| No | Kontrol | Sonuç / gözlenen davranış |
| --- | --- | --- |
| 1 | Giriş sayfası ve yerel dosyalar | Geçti. Başlık, jQuery ve Bootstrap yüklü; dış ağ gerekmiyor; masaüstü taşmıyor. |
| 2 | Boş alan doğrulaması | Geçti. Tarayıcıdan “Bu alanı doldurun.” Türkçe mesajı alındı. |
| 3 | Yanlış parola | Geçti. “E-posta veya parola hatalı.” gösterildi, giriş olmadı. |
| 4 | Yönetici giriş ve dashboard | Geçti. Yönetici menüsü ve gerçek toplamlar göründü; gövde yazısı 16 px. |
| 5 | Klavye / içeriğe geç | Geçti. İlk Tab odağı görünür bağlantıya geldi; Enter odağı `main` alanına taşıdı. |
| 6 | Gerçek AJAX filtre | Geçti. GET XHR, `X-Requested-With: XMLHttpRequest`, HTTP 200, partial HTML; sayfa adresi değişmeden tablo yenilendi. |
| 7 | Boş filtre sonucu | Geçti. 2099-01 döneminde 0 kayıt ve anlaşılır boş durum gösterildi. |
| 8 | AJAX ağ hatası ve yeniden deneme | Geçti. İstek engellendiğinde hata göründü; eski tablo korundu, düğme yeniden açıldı; bağlantı dönünce filtre çalıştı. |
| 9 | Hızlı ardışık filtreler | Geçti. Eski boş yanıt geciktirildi; yeni dolu sonuç eski yanıt tarafından ezilmedi. |
| 10 | Daire ekleme ve düzenleme | Geçti. Benzersiz test dairesi eklendi ve mülk sahibi adı güncellendi. Daire silme backend testlerinde ayrıca doğrulandı. |
| 11 | Türkçe virgüllü aidat girişi | Geçti. `1250,50` sunucuya gönderildi; listede `₺1.250,50` gösterildi. |
| 12 | Hatalı tutar / erişilebilir hata | Geçti. `1.250,50` reddedildi, binlik ayırıcı kullanmama mesajı Türkçe gösterildi; `aria-invalid` ve `aria-describedby` bağları oluştu. |
| 13 | Fazla ödeme | Geçti. 1250,50 bakiyeye 1300,00 ödeme denenince alan hatası gösterildi; kayıt oluşmadı. |
| 14 | Kısmi ödeme | Geçti. 500,25 ödeme sonrası 750,25 bakiye ve “Kısmi ödendi” durumu görüldü. |
| 15 | Tam ödeme | Geçti. Kalan 750,25 ödendi; bakiye `₺0,00`, durum “Ödendi”; ödeme ekleme düğmesi kayboldu. |
| 16 | Duyuru CRUD ve silme onayı | Geçti. Ekle/düzenle/sil akışı çalıştı; silme onayı iptal edilince kayıt korundu; script metni çalıştırılmadı. |
| 17 | Mobil dashboard / menü | Geçti. 390 px'de sayfa taşmadı; kapalı menü `inert`; açılma, Escape kapanması ve odağın düğmeye dönüşü çalıştı. |
| 18 | Mobil tablo / ödeme formu | Geçti. Sayfa 390 px kaldı; yalnız tablonun içi yatay kaydı. Tutar 16 px, label 14 px. |
| 19 | Çıkış / mobil giriş | Geçti. POST çıkış giriş ekranına döndü; mobil giriş sayfası taşmadı. |
| 20 | Sakin kayıt / atanmamış hesap | Geçti. Rol/daire seçimi yok; yeni hesapta daire ataması bekleme mesajı ve sakin menüsü gösterildi. |
| 21 | Sakin ekranı / yetkisiz URL | Geçti. Test sakini yalnız kendi geçici test dairesini görür; yönetici ekranında 403; başka daire detayında 404. Var olan demo daire atamaları değiştirilmez. |
| 22 | AJAX oturum bitimi | Geçti. Cookie silinince XHR 401; Türkçe yeniden giriş mesajı, korunan eski tablo; giriş sayfası tablo içine gömülmedi. |
| 23 | JS hataları / dış ağ | Geçti. Sayfa çalışma zamanı JavaScript hatası ve dış origin isteği yakalanmadı. Ağ hatası/401 testlerinde bilerek oluşturulan HTTP hataları JS çalışma hatası sayılmaz. |
| 24 | Test verisi temizliği | Geçti. Yalnız bu turdaki benzersiz `UI-*` daire, ona bağlı aidat/ödeme, `ui-*@papyon.test` hesap ve test duyurusu silindi. Başlangıç demo kayıtlarına dokunulmadı. |

## Test sırasında düzeltilen arayüz davranışı

Oturum bittiğinde ASP.NET cookie mekanizması XHR'a 401 döndürüyor. İlk arayüz kodu bu yanıtı genel bağlantı hatası olarak açıklıyordu. `wwwroot/js/site.js` içine 401 için yeniden giriş, 403 için yetki mesajı eklendi. Son turda 401 senaryosu başarılı olarak doğrulandı. Partial HTML doğrulaması ve eski tabloyu koruma devam ediyor.

Bir test hazırlığı sorunu da giderildi: Chrome boş 404 yanıtını `ERR_HTTP_RESPONSE_CODE_FAILURE` tarayıcı navigasyonuna dönüştürebiliyor. Başka daireye erişimin 404 sonucu aynı browser oturumundan `fetch` ile gözlendi; uygulamada yetkisiz erişim açığı oluşmamıştı.

## Görsel inceleme ve ekran görüntüleri

Gerçek uygulama görüntüleri `docs/screenshots/` altında. Prototip görüntüleri `docs/design/` altındadır ve çalışan uygulama kanıtı olarak kullanılmaz.

| Dosya | İçerik |
| --- | --- |
| `01-giris-masaustu.png` | Giriş, apartman çizimi, görünür label'lar |
| `02-yonetici-genel-bakis.png` | Temiz demo verisiyle dashboard: 8 daire, 2 sakin hesabı, toplam 10.000,00 ₺ |
| `03-aidatlar-ajax.png` | Gerçek dönem/durum filtresi ve 8 aidat satırı |
| `04-bos-sonuc.png` | Kayıtsız dönemde boş sonuç |
| `05-aidat-detayi.png` | Test için açılmış 1250,50 aidatın detayı |
| `06-turkce-dogrulama.png` | Türkçe tutar hatası ve alan işaretlemesi |
| `07-odeme-gecmisi.png` | Test aidatında kısmi + tamamlayıcı ödeme geçmişi |
| `08-mobil-genel-bakis.png` | Temiz demo dashboard, tam sayfa |
| `08-mobil-genel-bakis-viewport.png` | Aynı ekranın PDF için 390×844 görünümü |
| `09-mobil-aidatlar.png` | Temiz demo aidat tablosu, tam sayfa |
| `09-mobil-aidatlar-viewport.png` | Aynı ekranın 390×844 görünümü |
| `10-mobil-giris.png` | Mobil giriş |
| `11-sakin-genel-bakis.png` | Sakin dashboard |
| `12-aidat-formu.png` | Aidat tanımlama formu |
| `13-mobil-odeme-formu.png` | Mobil ödeme formu, tam sayfa |
| `13-mobil-odeme-formu-viewport.png` | Mobil ödeme formunun 390×844 görünümü |

Masaüstü dashboard/giriş/aidat, mobil dashboard/aidat/form ve doğrulama ekranları açılarak görsel inceleme yapıldı. Sayfa seviyesinde yatay taşma bulunmadı; mobil tablo kendi içinde kaydırılır. Normal metin 16 px, alan etiketleri ve tablo verisi 14 px; küçük yardımcı açıklamalar daha küçüktür. Mobil uzun ekranların PDF'de küçülmemesi için ayrıca viewport görüntüleri sunuldu.

05–07 numaralı görüntüler test sırasında gerçekten oluşturulan geçici kayıtlardır. Bu kayıtlar test sonunda temizlendiğinden temiz başlangıç uygulamasında bulunmaz; bunlar örnek ödeme akışının kanıtıdır. Dönem ve tarih takvimleri yerel Flatpickr 4.6.13 Türkçe dil dosyasıyla açılır; tarayıcı/işletim sistemi dili İngilizce olsa da ay ve gün adları Türkçe kalır. Testte `PAPYON_TEST_LOCALE=en-US` ile bu durum da kontrol edilir. Ekrandaki tarih `15.12.2026`, gönderilen değer `2026-12-15`; dönem görüntüsü `Aralık 2026`, gönderilen değer `2026-12` olur.

## Yeniden çalıştırma

1. Uygulamayı README'deki adımlarla başlatın: `bash scripts/start.sh`.
2. Playwright ve Chromium/Chrome bulunan geliştirme ortamında `node scripts/ui-smoke.cjs` çalıştırın. Bu bilgisayarda bundled Playwright ve `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` kullanıldı. `PAPYON_BROWSER` ile başka tarayıcı yolu verilebilir.
3. Test gerçek yerel PostgreSQL `papyon:55432` üzerinde yalnız benzersiz kendi test kayıtlarını oluşturur ve temizler. PostgreSQL araçları için `PAPYON_PG_BIN` kullanılabilir. Başka veya üretim veritabanında çalıştırılmamalıdır; script hedefi açıkça yerel Papyon'dur.
4. Veriyi değiştirmeden temiz ekran görüntülerini yenilemek için `node scripts/capture-screenshots.cjs` kullanılabilir. Bu script demo yönetici hesabıyla yalnız ekranları açar; sonrasında headless tarayıcıyı kapatır.

Node/Playwright, uygulamanın çalışması için gerekli değildir; yalnız geliştirici doğrulama araçlarıdır. Son kullanıcı .NET ve PostgreSQL ile uygulamayı çalıştırır.

## Yapılmayanlar ve kapsam sınırı

- Firefox, Safari ve gerçek fiziksel telefon testi yapılmadı; mobil görünüm Chrome viewport'u ile denendi.
- Tam WCAG/ekran okuyucu/otomatik kontrast sertifikasyonu yapılmadı. Label, görünür odak, hata bağı, menü erişimi ve sayfa taşması kontrol edildi.
- Uzun süreli yük, üretim dağıtımı, gerçek e-posta veya gerçek banka/ödeme sistemi testi yapılmadı; uygulama tahsilat kaydı tutar.
- İlk tasarım planındaki 32 başlık ayrı bir kontrol listesidir. Bütün satırlar otomatik olarak “geçti” sayılmadı; bu raporda yalnız gerçekten çalıştırılan senaryolar yer alır.

Bu kapsam için açık engel kalmadı. Test tarayıcıları kapatıldı; uygulama `http://localhost:5080` adresinde açık bırakıldı.

## 4 Aralık 2026 — Sakin kartla ödeme ek kontrolü

`tests/smoke_checkout.py` gerçek HTTP ve yerel PostgreSQL üzerinde **25/25** başarılı kontrol verdi. Kanıt `verification/checkout-tests.json` dosyasındadır. Genel `tests/smoke_http.py` kontrolleri de bu eklemeden sonra tekrar çalıştırıldı: **55/55** başarılı. Eski testteki “sakin ödeme ekranına erişemez” kontrolü yalnız yöneticinin `/Charges/Pay` manuel tahsilat ekranını kapsar; yeni `/Charges/Checkout` sakine açıktır.

Yeni test; kendi dairesinde ödeme, yabancı dairede GET/POST reddi, CSRF, sıfır/negatif/bozuk/fazla tutar, eksik RequestId, kısmi ödeme, DB kaydındaki kullanıcı/tarih/not, dashboard bakiyesi, tekrar gönderim, başka kullanıcının RequestId’si, eşzamanlı iki ödeme ve borcun kapanmasını denedi. Benzersiz geçici hesap/daire/aidat/ödeme kayıtları sonunda temizlendi; kullanıcıların var olan atamalarına ve bakiyelerine dokunulmadı.

Sakin hesabıyla gerçek tarayıcıda kart formu açıldı; masaüstü iki sütun ve mobil 390 px görünüm incelendi. Mobil document genişliği 390 px, viewport 390 px olarak ölçüldü. `1111222233334444` kart numarası `1111 2222 3333 4444`, `1230` tarihi `12/30` biçimine geldi. 1250,00 borçta 500,00 girilince önizleme 750,00 oldu. Formdaki kart alanlarının `name` değerleri boş ve örnek girdilerin tarayıcı validasyonu geçerliydi. Ürün ekranında demo/simülasyon ifadesi bulunmadı. Bu görsel incelemede mevcut aidata ödeme gönderilmedi; kayıt akışı yukarıdaki otomatik testin kendi verileriyle sınandı.

## 4 Aralık 2026 — Türkçe arayüz metinleri

Ekranlar, alan etiketleri ve kullanıcı mesajları tarandı. Kart formundaki CVV etiketi “Güvenlik kodu” olarak değiştirildi. ASP.NET’in boş/geçersiz sayı ve tarih gibi otomatik model bağlama mesajları `Program.cs` içindeki `ModelBindingMessageProvider` ayarlarıyla Türkçeleştirildi. Sakin adının eksik gönderilmesi için açık Türkçe doğrulama eklendi; dönem biçimi açıklaması yıl-ay örneğiyle yazıldı. `site.js` artık uzunluk, hatalı giriş ve sayı adımı doğrulamalarında da Türkçe mesaj verir.

İngilizce `Accept-Language: en-US` başlığıyla 8 HTTP kontrolü geçti; sonuç `verification/turkish-text-tests.json` içindedir. Gerçek tarayıcıda boş kart sahibi için “Bu alanı doldurun.” ve hatalı güvenlik kodu için “Güvenlik kodu 3 veya 4 rakamdan oluşmalı.” mesajları doğrulandı. Bu kontrollerde kayıt veya ödeme eklenmedi. Son derleme 0 uyarı, 0 hata verdi.
