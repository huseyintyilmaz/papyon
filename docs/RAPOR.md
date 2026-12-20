# PAPYON — Proje Apartman Yönetimi

## BLM5227 Web Programlama Proje Raporu

**Öğrenci adı soyadı:** Hüseyin Yılmaz

**Öğrenci numarası:** 25574829

**Öğrenci e-posta adresi:** huseyin.yilmaz1@std.yildiz.edu.tr

**İkinci öğrenci:** Burak Torunlu - 25574774

**İkinci öğrenci e-posta adresi:** burak.torunlu@std.yildiz.edu.tr

**Proje tarihi:** Aralık 2026

**GitHub deposu:** [https://github.com/huseyintyilmaz/papyon](https://github.com/huseyintyilmaz/papyon)

## 1. Projenin amacı ve kapsamı

Papyon, tek bir apartmanın daire, sakin, aidat, ödeme kaydı ve duyuru işlemlerini düzenlemek amacıyla geliştirilmiş bir web bilgi sistemidir. Yönetici apartman verilerini yönetirken sakinler yalnız atandıkları dairenin finansal bilgilerini ve ortak duyuruları görüntüler, aidatları için kartla ödeme yapabilir.

Uygulamanın amacı, apartman yönetiminin aidat takibini kolaylaştırmak ve sakinlerin kendi borçlarını görebilmesini sağlamaktır. Daire bilgileri, tahakkuklar, tahsilatlar ve duyurular aynı sistemde tutulur. Yönetici apartmanın genel durumunu izlerken sakinler kendi dairelerine ait işlemleri takip eder.

## 2. Kullanıcı rolleri ve yetkileri

| Rol | Yapabildiği işlemler | Erişim sınırı |
|---|---|---|
| Yönetici (`Manager`) | Daire, aidat ve duyuru ekleme/düzenleme/silme; sakinlere daire atama; manuel tahsilat kaydı; apartmanın finansal özetini görme | Tüm apartmanın kayıtlarını yönetir. Ödeme geçmişi olan aidatı değiştiremez/silemez. Kartla ödeme formu sakin rolüne açıktır. |
| Sakin (`Resident`) | Kendi dairesinin aidatlarını, ödeme geçmişini ve bakiyesini görme; kartla kısmi/tam ödeme; ortak duyuruları okuma | Başka dairenin finansal kayıtlarına ve yönetici işlemlerine erişemez. Daire, aidat veya duyuru oluşturamaz/değiştiremez/silemez. |

Oturum açmamış ziyaretçi giriş ve kayıt ekranlarını kullanabilir; daire, aidat ve ödeme bilgilerini göremez. Yetki kontrolü hem sayfalarda hem sunucudaki işlemlerde uygulanır; yalnız menü bağlantısını gizlemekle sınırlı değildir.

Kayıt formu yalnız sakin hesabı açar; kullanıcı rol veya daire seçemez. Yönetici yeni hesabı bir daireyle eşleştirir. Yeni kayıt atama yapılana kadar finansal veri göremez. Aynı dairede birden fazla sakin hesabı bulunabilir. Tarihsel kiracılık/taşınma dönemleri bu kapsamda modellenmemiştir; daireye atanan sakin o dairenin tüm dönemlerini görür.

Temel ekranlar: giriş, kayıt, genel bakış, daire listesi/formu, sakin listesi/daire atama formu, aidat listesi/formu, aidat detayı/ödeme geçmişi, yönetici ödeme kaydı, sakin kartla ödeme formu, duyuru listesi/formu ve yetkisiz erişim ekranıdır.

## 3. Kullanılan teknolojiler

| Teknoloji | Kullanım amacı |
|---|---|
| .NET 10 ve C# | Uygulama platformu ve programlama dili |
| ASP.NET Core MVC | HTTP istekleri, controller'lar, routing ve MVC yapısı |
| Razor Views | Sunucuda veriyle HTML ekranı üretme |
| PostgreSQL 15 | İlişkisel veritabanı |
| EF Core ve Npgsql | PostgreSQL şemasından model/context üretme ve veri erişimi |
| Bootstrap | Grid, kart, buton, form ve responsive tablo bileşenleri |
| Flatpickr 4.6.13 | Dönem ve tarih alanlarında yerel dosyalardan Türkçe ay/gün takvimi |
| JavaScript DOM | Form olayları ve kullanıcı etkileşimleri |
| jQuery/AJAX | Aidat tablosunu tam sayfa yenilemeden filtreleme |
| Cookie authentication + PasswordHasher | Oturum ve güvenli parola doğrulama |

Bootstrap, jQuery ve takvim dosyaları uygulamanın kendi klasöründen yüklenir. Arayüzdeki renkler, yazı biçimleri ve menü düzeni özel CSS kurallarıyla belirlenmiştir.

## 4. MVC mimarisi

Controller gelen isteği karşılar, kullanıcı yetkisini ve form doğrulamasını uygular, EF üzerinden veriyi alır/değiştirir ve uygun görünümü seçer. Model sınıfları DB tablolarından üretilmiştir. Form ve ekran verileri ViewModel sınıflarıyla sınırlandırılır. Razor View'lar HTML çıktısını oluşturur.

![MVC ve AJAX istek akışı](assets/mvc-ajax-akisi.png)

| Sorumluluk | Örnek dosya |
|---|---|
| İstek ve iş akışı | `Controllers/ChargesController.cs` |
| DB entity | `Models/Charge.cs` |
| EF veri erişimi/eşleme | `Data/PapyonDbContext.cs` |
| Form validasyonu | `ViewModels/Forms.cs` içindeki ChargeForm |
| Ekrana özel veri | `ViewModels/Pages.cs` içindeki ChargeRow |
| HTML tablo | `Views/Charges/_Rows.cshtml` |
| Tarayıcı etkileşimi | `wwwroot/js/site.js` |

`Program.cs`, DbContext ve PasswordHasher gibi bağımlılıkları DI sistemine kaydeder. HTTP hattında routing, authentication ve authorization sıralanır. Giriş gereksinimi genel policy ile uygulanır; login/register gibi gerekli ekranlar açıkça anonim erişime açılır.

## 5. Veritabanı (DB) şeması ve Database First

Veritabanı PostgreSQL üzerinde SQL komutlarıyla oluşturulmuştur. Tablolar, alanlar ve ilişkiler `database/schema.sql` dosyasında tanımlıdır. Daha sonra Entity Framework Core ile mevcut veritabanından model sınıfları ve `PapyonDbContext` üretilmiştir. Bu yaklaşım Database First olarak adlandırılır.

![Veritabanı tabloları ve ilişkileri](assets/veritabani-iliskileri.png)

Şema beş tablodan oluşur. Çizimde PK birincil anahtarı, FK başka tablodaki kayda bağlantıyı, 1:N ise bire-çok ilişkiyi gösterir. Örneğin bir dairenin birçok aidatı ve bir aidatın birden fazla kısmi ödemesi olabilir. Uygulamanın kullandığı gerçek SQL şeması `database/schema.sql` dosyasındadır.

| Tablo | Görevi | İlişki |
|---|---|---|
| Apartments | Daire bilgileri | Bir dairenin birden çok sakini/aidatı olabilir |
| AppUsers | Hesap, parola hash'i, rol ve daire ataması | ApartmentId isteğe bağlı; duyuru/ödeme kaydına kullanıcı bağlantısı |
| Charges | Daireye dönemsel aidat tahakkuku | Daireye bağlı; birden çok ödeme olabilir |
| Payments | Tahsilat kayıtları | Aidata ve kaydı giren kullanıcıya bağlı |
| Announcements | Ortak duyurular | Yayınlayan kullanıcıya bağlı |

Daire numarası ve e-posta benzersizdir. Aynı daire ve dönem için ikinci aidat açılamaz. Tutarlar pozitif `numeric(12,2)` olarak saklanır. Dönem ayın ilk günüyle temsil edilir. Bağlı kayıtların yanlışlıkla silinmesini önlemek için yabancı anahtarlarda RESTRICT kuralı kullanılır. Her ödemenin `RequestId` değeri de benzersizdir.

## 6. CRUD ve finansal iş kuralları

Daire, aidat ve duyuru kaynaklarında oluşturma, listeleme/okuma, güncelleme ve silme işlemleri vardır. Controller ilgili entity'yi `FindAsync` veya LINQ sorgusuyla alır. Eklemede `Add`, silmede `Remove`, güncellemede alan atamaları yapılır. Gerçek SQL yazması `SaveChangesAsync` ile gerçekleşir.

Finansal geçmişi korumak için ödeme eklenmiş aidat düzenlenemez veya silinemez. Sakini ya da aidatı bulunan daire de silinemez. Ödeme kayıtları uygulama üzerinden sonradan değiştirilmez.

Bakiye ayrı bir kolon olarak saklanmaz: **aidat tutarı − ödeme toplamı** olarak hesaplanır. Kısmi ödeme desteklenir. Ödeme tutarı kalan borcu aşamaz; tarih bugün veya geçmiş bir gün olmalıdır. Aynı form RequestId'si yeniden gönderildiğinde ikinci ödeme oluşmaz. İki farklı formun eşzamanlı fazla ödeme girişine karşı bakiye kontrolü serializable transaction içinde yapılır; çakışma halinde kullanıcıya yeniden kontrol mesajı gösterilir.

Türkçe para girişi `TurkishMoneyBinder` ile tek anlamlı biçime sınırlandırılmıştır: `1250,50` veya `1250`. Binlik ayırıcı, nokta ve ikiden fazla ondalık kabul edilmez. Tutar C#'ta decimal, DB'de numeric olarak saklanır.

### 6.1 Sakinin kartla ödeme akışı

Sakin, aidat listesindeki “Ödeme yap” bağlantısından kart formuna ulaşır. Formda kart bilgileri, aidat tutarı, önceki ödemeler ve kalan borç gösterilir. Kullanıcı tutarı değiştirdiğinde ödeme sonrasında kalacak borç da ekranda güncellenir.

Form gönderildiğinde sunucu, aidatın kullanıcının dairesine ait olduğunu ve tutarın kalan borcu aşmadığını kontrol eder. Uygun ödeme `Payments` tablosuna kaydedilir; işlem tarihi ve ödemeyi yapan kullanıcı sunucuda belirlenir. Örneğin 1.250,00 TL aidata 500,00 TL ödeme eklenirse kalan borç 750,00 TL olur. Bu tutar aidat listesine, detay sayfasına ve genel bakış ekranına yansır.

Kart numarası ve güvenlik kodu veritabanında tutulmaz. Kart formu banka bağlantısı olmadan ödeme kaydı oluşturur; gerçek para transferi yapılmaz.

## 7. JavaScript, DOM, jQuery ve AJAX kullanımı

JavaScript, menünün açılıp kapanması, silme onayı ve form alanlarının güncellenmesi için kullanılır. Silme işleminde kullanıcıdan onay alınır; işlem iptal edildiğinde form gönderilmez.

Kart formunda JavaScript kart numarasını/tarihi biçimlendirir, kart önizlemesini ve ödeme sonrası bakiyeyi DOM üzerinden günceller; bakiye sunucuda yeniden denetlenir. Kart ödemesi normal MVC POST kullanır.

jQuery, aidat filtre formunu seçmek, submit olayını dinlemek, form alanlarını serialize etmek, durum yazısını ve tablo HTML'ini değiştirmek için kullanılmıştır. AJAX akışı şöyledir:

1. Aidatlar ekranında dönem/durum seçilir ve Filtrele'ye basılır.
2. `site.js` tam sayfa gönderimini durdurur ve `$.ajax` ile GET `/Charges` isteği gönderir.
3. Controller aynı kimlik/daire yetki filtresini uygular, aidatları ve ödeme toplamlarını alır.
4. `X-Requested-With: XMLHttpRequest` başlığına göre `_Rows.cshtml` partial çıktısını döndürür.
5. jQuery yalnız `#charge-results` alanını yeniler; yükleniyor, hata ve boş sonuç durumlarını yönetir.

AJAX yanıtı bu projede JSON/XML değil HTML tablosudur. `pending` filtresi kısmi ödemeler dahil borcu kalanları, `partial` kısmi ödenenleri, `paid` bakiyesi sıfır olanları gösterir. AJAX isteği sunucu yetkilerini atlamaz.

## 8. Arayüz ve Bootstrap

Dönem ve gün seçiminde Flatpickr'ın Türkçe dil dosyası kullanılır; masaüstü ve mobilde takvim Pazartesi ile başlar. Tarayıcı İngilizce olsa da ay/gün adları Türkçedir. Kullanıcı “Aralık 2026” ve “15.12.2026” görürken sunucuya sırasıyla `2026-12` ve `2026-12-15` gönderilir.

Bootstrap'ın grid, kart, buton, form, alert, badge ve responsive tablo sınıfları ortak görünüm sağlar. Papyon'a özgü renk, tipografi, menü ve boşluklar `site.css` ile tanımlanır. Razor ekranlarında gerçek label/input bağlantıları, klavye odağı, içeriğe atlama ve anlaşılır hata mesajları bulunur.

Uygulamanın giriş, genel bakış, aidat listesi ve ödeme ekranları aşağıda gösterilmiştir. Ekran düzeni masaüstünde geniş alana yayılırken mobil görünümde alanlar alt alta yerleşir.

### 8.1 Giriş ekranı

Kullanıcı e-posta ve parolasıyla oturum açar. Başarılı girişten sonra menü ve erişilebilen kayıtlar kullanıcının rolüne göre belirlenir.

![Papyon giriş ekranı](screenshots/01-giris-masaustu.png)

### 8.2 Yönetici genel bakış

Başlangıç örneğinde sekiz daire, iki sakin hesabı ve tüm dönemlerde toplam 10.000,00 TL tahakkuk vardır. Yönetici hesabı sakin hesabı sayısına dahil değildir.

![Yönetici genel bakış ekranı](screenshots/02-yonetici-genel-bakis.png)

### 8.3 AJAX ile aidat listesi

Dönem ve ödeme durumu filtreleri yalnız tabloyu yeniler. Aidat, ödenen tutar, kalan borç ve ödeme durumu aynı satırda izlenir.

![Aidat listesi ve filtre alanı](screenshots/03-aidatlar-ajax.png)

### 8.4 Türkçe form doğrulaması

Geçersiz tutar gönderildiğinde sunucu kaydı reddeder ve ilgili alanın yanında Türkçe hata mesajı gösterir.

![Geçersiz tutar için Türkçe sunucu doğrulaması](screenshots/06-turkce-dogrulama.png)

### 8.5 Mobil tahsilat kaydı ekranı

Yönetici ödeme tutarı, ödeme tarihi ve not girerek tahsilatı kaydeder. Mobil görünümde alanlar tek sütunda düzenlenir. Bu ekran yöneticinin manuel tahsilat ekranıdır; sakinin kartla ödeme akışı 6.1 bölümünde açıklanmıştır.

![390 piksel mobil görünümde yöneticinin tahsilat formu](screenshots/13-mobil-odeme-formu-viewport.png)

### 8.6 Yeni aidat tanımlama

Yönetici genel bakış ekranındaki “Aidat tanımla” düğmesine tıkladığında aidat ekleme formu açılır. Daire, dönem, tutar, son ödeme tarihi ve açıklama girilir. “Aidatı kaydet” düğmesiyle kayıt tamamlanır ve aidat listesine dönülür.

![Yöneticinin yeni aidat tanımlama formu](screenshots/12-aidat-formu.png)

### 8.7 Filtre sonucunda kayıt bulunmaması

Aidatlar ekranında dönem seçilip “Filtrele” düğmesine basıldığında tablo seçilen döneme göre yenilenir. Seçilen dönemde aidat yoksa kayıt sayısı sıfır olur ve tabloda açıklama gösterilir. “Temizle” bağlantısıyla filtre kaldırılır.

![Seçilen dönemde aidat bulunmadığında gösterilen ekran](screenshots/04-bos-sonuc.png)

### 8.8 Mobil genel bakış

Telefonda giriş yapıldığında aynı genel bakış ekranı dar ekrana uyarlanır. Bilgi kutuları alt alta yerleşir. Sol üstteki menü düğmesiyle aidat, daire, sakin ve duyuru sayfalarına ulaşılır; menüdeki seçenekler kullanıcının rolüne göre belirlenir.

![Mobil görünümde yönetici genel bakış ekranı](screenshots/08-mobil-genel-bakis-viewport.png)

## 9. Kimlik doğrulama ve yetkilendirme

Tam Identity UI/şeması yerine önceden SQL ile tasarlanan AppUsers tablosu kullanılmıştır. Cookie authentication yerleşik ASP.NET Core bileşeni; parola hash'i Microsoft PasswordHasher bileşenidir. Parola düz metin saklanmaz. Login başarılıysa kullanıcı id/ad/rol claim'leriyle korumalı oturum cookie'si oluşturulur.

Yönetici işlemleri `[Authorize(Roles="Manager")]` ile korunur. Sakin finansal sorguları `PapyonController.AccessibleCharges` içinde DB'deki güncel daire atamasına göre sınırlandırılır. Menülerin gizlenmesi tek güvenlik kontrolü değildir. Başka aidat id'siyle detay isteme 404; yönetici ekranına sakin erişimi yetkisiz sonucuna gider.

POST'larda global antiforgery kontrolü vardır. Silme ve logout GET ile yapılmaz. Login returnUrl yalnız yerel URL ise kabul edilir. Duyuru metni Razor tarafından encode edilir; kullanıcı HTML/JavaScript'i çalıştırılmaz. Kayıt ViewModel'inde rol/daire olmadığı için istemciden gönderilen yönetici veya daire değerlerine güvenilmez.

## 10. Uygulamanın kontrolü

Giriş ve kayıt işlemleri, daire yönetimi, aidat oluşturma, ödeme kaydı ve duyuru işlemleri kontrol edilmiştir. Yönetici ve sakin hesaplarıyla erişim sınırları denenmiş; hatalı tutar, tekrarlanan kayıt ve fazla ödeme durumlarında işlemin reddedildiği görülmüştür.

| İşlem | Sonuç |
|---|---|
| Yanlış parola ile giriş | Oturum açılmaz ve hata mesajı gösterilir. |
| Yeni kullanıcı kaydı | Hesap sakin rolüyle oluşturulur; daire atamasını yönetici yapar. |
| Başka dairenin aidatına erişim | Kayıt kullanıcıya gösterilmez. |
| Aynı daire ve döneme ikinci aidat ekleme | Kayıt reddedilir. |
| Kısmi ödeme | Ödeme kaydedilir, kalan borç azalır. |
| Kalan borcu aşan ödeme | İşlem reddedilir ve bakiye korunur. |
| Aynı ödeme formunu tekrar gönderme | İkinci ödeme kaydı oluşmaz. |
| Aidatları filtreleme | Dönem ve ödeme durumuna göre tablo güncellenir. |
| Ödeme geçmişi olan aidatı silme | Finansal geçmiş korunduğu için silme işlemi yapılmaz. |

Mobil görünümde menü, tablolar ve form alanları da incelenmiştir. Gerekli alanlar boş bırakıldığında ve hatalı değer girildiğinde Türkçe uyarılar gösterilir.

## 11. Kurulum ve çalıştırma

Kaynak kod GitHub'daki `huseyintyilmaz/papyon` deposundan alınır. Docker ve Compose kurulu bilgisayarda proje klasöründe `docker compose up --build -d` komutu çalıştırılır. PostgreSQL başlatılır, SQL dosyasından tablolar oluşturulur ve örnek kayıtlar eklenir. Ardından uygulama `http://localhost:5080` adresinden açılır.

Ayrıntılı kurulum adımları, çalıştırma komutları ve örnek kullanıcı hesapları GitHub deposundaki [README.md](https://github.com/huseyintyilmaz/papyon/blob/main/README.md) dosyasında açıklanmıştır.

Veritabanı bağlantısı `ConnectionStrings__Papyon` ayarından okunur. Docker kurulumunda veritabanı servisi `db`, veritabanı adı `papyon` olur. Kayıtlar kalıcı Docker volume'ünde saklanır. Durdurmak için `docker compose down` kullanılır; bu komut veritabanı kayıtlarını silmez.

.NET 10 SDK ve PostgreSQL 15 doğrudan kuruluysa `bash scripts/setup.sh` ve `bash scripts/start.sh` komutlarıyla da çalıştırılabilir.

## 12. Sonuç

Papyon, apartmanın daire, aidat, ödeme ve duyuru bilgilerinin tek bir uygulamada takip edilmesini sağlar. Yönetici apartmanın tüm kayıtlarına ulaşabilirken sakinler yalnız kendi dairelerinin finansal bilgilerini görür. Kısmi ödeme desteği ve güncel bakiye hesabı aidat takibini kolaylaştırır. Dönem ve ödeme durumu filtreleri sayesinde ilgili kayıtlara daha hızlı ulaşılır.

Uygulama tek apartman için hazırlanmıştır. İlerleyen çalışmalarda birden fazla apartmanın yönetilmesi, banka entegrasyonu ve geçmiş kiracı dönemlerinin ayrı izlenmesi gibi özellikler eklenebilir.

## 13. Kaynaklar

- [Papyon kaynak kodu](https://github.com/huseyintyilmaz/papyon)
- [ASP.NET Core MVC belgeleri](https://learn.microsoft.com/en-us/aspnet/core/mvc/overview?view=aspnetcore-10.0)
- [EF Core reverse engineering](https://learn.microsoft.com/en-us/ef/core/managing-schemas/scaffolding/)
- [ASP.NET Core cookie authentication](https://learn.microsoft.com/en-us/aspnet/core/security/authentication/cookie?view=aspnetcore-10.0)
- [Npgsql EF Core](https://www.npgsql.org/efcore/)
- [Bootstrap](https://getbootstrap.com/docs/5.3/getting-started/introduction/)
- [jQuery.ajax](https://api.jquery.com/jQuery.ajax/)
