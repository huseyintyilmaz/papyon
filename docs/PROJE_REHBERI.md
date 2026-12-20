# Papyon'u Anlayarak Kullanma ve Anlatma Rehberi

**Proje Apartman Yönetimi · ASP.NET Core MVC · Başlangıç düzeyi**

Bu rehber .NET bildiğinizi varsaymaz. Amacı yalnız uygulamayı açtırmak değil; ekranda yaptığınız işlemin hangi dosyaya gittiğini, verinin nerede okunduğunu/değiştiğini ve sonucu nasıl gördüğünüzü açıklamaktır. Örnekler bu klasördeki gerçek Papyon koduna dayanır.

İlk turda 1–5. bölümleri okuyup uygulamaya giriş yapın. İkinci turda 6–15. bölümlerle kodu izleyin. Son turda demo senaryosunu uygulayın ve soru-cevap bölümünü kendi cümlelerinizle anlatın. Ezberlemek yerine bir aidatın oluşturulmasını baştan sona izlemek yeterli bir başlangıçtır.

## 1. Papyon tam olarak ne yapıyor?

Papyon tek bir apartmanın dairelerini, sakinlerini, aidatlarını, ödeme kayıtlarını ve duyurularını takip eder. Yönetici manuel tahsilat girer; sakin kart formuyla kendi aidatını öder. Kart akışı banka çağrısı yapmadan ödeme kaydı oluşturur ve kalan borcu azaltır.

İki rol vardır:

| Rol | Yapabildikleri |
|---|---|
| Yönetici (`Manager`) | Daire oluşturma/düzenleme/silme; sakine daire atama; aidat oluşturma/düzenleme/silme; ödeme kaydetme; duyuru yönetimi; tüm apartmanı görme |
| Sakin (`Resident`) | Atandığı dairenin aidat ve ödeme geçmişini görme, kartla kısmi/tam ödeme yapma; ortak duyuruları okuma |

Yeni kayıtta rol her zaman `Resident`, daire başlangıçta boştur. Kullanıcı formdan kendisine yönetici rolü veya başka bir daire atayamaz. Yönetici, **Sakinler → Daire ata** ekranından eşleştirme yapar. Birden fazla sakin aynı daireye atanabilir. Daireye atanan sakin o dairenin tüm dönemlerini görür; tarihsel kiracı/taşınma dönemleri bu basit modelde tutulmaz.

## 2. Önce çalıştıralım

Terminalde proje klasörünü açın. Bu bilgisayardaki örnek yol:

```bash
cd /Users/hyilmaz/Documents/ChatGPT/Papyon
bash scripts/setup.sh
bash scripts/start.sh
```

Tarayıcıda `http://localhost:5080` açın. İlk komut paketleri indirir, yalnız Papyon'a ait yerel veritabanını açar, SQL şemasını uygular, derler ve eksik demo verilerini ekler. İkinci komut web uygulamasını çalıştırır. Sonraki açılışlarda `start.sh` yeterlidir. SDK yoksa önce `bash scripts/install-sdk.sh` kullanın. PostgreSQL araçlarının kurulumu ve yol ayarı kökteki README'dedir.

`start.sh` terminalini açık bırakın; Ctrl+C uygulamayı durdurur. Veritabanı ayrı bir süreçtir. Gerekirse `bash scripts/stop-db.sh` ile yalnız Papyon veritabanını durdurun. Başka PostgreSQL servisleri kapatılmaz.

| Demo e-posta | Rol | Parola |
|---|---|---|
| `yonetici@papyon.test` | Yönetici | `Papyon123!` |
| `sakin@papyon.test` | Sakin; başlangıçta Daire 1 | `Papyon123!` |
| `diger@papyon.test` | Daire 2 sakini | `Papyon123!` |

Bunlar yalnız yerel örnek hesaplardır. İlk veriler: 8 daire, her daireye Aralık 2026 için 1.250,00 TL aidat, 1 duyuru, ödeme kaydı yok. Dashboard tutarları tüm dönemlerin toplamıdır. Yeni veriler ekledikçe sayılar doğal olarak değişir; setup var olan kayıtları sıfırlamaz.

## 3. C#, .NET ve ASP.NET Core aynı şey mi?

Hayır; birlikte çalışan farklı parçalardır.

| Terim | Basit açıklama | Papyon'daki karşılığı |
|---|---|---|
| C# | Kod yazdığımız dil | `ChargesController.cs` içindeki sınıf ve metotlar |
| .NET | C# kodunu derlemek/çalıştırmak için platform ve temel kütüphaneler | .NET 10 SDK ve çalışma zamanı |
| ASP.NET Core | .NET üzerinde web isteği almayı sağlayan web altyapısı | `Program.cs`, routing, authentication |
| MVC | Uygulamayı sorumluluklarına göre ayıran tasarım kalıbı | Model, View, Controller |
| Razor | HTML içine C# ile veri yerleştirmeyi sağlayan görünüm sistemi | `.cshtml` dosyaları |
| Flatpickr | Tarayıcı dilinden bağımsız Türkçe tarih ve ay seçimi sağlayan arayüz kütüphanesi | `site.js` ve yerel `lib/flatpickr/` dosyaları |
| EF Core | C# nesneleriyle veritabanına erişmemizi sağlayan araç | `PapyonDbContext`, LINQ, `SaveChangesAsync` |
| Npgsql | EF Core'un PostgreSQL ile konuşmasını sağlayan sağlayıcı | Projedeki `Npgsql.EntityFrameworkCore.PostgreSQL` paketi |

Bir benzetme: C# konuştuğumuz dil, .NET çalışma ortamı, ASP.NET Core web işini yapan altyapı, MVC de işleri kimin üstleneceğini belirleyen düzendir. Bunların hiçbiri tek başına ekran tasarımı değildir; ekranın görsel kısmında HTML/CSS ve Bootstrap kullanıyoruz.

`src/Papyon/Papyon.csproj` projenin kimlik ve paket dosyasıdır. `TargetFramework` değeri `net10.0` olduğu için .NET 10 hedeflenir. Npgsql sağlayıcısı 10.0.3, EF Core Runtime/Design ve `dotnet-ef` aracı 10.0.4 olarak doğrulandı. `packages.lock.json` indirilen bağımlılıkları kaydeder; `.config/dotnet-tools.json` EF aracını sabitler. SDK sürüm politikası `global.json` içindedir.

## 4. Hangi dosyayı ne için açacağım?

Yollar, proje köküne göre verilmiştir. Rider'da soldaki proje ağacından bu dosyalara ulaşabilirsiniz.

| Yol | Görevi |
|---|---|
| `Papyon.slnx` | IDE'de açılabilen çözüm; Papyon projesini içerir |
| `src/Papyon/Program.cs` | Uygulamanın başlangıcı, servis ve HTTP hattı ayarları |
| `src/Papyon/Controllers/` | Gelen isteği karşılayan ve işlemi yöneten C# dosyaları |
| `src/Papyon/Models/` | PostgreSQL tablolarından üretilen 5 entity sınıfı |
| `src/Papyon/Data/PapyonDbContext.cs` | EF'nin tabloları ve ilişkileri tanıdığı, DB'den üretilen context |
| `src/Papyon/ViewModels/Forms.cs` | Form alanları ve sunucu validasyon kuralları |
| `src/Papyon/ViewModels/Pages.cs` | Ekrana özel veri paketleri ve hesaplanan bakiye/durum |
| `src/Papyon/ViewModels/ErrorViewModel.cs` | Hata ekranının takip numarası; DB tablosu değildir |
| `src/Papyon/Views/` | Razor HTML ekranları |
| `src/Papyon/Services/TurkishMoneyBinder.cs` | Virgüllü para girişini tek anlamlı decimal değere çevirir |
| `src/Papyon/Services/DemoSeeder.cs` | Açık kurulum komutunda demo kayıtlarını ekler |
| `src/Papyon/wwwroot/css/site.css` | Papyon'un özel renk, boşluk ve yerleşim kuralları |
| `src/Papyon/wwwroot/js/site.js` | DOM etkileşimi ve jQuery/AJAX aidat filtresi |
| `src/Papyon/wwwroot/lib/` | Yerel Bootstrap, jQuery, Flatpickr dosyaları ve lisansları |
| `database/schema.sql` | Önce tasarlanan veritabanı tabloları ve kısıtları |
| `scripts/` | Kurulum, çalıştırma, kapatma ve yeniden model üretme |
| `tests/` | Geliştiricinin gerçek HTTP/DB kontrolleri |
| `docs/` | Bu rehber, rapor metni, tasarım ve doğrulama kayıtları |
| `.local/` | Yalnız bu cihazın yerel DB dosyaları/logları; Git/ZIP dışında |

