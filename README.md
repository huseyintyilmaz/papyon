# Papyon - Proje Apartman Yönetimi

ASP.NET Core MVC ve PostgreSQL ile geliştirilmiş apartman yönetimi uygulaması.
Yönetici daireleri, sakin atamalarını, aidatları, tahsilatları ve duyuruları yönetir.
Sakinler kendi dairelerinin borçlarını ve ödeme geçmişini görür, ödeme yapabilir.

## Çalıştırma

Windows veya macOS'ta Docker Desktop; Linux'ta Docker Engine ve Compose eklentisi
kurulu ve çalışır durumda olmalıdır. İlk kurulumda internet bağlantısı gerekir.
Bilgisayara ayrıca .NET SDK veya PostgreSQL kurmak gerekmez.

```bash
git clone https://github.com/huseyintyilmaz/papyon.git
cd papyon
docker compose up --build -d
```

Derleme tamamlandığında [http://localhost:5080](http://localhost:5080) adresini açın.
İlk açılışta PostgreSQL, tablolar ve örnek kayıtlar otomatik hazırlanır.

| Hesap | E-posta | Parola |
|---|---|---|
| Yönetici | `yonetici@papyon.test` | `Papyon123!` |
| Daire 1 sakini | `sakin@papyon.test` | `Papyon123!` |
| Daire 2 sakini | `diger@papyon.test` | `Papyon123!` |

Bunlar bilgisayarda denemek için oluşturulan örnek hesaplardır. Yeni kayıtlar
sakin rolündedir; daire atamasını yönetici **Sakinler → Daire ata** ekranından yapar.

## Veritabanı nasıl kuruluyor?

Proje **Database First** kullanır:

1. `db` servisi PostgreSQL 15'i başlatır.
2. Boş veritabanında [database/schema.sql](database/schema.sql) çalışır ve beş tabloyu oluşturur.
3. `init` servisi mevcut tablolara sekiz daire, üç hesap, aidatlar ve bir duyuru ekler.
4. Kurulum tamamlanınca `web` servisi başlar.

Entity ve `PapyonDbContext` dosyaları bu SQL şemasından EF Core scaffold ile
üretilmiştir. EF migrations veya `EnsureCreated` ile tablo oluşturulmaz.
Örnek kayıt eklenmesi yalnız veri ekleme işlemidir.

Veritabanı ve oturum anahtarları kalıcı Docker volume'lerinde saklanır.
PostgreSQL portu bilgisayarın dışına açılmaz; uygulama Docker ağı içinde `db:5432`
adresini kullanır. Gerçek veritabanı dosyaları veya özel bağlantı parolaları Git'e eklenmez.

```bash
# Servislerin durumunu görüntüleme
docker compose ps

# Uygulamayı kapatma; veritabanı kayıtları korunur
docker compose down

# Tekrar açma
docker compose up -d

# PostgreSQL'e bağlanma
docker compose exec db psql -U papyon_owner -d papyon
```

Veriyi korumak istiyorsanız `docker compose down -v` kullanmayın; `-v` seçeneği
kalıcı volume'leri de siler. `init` yeniden çalıştığında mevcut kullanıcı
parolaları, daire atamaları ve ödemeler değiştirilmez.

5080 portu kullanılıyorsa `.env.example` dosyasını `.env` adıyla kopyalayıp
`PAPYON_HTTP_PORT=5081` yapın. Ardından `docker compose up -d` çalıştırın ve
`http://localhost:5081` adresini açın. `.env` bilgisayarınıza özeldir ve Git'e alınmaz.

## Kullanım

- Yönetici **Daireler** ekranından daire ekler ve düzenler.
- **Sakinler** ekranından yeni hesabı bir daireye atar.
- **Aidatlar → Aidat tanımla** ile dönem, tutar ve son ödeme tarihini girer.
- Dönem ve ödeme durumu filtreleri jQuery/AJAX ile tabloyu yeniler.
- Sakin **Aidatlar → Ödeme yap** bağlantısından kısmi veya tam ödeme yapar.
- **Duyurular** yönetici tarafından yayınlanır ve sakinler tarafından okunur.

Tutar girişinde `1250,50` biçimi kullanılır. Kart formunda örnek olarak
`1111 2222 3333 4444`, `12/30` ve güvenlik kodu `123` girilebilir. Bu akış
banka bağlantısı olmadan ödeme kaydı oluşturur; kart bilgileri DB'ye yazılmaz.
Ödeme tutarı `Payments` tablosuna eklenir ve kalan borç ödeme toplamından hesaplanır.

## Dosyalar

| Yol | İçerik |
|---|---|
| `src/Papyon/Controllers/` | İstekler, yetki kontrolleri ve DB işlemleri |
| `src/Papyon/Models/` | Veritabanından üretilen model sınıfları |
| `src/Papyon/Data/` | EF Core veritabanı eşlemeleri |
| `src/Papyon/ViewModels/` | Form ve ekran verileri, doğrulama kuralları |
| `src/Papyon/Views/` | Razor ekranları |
| `src/Papyon/wwwroot/` | Yerel CSS, JavaScript, Bootstrap, jQuery ve takvim dosyaları |
| `database/schema.sql` | Tablolar, ilişkiler ve SQL kısıtları |
| `compose.yaml` / `Dockerfile` | Yerel uygulama ve PostgreSQL kurulumu |

## Rapor ve açıklamalar

- [Proje raporu (PDF)](docs/RAPOR.pdf)
- [Raporun düzenlenebilir metni](docs/RAPOR.md)
- [MVC, Bootstrap, jQuery/AJAX ve DB işlemleri rehberi](docs/PROJE_REHBERI.md)
- [Veritabanı ilişkileri](docs/assets/veritabani-iliskileri.png)

## Docker olmadan çalıştırma

.NET 10 SDK ve PostgreSQL 15 kurulu macOS ortamında:

```bash
bash scripts/setup.sh
bash scripts/start.sh
```

PostgreSQL araçları farklı klasördeyse `PAPYON_PG_BIN` değişkeniyle konumu verin.
Bu kurulum `.local/postgres` altında, yalnız Papyon'a ait `55432` portunu kullanır.
Docker ve bu kurulumun veritabanları ayrıdır. İki uygulama aynı anda 5080 portunda çalışamaz.

## Kontroller

GitHub Actions, boş PostgreSQL ile kurulumu, 55 genel işlev kontrolünü,
25 kartla ödeme kontrolünü ve konteynerler yeniden oluşturulduğunda verinin
korunduğunu kontrol eder.

Docker kurulumu açıkken macOS/Linux'ta aynı işlev kontrolleri:

```bash
PAPYON_TEST_DOCKER=1 python3 tests/smoke_http.py
PAPYON_TEST_DOCKER=1 python3 tests/smoke_checkout.py
```

Python yalnız bu geliştirici kontrolleri için gerekir; uygulamayı açmak için gerekmez.