`bin/` ve `obj/` kaynak kod değildir; derleyicinin ürettiği dosyalardır. Düzenlenmezler ve kaynak pakete konmazlar. PDF/HTML belgeleri `docs/`, teslim ZIP paketleri `output/` altında bulunur.

## 5. MVC mantığı: bir sayfa nasıl oluşuyor?

Tarayıcı `/Charges` adresini ister. ASP.NET routing bu adresi `ChargesController.Index` metoduna yönlendirir. Controller veritabanından kullanıcının görmesine izin verilen aidatları alır. Veriyi `ChargesPage` içine koyar. `Views/Charges/Index.cshtml` bu veriyi HTML tablosuna dönüştürür. Tarayıcı HTML'i, CSS'yi ve JavaScript'i gösterir.

![Papyon MVC ve AJAX akışı](assets/mvc-ajax-akisi.png)

| MVC parçası | Papyon örneği | Sorumluluğu |
|---|---|---|
| Model | `Models/Charge.cs` ve ilgili veri/iş kuralları | Aidatın hangi verileri tuttuğu |
| View | `Views/Charges/Index.cshtml`, `_Rows.cshtml` | Verinin HTML olarak gösterilmesi |
| Controller | `Controllers/ChargesController.cs` | İsteği karşılama, yetki/validasyon ve DB işlemini yönetme |

Bu küçük ödevde iş kuralları kısa controller metotları içinde tutuldu. Ayrı bir servis/repository katmanı yalnız isim olsun diye eklenmedi. EF DbContext veri erişim görevini zaten üstleniyor. Proje büyürse ortaklaşan karmaşık kurallar servis sınıflarına taşınabilir; şu an kodun izlenebilir olması önceliklidir.

## 6. Model, ViewModel ve View farkı

`Charge` veritabanındaki `Charges` tablosunun C# karşılığıdır. `ChargeForm` ise aidat formunda hangi alanların kabul edileceğini söyler. `ChargeRow`, liste ekranının ihtiyacı olan daire numarası, ödenen ve kalan tutarı bir arada taşır. `Index.cshtml` bunları HTML'e yazar.

Neden doğrudan DB modelini forma bağlamadık? Kullanıcının göndermemesi gereken alanları sınırlamak için. Örneğin `RegisterForm` içinde `Role`, `ApartmentId` ve `PasswordHash` yoktur. Kullanıcı HTTP isteğine bu alanları eklese bile kayıt metodu yalnız izin verilen alanları kullanır; rolü sunucuda `Resident` yapar, daireyi boş bırakır ve hash'i kendisi hesaplar.

`ViewModels/Pages.cs` içindeki `ChargeRow.Balance`, `Amount - Paid` hesaplar. `Status` kalan ve ödenen tutara göre `Ödendi`, `Kısmi ödendi`, `Ödenmedi` döndürür. Bu iki değer DB'de ikinci bir kopya olarak saklanmaz. Böylece ödeme kaydedildiğinde tutarsız bir bakiye alanını ayrıca güncellemek gerekmez.

## 7. Biraz C# okuyalım

Bu bölümde yalnız Papyon kodunu anlayacak kadar söz dizimi vardır.

```csharp
public class ChargesController(PapyonDbContext db)
    : PapyonController(db)
```

`class` bir sınıf tanımlar. `public` dışarıdan erişilebildiğini söyler. Parantez içindeki `PapyonDbContext db` sınıf oluşturulurken gereken bağımlılıktır; bu kısa yazıma primary constructor denir. `: PapyonController(db)` ortak base controller'dan özellik ve metotları aldığını söyler. ASP.NET, DB context'i DI aracılığıyla verir; controller içinde bağlantı nesnesi üreten dağınık kod yazmayız.

```csharp
var item = await Db.Charges.FindAsync(id);
```

`var`, değişken tipini derleyicinin sağdaki ifadeden çıkarmasıdır; değişken tipsiz olmaz. `item` bir `Charge` veya kayıt yoksa `null` olur. `await` DB işlemi tamamlanana kadar sonucu bekler; beklerken sunucu thread'ini gereksiz yere bloke etmemeye yardımcı olur. İlgili metot `async` işaretlenir ve `Task<IActionResult>` döndürür: ileride tamamlanacak bir web yanıtı.

```csharp
if (item == null)
{
    return NotFound();
}
```

`if` koşul kontrolüdür. `null`, bir nesnenin bulunmadığını anlatır. `return` o metodu bitirip sonucu döndürür. `NotFound()` HTTP 404 yanıtıdır. `View(form)` bir Razor ekranı üretir; `RedirectToAction(...)` tarayıcıyı başka GET adresine yönlendirir.

`int? ApartmentId` ifadesindeki `?`, daire numarasının boş olabileceğini söyler. Yeni kayıt henüz daireye atanmamıştır. `string? Note` notun isteğe bağlı olduğunu anlatır. Entity dosyalarındaki `null!` ise scaffolder'ın derleyiciye yaptığı nullability açıklamasıdır; DB'de `NOT NULL` kuralı yine geçerlidir.

```csharp
[Authorize(Roles = "Manager")]
[HttpPost]
```

Köşeli parantezli ifadeler attribute'tur: sınıf veya metot hakkında altyapıya kural bildirir. Burada yalnız yöneticinin POST isteğiyle çalıştırabileceği bir işlem tanımlanır. `[Required]`, `[StringLength]`, `[Range]` de form verisi üzerinde validasyon kurallarıdır.

`IQueryable<Charge>` henüz çalıştırılmamış, üzerine filtre eklenebilen bir DB sorgusudur. `Where` koşul ekler, `Select` hangi alanların alınacağını seçer, `OrderBy` sıralar. `ToListAsync` çağrıldığında EF sorguyu SQL'e çevirir ve PostgreSQL'e gönderir. Buna LINQ denir. `AsNoTracking` yalnız okunacak sonuçlar için EF'nin değişiklik takibi yapmasını önler.

## 8. Program.cs neden önemli?

`Program.cs` başlangıç noktasıdır. Üst bölüm servisleri kaydeder, alt bölüm HTTP isteklerinin hangi sırayla işleneceğini belirler.

| Kod / çağrı | Ne yapıyor? |
|---|---|
| `WebApplication.CreateBuilder(args)` | Ayarları, loglama altyapısını ve uygulama kurucusunu hazırlar |
| `AddDbContext<PapyonDbContext>` | Her isteğe uygun yaşam süresiyle PostgreSQL veri erişimini kaydeder |
| `UseNpgsql(...)` | EF'ye PostgreSQL sağlayıcısını ve bağlantı ayarını verir |
| `AddScoped<IPasswordHasher<AppUser>, PasswordHasher<AppUser>>` | Parolayı güvenli biçimde hash'leyen Microsoft bileşenini kullanıma açar |
| `AddControllersWithViews` | MVC controller ve Razor View desteğini ekler |
| `AutoValidateAntiforgeryTokenAttribute` | POST gibi veri değiştiren isteklerde CSRF token kontrolünü genel kural yapar |
| `AddAuthentication(...).AddCookie(...)` | Giriş oturumunun korumalı cookie ile taşınmasını sağlar |
| `OnValidatePrincipal` | Her istekte kullanıcı hâlâ mevcut mu/rolü aynı mı kontrol eder |
| `AddAuthorization` ve `FallbackPolicy` | Açıkça anonim izin verilmeyen dinamik sayfalarda giriş zorunluluğu oluşturur |
| `builder.Build()` | Kayıtlı ayarlardan uygulamayı kurar |
| `--seed-demo` koşulu | Açık kurulum komutunda demo kayıtlarını ekleyip web sunucusunu açmadan çıkar |
| `UseExceptionHandler` | Beklenmeyen hatada kullanıcıya kod/stack trace yerine sade hata ekranı gösterir |
| `UseRequestLocalization` | Sunucu kültürünü `tr-TR` olarak belirler |
| `UseStaticFiles` | CSS, JS ve logo gibi `wwwroot` dosyalarını sunar |
| `UseRouting` | URL'nin hangi controller/action'a gideceğini belirler |
| `UseAuthentication` | Cookie'den kullanıcının kimliğini çıkarır |
| `UseAuthorization` | O kimlikle işlemin yapılmasına izin var mı kontrol eder |
| `MapControllerRoute` | Varsayılan adres kalıbını tanımlar |
| `app.Run()` | HTTP sunucusunu çalıştırır ve istek bekler |

Sıra önemlidir: önce kimlik bilinmeli, sonra yetki kontrolü yapılmalıdır. Varsayılan route `{controller=Home}/{action=Index}/{id?}` şeklindedir. Bu nedenle `/Charges/Details/5`, `ChargesController.Details(5)` demektir. `/` ise `HomeController.Index` olur.

`appsettings.json` burada log seviyeleri gibi ortak ayarları taşır. Bağlantı `ConnectionStrings__Papyon` ortam değişkeninden alınır. İki alt çizgi, .NET ayar hiyerarşisinde `ConnectionStrings:Papyon` anahtarına karşılık gelir. .NET'in `.env` dosyalarını kendiliğinden okuduğu varsayılmadı; script veya launch profili ortam değişkenini açıkça verir.

## 9. Veritabanını nasıl tasarladık?

Şemanın kaynağı `database/schema.sql` dosyasıdır. DB'deki tablolar İngilizce teknik isimlere, ekranlar Türkçe kullanıcı metinlerine sahiptir.

![Papyon veritabanı ilişkileri](assets/veritabani-iliskileri.png)

| Tablo | Ne saklıyor? | Önemli alanlar |
|---|---|---|
| `Apartments` | Daire bilgileri | Id, Number, Floor, OwnerName |
| `AppUsers` | Hesaplar ve atandıkları daire | FullName, Email, PasswordHash, Role, ApartmentId |
| `Charges` | Daireye ait dönemsel aidat | ApartmentId, Period, Amount, DueDate, Description |
| `Payments` | Aidat için alınan ödemeler | ChargeId, Amount, PaidOn, RecordedById, RequestId |
| `Announcements` | Ortak duyurular | Title, Body, PublishedAt, AuthorId |

Her tabloda `Id` birincil anahtardır (primary key): o kaydın benzersiz numarası. `Payments.ChargeId` bir foreign key'dir: ödemenin hangi aidata ait olduğunu söyler. Bir dairenin birçok aidatı; bir aidatın birçok ödemesi olabilir. Kısmi ödeme için ayrı bir özel tablo gerekmez; aynı aidata iki ödeme satırı eklenebilir.

`AppUsers.ApartmentId` boş olabilir. Yönetici de teknik olarak kullanıcıdır ama daireye atanmak zorunda değildir. Duyurunun `AuthorId` alanı yayınlayan yöneticiye, ödemenin `RecordedById` alanı manuel tahsilatı giren yöneticiye veya kartla ödeme yapan sakine gider.

SQL kısıtları:

- Daire numarası ve normalize edilerek kaydedilen e-posta benzersizdir.
- Aynı daire ve dönem için ikinci aidat oluşturulamaz (`ApartmentId, Period` unique).
- Aidat ve ödeme tutarı pozitiftir; `numeric(12,2)` iki ondalık basamaklı para tutarını saklar.
- Dönem ayın ilk günüdür. Örneğin Aralık 2026 DB'de `2026-12-01` olur.
- Role yalnız `Manager` veya `Resident` olabilir.
- İlişkili finansal/kullanıcı kayıtlarını kazara silmemek için foreign key'lerde `RESTRICT` kullanılır.
- Ödeme `RequestId` değeri benzersizdir; aynı form tekrar gönderildiğinde ikinci tahsilat oluşmasını önler.

Kalan borcu aşmama kuralı tablolara tek bir basit CHECK olarak yazılamaz; birden fazla ödeme satırının toplamına bağlıdır. Papyon bu kuralı ödeme controller'ında transaction içinde denetler. SQL'deki pozitif tutar ve foreign key kontrolleri de ayrıca çalışır.

## 10. Database First ne demek, biz nasıl yaptık?

Database First: önce veritabanı tasarlanır ve gerçekten oluşturulur; sonra o şemadan C# entity ve context üretilir. Code First'te ise C# modellerinden şema oluşturma yaklaşımı vardır. Ödev Database First istediği için ikinci yol kullanılmadı.

Gerçek sıralama:

1. `database/schema.sql` yazıldı; tablolar, tipler, ilişkiler ve kısıtlar belirlendi.
2. Bu SQL izole PostgreSQL veritabanına uygulandı.
3. `scripts/scaffold.sh`, `dotnet ef dbcontext scaffold` çalıştırdı.
4. Araç DB'yi okuyup `Models/` altına 5 entity ve `Data/PapyonDbContext.cs` üretti.
5. Controller ve ViewModel'ler bu hazır şemaya göre yazıldı.
6. Yeniden scaffold sonucunun aynı olduğu SHA-256 karşılaştırmasıyla doğrulandı.

Asıl araç çağrısının özü:

```bash
dotnet ef dbcontext scaffold Name=ConnectionStrings:Papyon \
  Npgsql.EntityFrameworkCore.PostgreSQL \
  --project src/Papyon --context PapyonDbContext \
  --context-dir Data --output-dir Models \
  --no-onconfiguring --force
```

`Name=...`, bağlantı değerini yapılandırmadan alır; gerçek bağlantıyı komut satırında göstermeyiz. `--no-onconfiguring`, bağlantının üretilen C# içine yazılmasını önler. `--force`, üretilen dosyaları yeniden yazar; normal uygulama kullanımı için bu komutu çalıştırmanız gerekmez. El yazısı form kuralları `ViewModels` içinde tutulduğu için scaffold sırasında kaybolmaz.

`PapyonDbContext.OnModelCreating` içindeki eşlemeleri görmek Code First kullanıldığı anlamına gelmez. Bu metot scaffolder'ın mevcut DB şemasını C# tarafında tarif etmesidir. Uygulamada `Database.EnsureCreated`, `Database.Migrate` veya EF migration dosyaları yoktur. `DemoSeeder` şema değil yalnız örnek kayıt oluşturur.

Kanıt `docs/verification/database-first.json` içindedir: gerçek komutun exit kodu, önce/sonra aynı olma sonucu, 5 entity+DbContext hash'leri ve SQL şeması hash'i. `ErrorViewModel` el yazısı ekran modelidir; DB'den üretilenler listesinde yer almaz.

## 11. DB işlemlerini tam olarak nerede yapıyoruz?

`PapyonDbContext` veritabanına açılan kapıdır. `Db.Charges` aidat tablosunu temsil eden `DbSet<Charge>` koleksiyonudur; bellekteki sıradan liste değildir. Controller'a verilen `Db`, aynı HTTP isteği boyunca kullanılır.

| İşlem | Gerçek dosya/metot | DB tarafı |
|---|---|---|
| Kullanıcı kaydı | `AccountController.Register` POST | `AppUsers.Add`, `SaveChangesAsync` |
| Login kontrolü | `AccountController.Login` POST | E-posta ile `SingleOrDefaultAsync` |
| Dashboard toplamı | `HomeController.Index` | Yetkili aidatlar ve ödeme toplamı |
| Daire listesi | `ApartmentsController.Index` | `Apartments.ToListAsync` |
| Daire ekleme/düzenleme | `ApartmentsController.Edit` POST | Yeni entity veya bulunan kaydın alanlarını değiştirip save |
| Daire silme | `ApartmentsController.Delete` POST | İlişki kontrolü, `Remove`, save |
| Sakine daire atama | `ResidentsController.Edit` POST | Kullanıcının `ApartmentId` alanını değiştirme |
| Aidat listeleme/filtre | `ChargesController.Index`, `Rows` | Yetki/dönem sorgusu ve ödeme toplamı |
| Aidat detayı | `ChargesController.Details` | Aidat ve bağlı ödemeler |
| Aidat ekleme/düzenleme | `ChargesController.Edit` POST | Aidat alanlarını kaydetme |
| Ödeme kaydetme | `ChargesController.Pay` POST | Bakiye kontrolü + `Payments.Add` + save |
| Sakinin kartla ödemesi | `ChargesController.Checkout` POST | Daire/bakiye kontrolü + `Payments` ekleme |
| Duyuru yönetimi | `AnnouncementsController.Edit/Delete` POST | Duyuru ekleme/güncelleme/silme |

CRUD'un açılımı Create, Read, Update, Delete'tir. Örneğin dairede bunların dördü de vardır. Ödeme kaydı geçmişin korunması için kullanıcı arayüzünden güncellenmez/silinmez. Bu, uygulamada hiç CRUD olmadığı anlamına gelmez; daire, aidat ve duyuru kaynaklarında CRUD vardır. Aidatta ödeme varsa düzenleme/silme özellikle engellenir.

Bir C# nesnesinin alanını değiştirmek DB'ye hemen yazmaz. EF değişikliği izler; `await Db.SaveChangesAsync()` çağrısı SQL INSERT/UPDATE/DELETE işlemini gerçekleştirir. `FindAsync(id)` anahtardan kaydı bulur. Listelemede `Where`, `Select`, `Include`, `OrderBy` sorguyu kurar. EF/Npgsql değerleri SQL parametreleriyle taşır; uygulamada kullanıcı metni SQL'e elle birleştirilmez.

## 12. GET, POST ve Redirect ne işe yarıyor?

GET bilgi istemek/göstermek içindir. POST kayıt yapmak gibi veri değiştiren işler içindir. Örneğin `/Apartments/Edit/5` GET ekranı doldurur. Aynı controller'daki `Edit(ApartmentForm form)` POST, gönderilen alanları kontrol edip kaydeder.

| Kullanıcı hareketi | HTTP | Sonuç |
|---|---|---|
| Aidatlar sayfasını açmak | GET `/Charges` | Tam HTML sayfası |
| Formu göstermek | GET `/Charges/Edit` | Boş aidat formu |
| Kaydet'e basmak | POST `/Charges/Edit` | Validasyon veya DB'ye kayıt |
| Aidatı silmek | POST `/Charges/Delete/5` | Yetki/CSRF/geçmiş kontrolü ve silme |
| Filtrelemek | AJAX GET `/Charges?...` | Yalnız tablo HTML'i |

Başarılı POST'tan sonra controller genellikle `RedirectToAction` döndürür. Tarayıcı liste/detay sayfasını GET ile yeniden açar. Buna Post/Redirect/Get akışı denir. Sayfa yenilemede aynı formun tekrar gönderilmesini azaltır. Ödemede ayrıca `RequestId` ile tekrar kaydın önüne geçilir.

Geçersiz formda redirect yerine `View(form)` döneriz: kullanıcının girdiği değerler ve hata mesajları korunur. `ModelState.IsValid`, ViewModel kuralları ve model binding sonucu hata var mı denetler. Tarayıcıdaki `required` tek başına güvenlik değildir; HTTP isteği elle gönderilebildiği için sunucu her zaman yeniden kontrol eder.

## 13. Razor nedir, ekranlarda nasıl kullanılıyor?

Razor dosyaları `.cshtml` uzantılıdır. Çoğu içerik bildiğiniz HTML'dir; `@` ile C# verisi veya kontrol yapısı kullanılır.

```cshtml
@model List<ChargeRow>
@foreach (var item in Model)
{
    <td>@item.Balance.ToString("C2")</td>
}
```

`@model`, o görünümün beklediği veri tipini söyler. `Model`, controller'ın `View(...)` veya `PartialView(...)` ile gönderdiği veridir. `foreach` her aidat için bir satır üretir. `C2`, geçerli Türkçe kültüre göre iki ondalıklı para gösterimidir; saklanan numeric değer değişmez, yalnız ekrandaki yazım biçimi değişir.

`asp-controller`, `asp-action`, `asp-route-id` ve `asp-for` tag helper'dır. Örneğin `asp-action="Details" asp-route-id="5"` doğru URL'yi üretir. `asp-for="Amount"` input'un adını, id'sini ve değerini modelle eşleştirir. Label'daki `asp-for`, label ile input'u bağlar. POST form tag helper'ı antiforgery gizli alanını da üretir.

`Views/Shared/_Layout.cshtml` ortak sayfa iskeletidir: menü, hesap alanı, stiller, scriptler ve footer. `@RenderBody()` her ekranın içeriğini bu iskelete yerleştirir. `_ViewImports.cshtml` ortak namespace ve tag helper tanımlar. `_ViewStart.cshtml` varsayılan layout'u seçer. `_Rows.cshtml` ise yalnız aidat tablosunu üreten partial view'dır.

Razor `@item.Body` gibi metinleri HTML encode eder. Duyuruya `<script>` yazılması metin gösterir; JavaScript çalıştırmaz. Bu projede kullanıcı duyurusunu `Html.Raw` ile çalıştırmıyoruz.

## 14. Bootstrap nedir, nerede kullandık?

Bootstrap hazır CSS sınıfları ve bazı arayüz davranışları sağlayan bir kütüphanedir. İş mantığını, kullanıcı yetkisini veya DB bağlantısını yönetmez. Butonun görünümü, formun düzeni, tablo taşması ve mobil yerleşim gibi işleri kolaylaştırır.

| Sınıf / özellik | Papyon'da yaptığı iş |
|---|---|
| `btn`, `btn-primary`, `btn-outline-primary` | Kaydet, ekle, detay gibi butonların ortak görünümü |
| `form-control`, `form-select`, `form-label` | Form alanlarının tutarlı boyut/hiza/etiketi |
| `row`, `col-*`, `g-*` | Dashboard ve formların ekran genişliğine uyumlu yerleşimi |
| `card` | Özet, form ve duyuru kartları |
| `table`, `table-responsive` | Aidat/daire listeleri ve dar ekranda tablo kaydırma |
| `alert`, `text-danger` | Başarı/hata/uyarı mesajları |
| `badge` | Ödeme durumunun küçük etiketle gösterimi |

Ortak layout, `wwwroot/lib/bootstrap/dist/css/bootstrap.min.css` ve `bootstrap.bundle.min.js` dosyalarını yerel olarak yükler. `wwwroot/css/site.css` Papyon'a özgü renk, boşluk, logo/menü yerleşimi gibi kuralları ekler. Hazır Bootstrap sınıfı ile özel CSS birlikte çalışır. Klavyeyle içeriğe atlama bağlantısı da Papyon'un özel `.skip-link` CSS kuralıyla görünür olur; Bootstrap sınıfı olarak anlatılmamalıdır. Lisans dosyaları vendor klasörlerinde korunmuştur.

Bootstrap dosyalarını CDN'den çağırmadığımız için derlenmiş uygulamanın demo ekranları internet bağlantısı olmadan açılabilir. İlk kurulumda SDK/NuGet paketlerini indirmek için internet gerekir. Bu iki durum aynı şey değildir.

### 14.1 Takvimleri nasıl Türkçe yaptık?

Tarayıcının kendi tarih/ay kutusu işletim sistemi dilinde açılabilir. Bu nedenle dönem, son ödeme ve ödeme tarihi alanlarında yerel **Flatpickr 4.6.13** kullanıyoruz. `Views/Charges` içindeki `data-calendar="month"` dönem, `data-calendar="date"` gün seçimini belirtir. Ortak layout takvimin JS/CSS, Türkçe dil ve ay seçimi eklentisini yükler; `site.js` bunları başlatır.

`locale` Türkçeyi, Türkçe dil dosyası Pazartesi başlangıcını, `disableMobile: true` telefonda da aynı Türkçe takvimi kullanmayı sağlar. Görünen dönem “Aralık 2026”, tarih “15.12.2026” biçimindedir. `altInput` sayesinde orijinal isimli form alanı dönem için `2026-12`, gün için `2026-12-15` gönderir. Controller ve veritabanı aynı ISO değerleri almaya devam eder. Label ve hata mesajları görünen alana bağlanır; ödeme tarihinin en fazla bugün olma kuralı takvimde ve sunucuda korunur.

## 15. JavaScript, DOM, jQuery ve AJAX farkı

**JavaScript**, tarayıcıda çalışan programlama dilidir. **DOM**, tarayıcının HTML sayfasını nesneler/ağaç halinde temsil etmesidir. Bir butonu bulmak, bir yazıyı değiştirmek veya forma olay dinleyicisi eklemek DOM ile çalışmaktır.

**jQuery**, JavaScript ile DOM ve HTTP işlerini daha kısa yazmayı sağlayan kütüphanedir. `$` işareti jQuery fonksiyonudur. **AJAX**, sayfayı tamamen yeniden yüklemeden sunucuya istek gönderip gelen veriyle ekranın bir bölümünü güncelleme yaklaşımıdır; ayrı bir programlama dili değildir. İsmi XML içerir ama Papyon'da yanıt XML değil HTML'dir.

| Kavram | Papyon'daki gerçek örnek |
|---|---|
| JavaScript | `wwwroot/js/site.js` dosyası |
| DOM | Silme formunun submit olayını dinleyip onay istemek |
| jQuery | `$("#charge-filter")`, `.on`, `.serialize`, `.html`, `.text` |
| AJAX | `$.ajax` ile GET `/Charges` isteği |
| Sunucu karşılığı | `ChargesController.Index` ve `PartialView("_Rows", rows)` |
| Güncellenen alan | `#charge-results` içindeki tablo |

Önce normal JS örneği: `document.addEventListener("submit", ...)` sayfadaki form gönderimlerini dinler. Silme formunda kullanıcıya onay sorulur. Kullanıcı vazgeçerse `event.preventDefault()` formun gönderilmesini durdurur. Bu kullanıcı deneyimidir; silme yetkisi ve CSRF kontrolü yine sunucudadır.

jQuery örneği: `$("#charge-filter")` id'si `charge-filter` olan formu seçer. `.on("submit", ...)` formun gönderilmesini dinler. `.serialize()` dönem ve durum alanlarını URL parametrelerine dönüştürür. `.prop("disabled", true)` filtre düğmesini bekleme sırasında kapatır. `.text(...)` kullanıcıya durum mesajı yazar.

### 15.1 Aidat filtresini adım adım izleyelim

1. Kullanıcı Aidatlar sayfasında dönem ve ödeme durumunu seçer.
2. Filtrele'ye basınca `site.js` formun normal tam sayfa gönderimini durdurur.
3. Yükleniyor mesajı gösterilir; sonuç alanı `aria-busy=true` olur.
4. `$.ajax`, form alanlarıyla `/Charges?period=2026-12&status=pending` adresine GET gönderir.
5. jQuery aynı origin isteğine `X-Requested-With: XMLHttpRequest` başlığı ekler.
6. `ChargesController.Index` önce kullanıcının görmeye yetkili olduğu aidatları sınırlar; sonra dönemi filtreler, ödemeleri toplar ve durum filtresini uygular.
7. Controller bu başlığı görünce tüm layout'u değil `Views/Charges/_Rows.cshtml` çıktısını döndürür.
8. `.done(...)`, HTML içinde beklenen `table[data-count]` var mı kontrol eder; sonra `#charge-results` içeriğini değiştirir.
9. Kayıt sayısı mesajı güncellenir; işlem sonunda düğme tekrar açılır.

`status=pending`, hiç ödeme yapılmayanlarla birlikte kısmi ödeme yapılmış ama borcu kalanları da kapsar. `partial` yalnız kısmi ödenenleri, `paid` bakiyesi sıfır olanları gösterir. Hiç sonuç yoksa tablo boş durum mesajı içerir. Bağlantı/sunucu hatasında `.fail(...)` anlaşılır hata yazar. Oturum için 401 gelirse yeniden giriş, 403 gelirse yetki mesajı gösterir. Olası bir yönlendirme sonucu login HTML'i dönerse beklenen tablo kontrolü bunu da yakalar; giriş ekranı yanlışlıkla tabloya gömülmez.

Hızlı arka arkaya filtre isteklerinde `currentRequest.abort()` önceki isteği iptal eder. `requestNumber` sayacı, geç gelen eski bir yanıtın daha yeni sonucu ezmesini önler. Mobil menüde DOM olayları ve `inert` kullanılarak kapalı menüye klavye odağının gitmesi engellenir; Escape menüyü kapatır. Formların native doğrulama mesajları `setCustomValidity` ile Türkçeleştirilir ve kullanıcı alanı değiştirince temizlenir. Bunlar sunucu doğrulamasını değiştirmeyen tarayıcı etkileşimleridir.

GET isteği kayıt değiştirmediği için AJAX filtresine antiforgery token gönderilmez. Veri değiştiren form POST'larında token zorunludur. AJAX kimlik/yetkiyi atlayan arka kapı değildir; aynı cookie ve `AccessibleCharges` filtresiyle çalışır.

Tarayıcı geliştirici araçlarında **Network** sekmesini açın. Filtrele'ye basın. `Charges?...` isteğini seçin: Request Method GET, query parametreleri, `X-Requested-With` ve yanıtın yalnız tablo olduğunu görebilirsiniz. Dokümandaki en iyi canlı anlatım örneklerinden biri budur.

## 16. Login, kayıt ve yetkilendirme

**Authentication**: “Bu kullanıcı kim?” **Authorization**: “Bu kullanıcı bu işlemi yapabilir mi?” Papyon ikisini ayrı ayrı uygular.

Kayıt akışı `AccountController.Register` POST metodundadır. ViewModel doğrulanır, e-posta trim edilip küçük harfe çevrilir, aynı e-posta var mı bakılır. Yeni kullanıcıya sunucuda `Resident` rolü verilir. Parola Microsoft'un `PasswordHasher<AppUser>` bileşeniyle hash'lenir ve `PasswordHash` alanına yazılır. Hash parolanın kendisi değildir ve normalde geri çözülmez. Kendi şifreleme algoritmamızı yazmadık.

Login akışı `AccountController.Login` POST metodundadır. E-posta ile kullanıcı aranır; `VerifyHashedPassword` verilen parolayı kayıtlı hash'e göre doğrular. Sonuç doğruysa kullanıcı id, ad ve rol claim'leri oluşturulur. `SignInAsync` korumalı cookie'yi yazar. Sonraki isteklerde tarayıcı cookie'yi otomatik gönderir. `Program.cs` içindeki authentication middleware bu bilgiden `User` nesnesini oluşturur.

Tam ASP.NET Core Identity kullanıcı/rol şeması ve hazır Identity UI kullanılmadı. Ödevin önce SQL tasarlama şartına uygun, küçük `AppUsers` tablosu ile yerleşik cookie authentication ve Identity'nin yalnız güvenilir PasswordHasher bileşeni kullanıldı. Ekranlar bizim `Account` Razor ekranlarımızdır. Bunu “tam Identity kullandık” diye anlatmayın.

`[Authorize(Roles = "Manager")]` yönetici işlemlerini korur. Genel fallback policy bütün dinamik sayfalarda giriş ister. Yalnız login/register ve gerekli hata/yetkisiz sayfalar `[AllowAnonymous]` ile açılır. CSS/JS gibi statik dosyalar giriş formunun da çalışması için erişilebilirdir; özel veri içermezler.

### 16.1 Başka dairenin verisi nasıl korunuyor?

`PapyonController.AccessibleCharges` yöneticiye tüm aidatları, sakine yalnız güncel DB atamasındaki dairenin aidatlarını verir. Sakin `/Charges/Details/başka-id` yazarsa detay bulunamadı (404) döner. Aidat listesindeki menüyü gizlemek tek başına yeterli değildir; gerçek kısıt sunucu sorgusundadır.

Örneğin “Sakinin ApartmentId'si 1 ise yalnız Charge.ApartmentId=1” mantığı çalışır. Daire ataması DB'den sorgulandığı için yönetici atamayı değiştirdiğinde eski cookie içinde kalmış bir daire id'sine güvenilmez. Cookie validasyonu da kullanıcı silinmiş veya rolü değişmişse eski oturumu reddeder.

### 16.2 CSRF ve XSS için ne yaptık?

POST form tag helper'ları `__RequestVerificationToken` adlı gizli alan üretir. Genel `AutoValidateAntiforgeryToken` filtresi token'ı doğrular. Token olmadan login, ödeme, silme gibi POST'lar HTTP 400 ile reddedilir. Logout da POST'tur; GET ile oturum kapatılmaz. Login'deki returnUrl yalnız yerel bir adresse kabul edilir; kullanıcı harici bir siteye açık yönlendirmeyle gönderilmez.

Duyuru gibi kullanıcı metinleri Razor tarafından encode edilir. Böylece HTML/JavaScript metin olarak görünür. Ekrandaki arayüz kararları güvenlik kontrolünün yerine geçmez: her kayıt işleminde rol, validasyon ve gerekli DB ilişkileri tekrar denetlenir.

## 17. Ödeme ve para hesabını anlayalım

Yönetici manuel tahsilat formu `Views/Charges/Pay.cshtml`, form tipi `PaymentForm`, kayıt metodu `ChargesController.Pay` POST'tur. Sakinin kart formu ayrı olarak `Checkout.cshtml` ve `CheckoutForm` kullanır; aşağıdaki 17.2 bölümü bu akışı açıklar.

Örnek: aidat 1.250,00 TL. Önce 500,50 TL ödeme girildiğinde toplam ödeme 500,50, kalan borç 749,50 olur. Sonra 749,50 girilirse kalan sıfır olur ve durum Ödendi'ye dönüşür. Her ödeme ayrı `Payments` satırıdır. Listede ve detayda toplam ödeme yeniden hesaplanır; kalan borç alanını elle değiştirmeyiz.

Adımlar:

1. Yönetici Pay GET ekranını açar; aidat ve bakiye bulunur.
2. Form tutarı, tarihi, isteğe bağlı notu ve gizli RequestId'yi gönderir.
3. POST yetki ve CSRF kontrolünden geçer; ViewModel ve para biçimi doğrulanır.
4. Serializable transaction açılır; güncel ödeme toplamıyla kalan borç okunur.
5. RequestId daha önce kaydedilmiş mi, tutar pozitif mi, bakiyeyi aşıyor mu, tarih bugün/geçmiş mi kontrol edilir.
6. Uygunsa yeni Payment eklenir, `SaveChangesAsync` ve transaction commit çalışır.
7. Başarılı sonuçta detay sayfasına yönlendirilir; bakiye DB verilerinden tekrar hesaplanır.

`RequestId`, aynı formun iki kez gönderilmesinde aynı ödemenin tekrar eklenmesini önler. Transaction ise iki ayrı ödeme formu aynı anda gönderildiğinde ikisinin eski bakiyeyi okuyup toplamda fazla ödeme yazmasını önlemeye yardımcı olur. Serializable seviyede PostgreSQL çakışan işlemlerden birini iptal edebilir. Uygulama bunu anlaşılır yeniden kontrol mesajına çevirir.

Bir DB hatasında transaction geri alınmalıdır. Özellikle aynı daire/dönem aidatının tekrar eklenmesinde unique hata alınırsa PostgreSQL transaction'ı hata durumuna geçirir. `ChargesController.Edit` catch bloğunda önce `RollbackAsync`, sonra hata formu için daire seçenekleri sorgusu yapılır. Tersi sırada yeni sorgu da hata verebilirdi; bu senaryo gerçek testte doğrulandı.

Ödeme geçmişi bulunan aidatın tutarı/daire/dönemi değiştirilmez veya aidat silinmez. Daireye bağlı kullanıcı/aidat varsa da daire silinmez. Ödeme kayıtlarının kullanıcı arayüzünde düzeltme/iptal modülü yoktur; yanlış finansal kayıt için bir muhasebe ters-kayıt akışı bu ödev kapsamına eklenmemiştir. Demoda test verileriyle çalışın.

### 17.1 Neden para girişinde virgül istiyoruz?

Türkçe ekranda `1250,50` ile `1.250,50` veya `1250.50` farklı yorumlanabilir. `TurkishMoneyBinder` bu karışıklığı önlemek için binlik ayırıcısız tek biçim kabul eder: rakamlar ve gerekirse virgülden sonra 1–2 basamak. `decimal` C# para hesabı için kullanılır; DB'de `numeric(12,2)` saklanır.

`1250`, `1250,5`, `1250,50`, `0,50` kabul edilir. `0`, negatif tutar, `1250.50`, `1.250,50` veya ikiden fazla ondalık reddedilir. Form aralığı 0,01 ile 9999999999,99 arasındadır. Range sınırları C# attribute'unda invariant biçimde parse edilir; Türkçe kültür nedeniyle 0,01'in yanlış yorumlanması önlenir.

Bu formlara jQuery Validation'ın varsayılan İngilizce ondalık kontrolü bağlanmadı; virgüllü tutarı yanlış engellememesi için tarayıcının basit required kontrolleri ve asıl sunucu doğrulaması kullanılır. Projede jQuery kullanmak, jQuery Validation'ı her forma bağlamak zorunda olduğumuz anlamına gelmez.

### 17.2 Sakin kartla nasıl ödeme yapıyor?

Sakin hesabında **Aidatlar → Ödeme yap** bağlantısı `ChargesController.Checkout` GET metodunu açar. `AccessibleCharges` yalnız o sakinin güncel dairesinin aidatını bulur. Başka dairenin id’siyle istek gelirse 404 döner. Borcu kapanmış aidatta ödeme bağlantısı görünmez.

`Views/Charges/Checkout.cshtml` iki bölümden oluşur: kart bilgileri ve ödeme özeti. Bootstrap `row`, `col-lg-7`, `col-lg-5`, `card` ve form sınıfları masaüstünde iki sütun, telefonda alt alta görünüm sağlar. `site.css` mor kart önizlemesini ve kalan tutar kutusunu biçimlendirir.

`wwwroot/js/site.js` içindeki `checkoutForm` bloğu kart numarasını dörderli gruplar, tarihi AA/YY biçimine getirir ve önizlemeyi DOM üzerinden günceller. Tutar değişince ödeme sonrası kalan borcu gösterir. Bu hesap yalnız ekran içindir; asıl bakiye sunucuda tekrar hesaplanır. Ödeme normal MVC form POST’udur; AJAX yalnız aidat listesinin filtresinde kullanılır.

Bu ödev için kart akışı bir simülasyondur: herhangi 16 rakam, AA/YY biçiminde tarih ve 3–4 rakam CVV ile denenebilir; banka veya ödeme sağlayıcısı çağrılmaz. Kart alanlarında `name` niteliği yoktur. Dolayısıyla kart numarası, ad, tarih ve CVV form verisine alınmaz; sunucuya veya veritabanına gönderilmez. Ürün ekranında normal ödeme formu görünür.

Sunucuya yalnız `CheckoutForm` içindeki `ChargeId`, `Amount`, `RequestId` ve CSRF token gider. `ChargesController.Checkout` POST şu sırayı izler:

1. Resident rolü ve CSRF kontrolü yapılır; serializable transaction açılır.
2. Aidat sakinin daire yetkisiyle tekrar sorgulanır, mevcut ödemeler toplanır.
3. RequestId daha önce kullanılmış mı, tutar pozitif mi ve kalan borcu aşıyor mu kontrol edilir.
4. `Db.Payments.Add(new Payment { ... })` ile yeni kayıt hazırlanır. `PaidOn` sunucunun bugünkü tarihi, `RecordedById` oturumdaki kullanıcı, `Note` ise “Kart ile ödeme” olur. İstemci bu alanları değiştiremez.
5. `SaveChangesAsync` gerçek INSERT’i gönderir; `CommitAsync` işlemi tamamlar. Başarıda aidat detayına yönlendirilir.

Örnek: `Charges.Amount = 1250,00`. Sakin `500,00` öderse `Payments.Amount = 500,00` eklenir. Ana aidat tutarı 1250,00 olarak kalır; `ChargeRow.Balance = Amount - Paid` sayesinde kalan borç 750,00 olur. Liste, detay ve dashboard aynı DB kayıtlarından hesaplandığı için birlikte güncellenir. Sonraki 750,00 ödemede durum “Ödendi” olur. Aynı RequestId’nin tekrar gönderilmesi ikinci kayıt yaratmaz; eşzamanlı fazla ödemeler transaction içinde korunur.

Yeni tablo, migration veya scaffold değişikliği gerekmedi; mevcut Database First `Payments` modeli kullanıldı. `tests/smoke_checkout.py` bu davranışları kendi geçici verileriyle 25 kontrolde doğrular; ayrıntı `docs/verification/checkout-tests.json` içindedir.

## 18. Her ödev şartının projedeki karşılığı

| Şart | Çalışan karşılık | Göstereceğiniz dosya/ekran |
|---|---|---|
| MVC | Controller, model ve Razor ekranları | `ChargesController`, `Charge`, `Views/Charges` |
| Login ve register | Ayrı giriş/kayıt ekranları | Account/Login ve Account/Register |
| Basit DB ve CRUD | Daire/aidat/duyuru yönetimi | İlgili controller'lar ve SQL |
| Önce DB, sonra model | SQL → PostgreSQL → scaffold | `schema.sql`, `scaffold.sh`, doğrulama JSON'u |
| JS DOM | Silme onayı, olay dinleyicileri | `wwwroot/js/site.js` |
| jQuery | Seçiciler, form olayı, serialize/html/text | `site.js` |
| AJAX | Sayfa yenilemeden aidat tablosu filtresi | Charges/Index ve `_Rows.cshtml` |
| Authentication | Cookie ile login/logout | `AccountController`, `Program.cs` |
| Authorization | Manager rolü ve daire sahipliği | `[Authorize]`, `AccessibleCharges` |
| Tasarım | Bootstrap ve Papyon özel CSS | Yerel `lib/`, `site.css`, Razor ekranları |
| Rapor ve demo | Rapor metni/PDF ve bu rehber | `docs/RAPOR.md`, `docs/RAPOR.pdf`, demo senaryosu |

SPA kullanmak ödevde isteğe bağlıdır; bu projede gerekli olmadığı için ayrı React/Angular/Vue uygulaması yoktur. AJAX filtresi olması uygulamayı SPA yapmaz; temel ekranlar sunucuda Razor ile üretilir.

## 19. 10–15 dakikalık demo senaryosu

Bu senaryoyu önce yalnız deneyerek yapın; sonra aynı sırada kodu gösterin. Mevcut örnek daire/aidatları silmeye çalışmak yerine geçici bir demo dairesi kullanın.

| Dakika | Gösterim | Anlatım cümlesi |
|---|---|---|
| 0–1 | Giriş sayfası, proje amacı | “Papyon tek apartmanın aidat ve duyuru yönetimini yapıyor.” |
| 1–2 | Yöneticiyle giriş, genel bakış | “Bu tutarlar tüm dönemlerin aidat ve ödeme toplamları.” |
| 2–3 | Daire ekle/düzenle | “POST formu doğrulanıyor; controller DbContext üzerinden kaydediyor.” |
| 3–4 | Yeni sakin kaydı ve daire atama | “Kayıt Resident rolünde; daireyi yönetici atıyor.” |
| 4–6 | Demo daireye farklı bir dönem aidatı ekle | “SQL'de daire+dönem benzersiz; aynı aidat ikinci kez açılamaz.” |
| 6–7 | 500,50 TL kısmi ödeme | “Yeni ödeme satırı ekleniyor, kalan borç toplamdan hesaplanıyor.” |
| 7–8 | Fazla ödeme ve duplicate aidat dene | “Sunucu kuralları hatayı anlaşılır biçimde reddediyor.” |
| 8–9 | Aidatları filtrele, Network yanıtını göster | “jQuery AJAX ile yalnız tablo HTML'ini yeniliyor.” |
| 9–10 | Duyuru ekle ve sakinden gör | “Duyuru tüm sakinlere açık; yönetimi yalnız yöneticide.” |
| 10–11 | Sakinle giriş, başka daire id'sini dene | “Yetki yalnız menüde değil, DB sorgusunda sınırlanıyor.” |
| 11–13 | SQL şeması ve scaffold dosyaları | “Önce DB tasarlandı; entity ve context sonradan DB'den üretildi.” |
| 13–15 | Program.cs, MVC dosyaları ve test kanıtı | “Altyapı burada, ekran burada, DB işlemi controller'da.” |

Ödeme eklenen demo aidatı daha sonra UI'den silinemez; bu geçmiş koruma kuralıdır. İsterseniz ödeme senaryosunu var olan örnek aidatta gösterin ve bu verinin artık başlangıçtaki sıfır ödeme durumunda olmayacağını bilin. Uygulamada otomatik reset düğmesi yoktur.

## 20. Rider'da kodu takip etmek

Önce terminalde `setup.sh` çalıştırın. Rider ile `Papyon.slnx` dosyasını açın. SDK bulunmazsa .NET CLI yolu kullanıcı klasörünüzde `.dotnet/dotnet` olmalıdır. Kökteki README bunun menü adımlarını verir.

`Properties/launchSettings.json` içindeki **Papyon** profili `http://localhost:5080` ve yerel PostgreSQL `127.0.0.1:55432` bağlantısını ayarlar. Profil yalnız yerel demo ayarıdır. Harici özel geliştirme bağlantısı kullanacaksanız bunu ayrı ortam ayarıyla yönetmelisiniz; gerçek parolalar kaynak dosyasına yazılmaz. `start.sh` zaten çalışıyorsa Rider'dan ikinci kopya başlatmadan önce terminalde Ctrl+C yapın.

Run yalnız çalıştırır. Debug ile çalıştırıp `ChargesController.Index` içindeki ilk sorgu satırının yanına breakpoint koyun. Tarayıcıdan Aidatlar'a girince yürütme orada durur. `period`, `status`, `User`, `rows` değerlerini gözleyin. Step Over bir sonraki satıra ilerletir, Resume yürütmeyi sürdürür. Controller → query → ViewModel → View ilişkisinin en somut öğrenme yolu budur.

IntelliJ IDEA'da klasörü açıp terminalden `scripts/start.sh` kullanabilirsiniz. Tam C#/.NET proje desteği ve bütünleşik debug için Rider daha uygundur. Başka bir IDE kurmak uygulamanın zorunlu şartı değildir. [JetBrains Rider ASP.NET başlangıç belgesi](https://www.jetbrains.com/help/rider/Get_started_with_asp_net.html).

## 21. Hoca sorarsa nasıl anlatırım?

**Neden MVC seçtiniz?** Ödevin istediği yapı buydu; veri, istek yönetimi ve ekranı ayrı dosyalarda görebiliyoruz. Bir ekran değiştiğinde DB modelini gereksiz yere değiştirmiyoruz.

**EF kullanmak Code First değil mi?** EF iki yaklaşımı da destekler. Biz önce SQL ile DB oluşturduk; sonra scaffold ile context/entity ürettik. Uygulama migration veya EnsureCreated ile DB oluşturmuyor.

**Veritabanı bağlantısı nerede?** `Program.cs` içinde AddDbContext/UseNpgsql ile kuruluyor. Değer ortam yapılandırmasından geliyor. Controller'lar DI ile aynı isteğe ait context'i alıyor.

**DB'ye yazan satır nerede?** Örneğin `ChargesController.Pay` POST'ta `Db.Payments.Add(...)` yeni entity'yi işaretliyor; `SaveChangesAsync` gerçek SQL yazmasını yapıyor, transaction commit tamamlıyor.

**jQuery ile AJAX aynı mı?** Hayır. jQuery bir JavaScript kütüphanesi; AJAX sayfa yenilemeden sunucuyla haberleşme yöntemi. Biz jQuery'nin `$.ajax` metoduyla aidat tablosunu filtreliyoruz.

**Bootstrap ne yaptı?** Hazır buton, form, grid, kart ve responsive tablo sınıfları sağladı. Özel Papyon görünümünü site.css ile tamamladık. Kullanıcı yetkisi veya DB işlemi yapmıyor.

**Parola nerede saklanıyor?** `AppUsers.PasswordHash` içinde Microsoft PasswordHasher çıktısı saklanıyor. Düz parola saklanmıyor. Demo hesap parolaları yalnız yerel örnek olduğu için README'de belirtiliyor.

**Sakin adres çubuğundan yönetici ekranına girerse?** Role attribute'u reddeder. Başka dairenin aidat id'sini yazarsa sahiplik filtresi sonucu bulamaz ve 404 döner.

**Cookie içinde daire id'si mi var?** Hayır; kullanıcı id/ad/rol claim'leri var. Daire eşleştirmesi güncel DB'den okunuyor; yönetici atamayı değiştirince yetki eski cookie'ye bağlı kalmıyor.

**Aynı ödeme iki kez gönderilirse?** Aynı formun RequestId değeri unique olduğu için ikinci kayıt oluşmaz. İki farklı formun eşzamanlı fazla ödeme girişine karşı serializable transaction ve bakiye kontrolü vardır.

**Neden ödeme silme yok?** Finansal geçmişi korumak için. Ödev CRUD şartı daire/aidat/duyuru kaynaklarında karşılanıyor; muhasebe düzeltme/iptal modülü bu küçük kapsamda yok.

**AJAX yanıtı JSON mu?** Bu örnekte HTML partial. Controller `_Rows.cshtml` ile tablo üretir, jQuery sonuç alanının içeriğini değiştirir.

**Razor'daki @ güvenli mi?** Normal Razor metin çıktısı HTML encode edilir. Kullanıcı duyuruları Html.Raw ile yazdırılmadığı için script olarak çalıştırılmaz.

**Neden yeni kayıt kendine daire seçemiyor?** Başka dairenin finansal kayıtlarını sahiplenmesini önlemek için eşleştirme yöneticiye bırakıldı.

## 22. Doğrulama neyi kanıtladı?

Gerçek uygulamaya HTTP isteği gönderilerek izole PostgreSQL üzerinde **55 backend kontrolü** geçti. Ayrıntılar `docs/verification/backend-tests.json` içindedir. Kontroller; login/register, rol/daire injection, CSRF, yönetici sayfasına erişim, başka daireye ID değiştirerek erişim, CRUD, tekrar aidat, TR ondalık tutarlar, AJAX partial/filtre, boş notlu kısmi ödeme, aynı RequestId, fazla ödeme, gelecek tarih, ödenmiş aidatın korunması, eşzamanlı ödeme, HTML encode ve logout davranışlarını kapsar.

`tests/smoke_http.py` bu kontrolleri tekrar çalıştırabilir. Python standart kütüphanesi kullanır; uygulama çalışma bağımlılığı değildir. Test yalnız kendi tam ID'leriyle oluşturduğu fixture'ları temizler; demo/kullanıcı verilerini sıfırlamaz. Test çalıştırılırken uygulama ve özel Papyon DB instance'ı açık olmalıdır.

`tests/verify_scaffold.py` mevcut DB'den model/context'i tekrar üretip dosya hash'lerini karşılaştırır. Gerçek Postman CLI ile login ekranının HTTP 200, HTML content type ve CSRF alanı taşıması da 3 ayrı assertion ile doğrulandı; `--no-report-events` ile yerel tutuldu.

Bağımsız tasarımcı/testçi gerçek tarayıcıda **23 UI senaryosunu** doğruladı; ayrıca kendi test verisinin temizlenmesi için **1 kontrol** geçti. Bu ayrım `docs/verification/ui-tests.json` içindedir (23 senaryo + 1 temizlik = 24 başarılı kontrol). Mobil/masaüstü düzeni, klavye menüsü, Türkçe form hataları, gerçek AJAX, hata/oturum durumları ve ilgili akışların açıklaması [test raporunda](TEST_RAPORU.md), ekran kanıtları `docs/screenshots/` klasöründedir. Backend testi ve görsel test farklı davranışları kanıtlar.

Kartla ödeme eklemesinden sonra 4 Aralık 2026 tarihinde genel 55 kontrol yeniden geçti. Ayrıca `python3 tests/smoke_checkout.py` ile **25 kartla ödeme HTTP/DB kontrolü** geçti: daire sahipliği, CSRF, hatalı tutarlar, kısmi/tam ödeme, dashboard bakiyesi, tekrar gönderim ve eşzamanlı ödeme. Kart formunun masaüstü/mobil görünümü, 390 px’de taşmaması, örnek kart biçimlendirmesi ve 500,00 ödeme için 750,00 kalan önizlemesi tarayıcıda ayrıca incelendi. Bu incelemede mevcut kullanıcı aidatına ödeme gönderilmedi; DB yazmaları yalnız otomatik testin geçici kayıtlarında yapıldı.

## 23. Kapsamın sınırları

Papyon bir web programlama ödevi için tamamlanmış küçük bir bilgi sistemidir. Gerçek banka entegrasyonu, e-posta doğrulama/parola sıfırlama, finansal ters kayıt, çok apartman, tarihsel kiracı dönemleri ve internet sunucusuna deployment bu kapsamda yoktur. Yerel PostgreSQL geliştirme instance'ı loopback üzerinde trust auth kullanır; kaynak paket yerel DB dosyalarını içermez. İnternete dağıtım için ayrıca gerçek işletim ve güvenlik yapılandırması gerekir.

Bu sınırlar demoda uygulamanın yaptığı şeyi doğru anlatmanızı sağlar. “Ödeme sistemi geliştirdim” yerine “apartman tahsilatlarını kaydeden bir takip sistemi geliştirdim” demek daha doğrudur.

## 24. Küçük sözlük

| Terim | Anlamı |
|---|---|
| Action | Controller içindeki web isteğini karşılayan metot |
| Attribute | `[Authorize]` gibi altyapıya kural bildiren C# açıklaması |
| Binding | Form/URL değerlerini C# nesnesine dönüştürme |
| Claim | Oturumdaki kullanıcı id/ad/rol gibi kimlik bilgisi |
| Cookie | Tarayıcının sonraki isteklerde gönderdiği oturum verisi |
| CRUD | Ekleme, okuma, güncelleme, silme |
| DbContext | EF'nin DB ile çalışma ve değişiklik takibi birimi |
| DbSet | Bir entity/tablo için sorgu ve kayıt giriş noktası |
| DI | Gerekli nesnenin altyapı tarafından sınıfa verilmesi |
| DOM | HTML sayfasının tarayıcıdaki nesne ağacı |
| Entity | DB kaydını temsil eden model sınıfı |
| FK | Bir kaydın başka tabloda hangi kayda bağlı olduğunu gösteren anahtar |
| Hash | Parolanın geri okunmak için tutulmayan doğrulama çıktısı |
| HTTP | Tarayıcı ile web sunucusunun istek/yanıt iletişim düzeni |
| LINQ | C# ile sorgu kurmayı sağlayan dil/kütüphane özellikleri |
| Middleware | HTTP isteğini sırayla işleyen altyapı bileşeni |
| NuGet | .NET kütüphane paket sistemi |
| Partial View | Tam sayfa yerine bir ekran parçası üreten Razor dosyası |
| Primary key | Kaydı benzersiz tanımlayan anahtar |
| Redirect | Tarayıcıya başka adrese gitmesini söyleyen yanıt |
| Scaffold | Var olan şemadan/kalıptan kod üretme |
| Transaction | Birlikte tamamlanması veya geri alınması gereken DB işlemleri |
| Validation | Girilen verinin kurallara uyup uymadığını kontrol etme |
| ViewModel | Form/ekran için gereken veriyi sınırlayan C# tipi |

## 25. Kaynaklar ve sonraki çalışma sırası

Bu rehberin ana kaynağı Papyon'un gerçek kodudur. Kavramlar için resmî belgeler:

- [ASP.NET Core MVC genel bakış](https://learn.microsoft.com/en-us/aspnet/core/mvc/overview?view=aspnetcore-10.0)
- [EF Core Database First / reverse engineering](https://learn.microsoft.com/en-us/ef/core/managing-schemas/scaffolding/)
- [ASP.NET Core cookie authentication](https://learn.microsoft.com/en-us/aspnet/core/security/authentication/cookie?view=aspnetcore-10.0)
- [Npgsql EF Core sağlayıcısı](https://www.npgsql.org/efcore/)
- [Bootstrap belgeleri](https://getbootstrap.com/docs/5.3/getting-started/introduction/)
- [jQuery.ajax belgeleri](https://api.jquery.com/jQuery.ajax/)
- [Rider ile ASP.NET başlangıç](https://www.jetbrains.com/help/rider/Get_started_with_asp_net.html)

Öğrenme turunuz: önce bir daire kaydedin, sonra controller'daki SaveChangesAsync satırını bulun. Bir aidat ekleyin, sonra SQL'deki daire+dönem unique kuralını bulun. Filtre yapın, sonra Network yanıtıyla `_Rows.cshtml` dosyasını eşleştirin. En son sakinle girip aynı ekranın verisinin neden farklı olduğunu `AccessibleCharges` üzerinden açıklayın. Bu dört bağlantıyı kurduğunuzda projenin temel mantığını anlatabilirsiniz.
