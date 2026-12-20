// Gerçek tarayıcıyla bağımsız UI kontrolü. Uygulama ve özel yerel PostgreSQL açık olmalıdır.
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
let playwright;
try { playwright = require('playwright'); }
catch { playwright = require('/Users/hyilmaz/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'); }

const root = path.resolve(__dirname, '..');
const base = 'http://localhost:5080';
const shots = path.join(root, 'docs/screenshots');
const evidence = path.join(root, 'docs/verification/ui-tests.json');
const runId = Date.now().toString(36);
const flatNumber = 'UI-' + runId;
const testEmail = 'ui-' + runId + '@papyon.test';
const testTitle = 'UI duyuru ' + runId;
const results = [];
const errors = [];
const externalRequests = [];
const assert = (condition, message) => { if (!condition) throw new Error(message); };
async function test(name, action) {
    try { const detail = await action(); results.push({ test: name, status: 'passed', detail: detail ?? '' }); console.log('PASS ' + name); }
    catch (error) { results.push({ test: name, status: 'failed', detail: error.message }); console.log('FAIL ' + name + ': ' + error.message); }
}
async function login(page, email) {
    await page.goto(base + '/Account/Login');
    await page.getByLabel('E-posta', { exact: true }).fill(email);
    await page.getByLabel('Parola', { exact: true }).fill('Papyon123!');
    await Promise.all([page.waitForURL(url => url.pathname === '/'), page.getByRole('button', { name: 'Giriş yap', exact: true }).click()]);
}
async function submit(page, name) {
    await Promise.all([page.waitForLoadState('load'), page.getByRole('button', { name, exact: true }).click()]);
}
async function screenshot(page, name) { await page.screenshot({ path: path.join(shots, name), fullPage: true }); }
async function noOverflow(page) { return page.evaluate(() => document.documentElement.scrollWidth <= innerWidth); }
async function fillCalendar(page, id, iso) {
    const text = iso.length === 7
        ? new Intl.DateTimeFormat('tr-TR', { month: 'long', year: 'numeric' }).format(new Date(iso + '-01T12:00:00'))
        : iso.split('-').reverse().join('.');
    await page.locator('#' + id + '-display').fill(text);
    await page.locator('#' + id + '-display').press('Tab');
}

(async () => {
    fs.mkdirSync(shots, { recursive: true });
    fs.mkdirSync(path.dirname(evidence), { recursive: true });
    const chrome = process.env.PAPYON_BROWSER || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
    const browser = await playwright.chromium.launch({ headless: true, ...(fs.existsSync(chrome) ? { executablePath: chrome } : {}) });
    const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, locale: process.env.PAPYON_TEST_LOCALE || 'tr-TR' });
    await context.route('**/*', route => {
        const url = new URL(route.request().url());
        if (url.hostname !== 'localhost' && url.hostname !== '127.0.0.1') { externalRequests.push(url.origin); return route.abort(); }
        return route.continue();
    });
    const page = await context.newPage();
    page.on('pageerror', error => errors.push(error.message));
    let apartmentId;
    let chargeId;
    try {
        await test('Giriş ekranı masaüstünde yerel dosyalarla açılır', async () => {
            await page.goto(base + '/Account/Login');
            assert(await page.getByRole('heading', { name: 'Hesabınıza giriş yapın' }).isVisible(), 'Giriş başlığı yok.');
            assert(await noOverflow(page), 'Masaüstü yatay taşıyor.');
            assert(await page.evaluate(() => typeof jQuery === 'function' && typeof bootstrap === 'object'), 'Yerel jQuery/Bootstrap yüklenmedi.');
            await screenshot(page, '01-giris-masaustu.png');
        });
        await test('Boş alan için Türkçe tarayıcı doğrulaması görünür', async () => {
            await page.getByRole('button', { name: 'Giriş yap', exact: true }).click();
            const message = await page.locator('#Email').evaluate(element => element.validationMessage);
            assert(message === 'Bu alanı doldurun.', message);
            return message;
        });
        await test('Hatalı giriş Türkçe genel hata gösterir', async () => {
            await page.locator('#Email').fill('yonetici@papyon.test');
            await page.locator('#Password').fill('Yanlis123456');
            await submit(page, 'Giriş yap');
            await page.getByText('E-posta veya parola hatalı.').waitFor();
            assert(page.url().includes('/Account/Login'), 'Yanlış parola ile giriş oldu.');
        });
        await test('Yönetici girişinde gerçek toplamlar ve yönetici menüsü görünür', async () => {
            await login(page, 'yonetici@papyon.test');
            assert(await page.locator('.side-navigation').getByRole('link', { name: 'Daireler' }).isVisible(), 'Yönetici menüsü yok.');
            assert(await page.getByText('Toplam tahakkuk', { exact: true }).isVisible(), 'Toplam kartı yok.');
            assert(await page.evaluate(() => getComputedStyle(document.body).fontSize === '16px'), 'Gövde yazısı 16px değil.');
            await screenshot(page, '02-yonetici-genel-bakis.png');
        });
        await test('Klavye odağı görünür ve içeriğe geç bağlantısı çalışır', async () => {
            await page.goto(base + '/');
            await page.keyboard.press('Tab');
            assert(await page.locator('.skip-link').evaluate(element => document.activeElement === element && element.getBoundingClientRect().top >= 0), 'İçeriğe geç odağı görünmüyor.');
            await page.keyboard.press('Enter');
            assert(await page.locator('#main').evaluate(element => document.activeElement === element), 'Odak main içine geçmedi.');
        });
        await test('Gerçek AJAX filtresi partial yanıtıyla yalnız tabloyu yeniler', async () => {
            await page.goto(base + '/Charges');
            await page.getByLabel('Dönem', { exact: true }).click();
            assert(await page.locator('.flatpickr-calendar.open').getByText('Şubat', { exact: true }).isVisible(), 'Ay takvimi Türkçe değil.');
            await page.locator('#period-display').press('Escape');
            await fillCalendar(page, 'period', '2026-12');
            await page.locator('#status').selectOption('pending');
            const navigationUrl = page.url();
            const responsePromise = page.waitForResponse(response => response.request().resourceType() === 'xhr' && response.url().includes('/Charges'));
            await page.locator('#filter-submit').click();
            const response = await responsePromise;
            await page.waitForFunction(() => document.querySelector('#charge-results').getAttribute('aria-busy') === 'false');
            assert(response.status() === 200, 'XHR 200 dönmedi.');
            assert(response.request().headers()['x-requested-with'] === 'XMLHttpRequest', 'XHR header yok.');
            const body = await response.text();
            assert(body.includes('data-count=') && !body.toLowerCase().includes('<html'), 'Yanıt partial değil.');
            assert(page.url() === navigationUrl, 'Tam sayfa yönlendi.');
            assert(Number(await page.locator('#charge-results table').getAttribute('data-count')) > 0, 'Gerçek kayıt yok.');
            await screenshot(page, '03-aidatlar-ajax.png');
            return { status: response.status(), requestType: response.request().resourceType(), rows: await page.locator('#charge-results table').getAttribute('data-count') };
        });
        await test('Kayıtsız dönem AJAX boş sonuç mesajını gösterir', async () => {
            await fillCalendar(page, 'period', '2099-01');
            await page.locator('#filter-submit').click();
            await page.waitForFunction(() => document.querySelector('#charge-results table').dataset.count === '0');
            assert(await page.getByText('Bu filtreye uygun aidat bulunamadı.', { exact: false }).isVisible(), 'Boş durum yok.');
            await screenshot(page, '04-bos-sonuc.png');
        });
        await test('AJAX ağ hatası eski tabloyu korur ve yeniden denemeye izin verir', async () => {
            const previous = await page.locator('#charge-results').innerHTML();
            await page.route('**/Charges?**', route => route.abort());
            await fillCalendar(page, 'period', '2026-12');
            await page.locator('#filter-submit').click();
            await page.getByText('Aidatlar yüklenemedi.', { exact: false }).waitFor();
            assert(await page.locator('#charge-results').innerHTML() === previous, 'Eski tablo silindi.');
            assert(await page.locator('#filter-submit').isEnabled(), 'Düğme kapalı kaldı.');
            await page.unroute('**/Charges?**');
            await page.locator('#filter-submit').click();
            await page.waitForFunction(() => Number(document.querySelector('#charge-results table').dataset.count) > 0);
        });
        await test('Hızlı filtrede eski yanıt yenisini ezmez', async () => {
            await page.route('**/Charges?**', async route => {
                if (route.request().url().includes('period=2099')) await new Promise(resolve => setTimeout(resolve, 450));
                try { await route.continue(); } catch { /* Eski istek iptal edildi. */ }
            });
            await fillCalendar(page, 'period', '2099-01');
            await page.locator('#charge-filter').evaluate(form => form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true })));
            await fillCalendar(page, 'period', '2026-12');
            await page.locator('#charge-filter').evaluate(form => form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true })));
            await page.waitForFunction(() => document.querySelector('#charge-results').getAttribute('aria-busy') === 'false');
            await page.waitForTimeout(550);
            assert(Number(await page.locator('#charge-results table').getAttribute('data-count')) > 0, 'Eski boş yanıt yeni sonucu ezdi.');
            await page.unroute('**/Charges?**');
        });
        await test('Daire ekleme ve düzenleme Türkçe formla tamamlanır', async () => {
            await page.goto(base + '/Apartments/Edit');
            await page.locator('#Number').fill(flatNumber);
            await page.locator('#Floor').fill('2');
            await page.locator('#OwnerName').fill('UI Örnek Mülk Sahibi');
            await submit(page, 'Kaydet');
            const row = page.locator('tr').filter({ hasText: 'Daire ' + flatNumber });
            await row.waitFor();
            const href = await row.getByRole('link', { name: 'Düzenle' }).getAttribute('href');
            apartmentId = Number(href.match(/(\d+)$/)[1]);
            await row.getByRole('link', { name: 'Düzenle' }).click();
            await page.locator('#OwnerName').fill('UI Güncellenen Mülk Sahibi');
            await submit(page, 'Kaydet');
            assert(await page.getByText('UI Güncellenen Mülk Sahibi').isVisible(), 'Güncelleme görünmedi.');
            return { apartmentId };
        });
        await test('Virgüllü tutar 1250,50 tarayıcıdan veritabanına doğru kaydedilir', async () => {
            assert(apartmentId, 'Test dairesi yok.');
            await page.goto(base + '/Charges/Edit');
            await page.getByLabel('Son ödeme tarihi', { exact: true }).click();
            assert(await page.locator('.flatpickr-calendar.open .flatpickr-weekday').first().innerText() === 'Pzt', 'Gün takvimi Türkçe/Pazartesi başlangıçlı değil.');
            await page.locator('#DueDate-display').press('Escape');
            await page.locator('#ApartmentId').selectOption(String(apartmentId));
            await fillCalendar(page, 'Period', '2027-01');
            await page.locator('#Amount').fill('1250,50');
            await fillCalendar(page, 'DueDate', '2027-01-15');
            await page.locator('#Description').fill('UI bağımsız test ' + runId);
            await submit(page, 'Aidatı kaydet');
            const row = page.locator('tr').filter({ hasText: 'Daire ' + flatNumber });
            await row.waitFor();
            assert((await row.innerText()).includes('1.250,50'), 'Para biçimi/hesabı yanlış.');
            const href = await row.getByRole('link', { name: 'Detay', exact: true }).getAttribute('href');
            chargeId = Number(href.match(/(\d+)$/)[1]);
            await row.getByRole('link', { name: 'Detay', exact: true }).click();
            await screenshot(page, '05-aidat-detayi.png');
            return { chargeId, amount: '1250,50' };
        });
        await test('Hatalı para biçimi Türkçe alan mesajı ve erişilebilir bağ üretir', async () => {
            assert(chargeId, 'Test aidatı yok.');
            await page.goto(base + '/Charges/Pay/' + chargeId);
            await page.locator('#Amount').fill('1.250,50');
            await submit(page, 'Ödemeyi kaydet');
            await page.locator('[data-valmsg-for="Amount"]').waitFor();
            assert((await page.locator('[data-valmsg-for="Amount"]').innerText()).includes('binlik ayırıcı olmadan'), 'Türkçe binder hatası yok.');
            assert(await page.locator('#Amount').getAttribute('aria-invalid') === 'true', 'aria-invalid yok.');
            assert((await page.locator('#Amount').getAttribute('aria-describedby')).includes('Amount-error'), 'Hata alanla bağlı değil.');
            await screenshot(page, '06-turkce-dogrulama.png');
        });
        await test('Bakiye aşan ödeme sunucuda reddedilir ve formda görünür', async () => {
            await page.goto(base + '/Charges/Pay/' + chargeId);
            await page.locator('#Amount').fill('1300,00');
            await submit(page, 'Ödemeyi kaydet');
            await page.getByText('Ödeme kalan borcu aşamaz.', { exact: true }).first().waitFor();
            assert((await page.locator('[data-valmsg-for="Amount"]').innerText()).includes('aşamaz'), 'Alan hatası yok.');
        });
        await test('Kısmi ödeme 500,25 kaydedilir ve bakiye 750,25 olur', async () => {
            await page.goto(base + '/Charges/Pay/' + chargeId);
            await page.locator('#Amount').fill('500,25');
            await page.locator('#Note').fill('UI test kısmi ödeme ' + runId);
            await submit(page, 'Ödemeyi kaydet');
            await page.waitForURL('**/Charges/Details/' + chargeId);
            const text = await page.locator('#main').innerText();
            assert(text.includes('750,25') && text.includes('Kısmi ödendi'), 'Kısmi ödeme/bakiye yanlış.');
        });
        await test('Kalan ödeme tamamlandığında borç sıfırlanır', async () => {
            await page.goto(base + '/Charges/Pay/' + chargeId);
            assert(await page.locator('#Amount').inputValue() === '750,25', 'Kalan tutar formda yanlış.');
            await page.locator('#Note').fill('UI test kalan ödeme ' + runId);
            await submit(page, 'Ödemeyi kaydet');
            await page.waitForURL('**/Charges/Details/' + chargeId);
            const text = await page.locator('#main').innerText();
            assert(text.includes('Ödendi') && text.includes('₺0,00'), 'Tam ödeme durumu yanlış.');
            assert(await page.getByRole('link', { name: 'Ödeme kaydet', exact: true }).count() === 0, 'Tam ödenmiş kayıtta ödeme düğmesi var.');
            await screenshot(page, '07-odeme-gecmisi.png');
        });
        await test('Duyuru oluşturma/düzenleme/silme arayüzü ve silme onayı çalışır', async () => {
            await page.goto(base + '/Announcements/Edit');
            await page.locator('#Title').fill(testTitle);
            await page.locator('#Body').fill('Bağımsız arayüz testi. <script>window.uiInjected=true</script>');
            await submit(page, 'Duyuruyu yayınla');
            let card = page.locator('article').filter({ hasText: testTitle });
            await card.waitFor();
            assert(await page.evaluate(() => window.uiInjected !== true), 'Duyuru HTML olarak çalıştı.');
            await card.getByRole('link', { name: 'Düzenle', exact: true }).click();
            await page.locator('#Title').fill(testTitle + ' güncel');
            await submit(page, 'Duyuruyu yayınla');
            card = page.locator('article').filter({ hasText: testTitle + ' güncel' });
            page.once('dialog', dialog => dialog.dismiss());
            await card.getByRole('button', { name: 'Sil', exact: true }).click();
            assert(await card.isVisible(), 'Vazgeçilen silmede kayıt kayboldu.');
            page.once('dialog', dialog => dialog.accept());
            await card.getByRole('button', { name: 'Sil', exact: true }).click();
            await page.getByText('Duyuru silindi.', { exact: true }).waitFor();
            assert(await page.getByText(testTitle + ' güncel', { exact: true }).count() === 0, 'Silme olmadı.');
        });
        await test('Mobil dashboard ve menü 390px genişlikte kullanılabilir', async () => {
            await page.setViewportSize({ width: 390, height: 844 });
            await page.goto(base + '/');
            assert(await noOverflow(page), 'Mobil dashboard taşıyor.');
            assert(await page.locator('#app-sidebar').evaluate(element => element.inert), 'Kapalı menü klavyeye açık.');
            await page.locator('.mobile-menu-button').click();
            assert(await page.locator('.mobile-menu-button').getAttribute('aria-expanded') === 'true', 'Menü açılmadı.');
            await page.keyboard.press('Escape');
            assert(await page.locator('.mobile-menu-button').getAttribute('aria-expanded') === 'false', 'Escape kapatmadı.');
            assert(await page.locator('.mobile-menu-button').evaluate(element => document.activeElement === element), 'Odak düğmeye dönmedi.');
            await screenshot(page, '08-mobil-genel-bakis.png');
        });
        await test('Mobil tablo sayfa yerine kendi içinde yatay kayar', async () => {
            await page.goto(base + '/Charges');
            assert(await noOverflow(page), 'Mobil aidat sayfası taşıyor.');
            assert(await page.locator('#charge-results').evaluate(element => element.scrollWidth > element.clientWidth && getComputedStyle(element).overflowX === 'auto'), 'Tablo kendi içinde kaymıyor.');
            await screenshot(page, '09-mobil-aidatlar.png');
            await page.goto(base + '/Charges/Pay/1');
            assert(await noOverflow(page), 'Mobil ödeme formu taşıyor.');
        });
        await test('Çıkış ve mobil giriş sayfası doğru çalışır', async () => {
            await page.locator('.mobile-menu-button').click();
            await page.getByRole('button', { name: 'Çıkış yap', exact: true }).click();
            await page.waitForURL('**/Account/Login');
            assert(await noOverflow(page), 'Mobil giriş ekranı taşıyor.');
            await screenshot(page, '10-mobil-giris.png');
        });
        await test('Yeni sakin kaydı ve atanmamış daire görünümü çalışır', async () => {
            await page.setViewportSize({ width: 1440, height: 1000 });
            await page.goto(base + '/Account/Register');
            assert(await page.locator('input[name="Role"],select[name="Role"],input[name="ApartmentId"]').count() === 0, 'Kayıt rol/daire seçtiriyor.');
            await page.locator('#FullName').fill('UI Yeni Sakin ' + runId);
            await page.locator('#Email').fill(testEmail);
            await page.locator('#Password').fill('Papyon123!');
            await page.locator('#ConfirmPassword').fill('Papyon123!');
            await submit(page, 'Hesabımı oluştur');
            await page.waitForURL('**/Account/Login');
            await login(page, testEmail);
            assert(await page.getByText('Hesabınız henüz bir daireye atanmadı.', { exact: false }).isVisible(), 'Atanmamış durum yok.');
            assert(await page.locator('.side-navigation').getByRole('link', { name: 'Daireler', exact: true }).count() === 0, 'Sakin yönetim menüsü görüyor.');
        });
        await test('Sakin yalnız kendi dairesini görür, yönetici ve başka aidat URLsi engellenir', async () => {
            // Demo sakininin daire ataması kullanıcı tarafından değiştirilmiş olabilir.
            // Bu kontrol yalnız kendi geçici hesabını/daire atamasını kullanır.
            await login(page, 'yonetici@papyon.test');
            await page.goto(base + '/Residents');
            await page.locator('tr').filter({ hasText: testEmail }).getByRole('link', { name: 'Daire ata' }).click();
            await page.locator('#ApartmentId').selectOption(String(apartmentId));
            await submit(page, 'Atamayı kaydet');
            await login(page, testEmail);
            await screenshot(page, '11-sakin-genel-bakis.png');
            await page.goto(base + '/Charges');
            const rows = await page.locator('#charge-results tbody tr').allInnerTexts();
            assert(rows.length > 0 && rows.every(text => text.includes('Daire ' + flatNumber)), 'Başka dairenin satırı var.');
            let response = await page.goto(base + '/Apartments');
            assert(response.status() === 403 && await page.getByText('Bu işlem için yetkiniz yok').isVisible(), 'Yönetim ekranı engellenmedi.');
            // Chrome boş 404 yanıtını tarayıcı hata sayfasına dönüştürebilir; aynı oturumdan status gözlenir.
            const otherChargeStatus = await page.evaluate(async () => (await fetch('/Charges/Details/2')).status);
            assert(otherChargeStatus === 404, 'Başka daire detayına erişildi.');
        });
        await test('AJAX oturumu bitince giriş sayfasını tabloya gömmez', async () => {
            await login(page, 'yonetici@papyon.test');
            await page.goto(base + '/Charges');
            const previous = await page.locator('#charge-results').innerHTML();
            await context.clearCookies();
            const sessionResponse = page.waitForResponse(response => response.request().resourceType() === 'xhr' && response.url().includes('/Charges'));
            await page.locator('#filter-submit').click();
            const response = await sessionResponse;
            await page.getByText('Oturumunuz sona ermiş olabilir.', { exact: false }).waitFor();
            assert(await page.locator('#charge-results').innerHTML() === previous, 'Oturum bitince tablo değişti.');
            assert(await page.locator('#charge-results #Password').count() === 0, 'Login tabloya gömüldü.');
            return { status: response.status(), previousTablePreserved: true };
        });
        await test('Tüm sayfalarda çalışma zamanı JS hatası ve dış ağ bağımlılığı yok', async () => {
            assert(errors.length === 0, JSON.stringify(errors));
            assert(externalRequests.length === 0, JSON.stringify(externalRequests));
            return { javascriptErrors: errors, externalRequests };
        });
    } finally {
        await browser.close();
        // Yalnız bu çalışmanın ürettiği benzersiz test kayıtları silinir; demo verileri korunur.
        const cleanupSql = `BEGIN; DELETE FROM "Payments" WHERE "ChargeId" IN (SELECT c."Id" FROM "Charges" c JOIN "Apartments" a ON a."Id"=c."ApartmentId" WHERE a."Number"='${flatNumber}'); DELETE FROM "Charges" WHERE "ApartmentId" IN (SELECT "Id" FROM "Apartments" WHERE "Number"='${flatNumber}'); DELETE FROM "AppUsers" WHERE "Email"='${testEmail}'; DELETE FROM "Apartments" WHERE "Number"='${flatNumber}'; DELETE FROM "Announcements" WHERE "Title" IN ('${testTitle}','${testTitle} güncel'); COMMIT;`;
        try {
            const psql = path.join(process.env.PAPYON_PG_BIN || '/opt/homebrew/opt/postgresql@15/bin', 'psql');
            execFileSync(psql, ['-h', '127.0.0.1', '-p', '55432', '-U', 'papyon_owner', '-d', 'papyon', '-v', 'ON_ERROR_STOP=1', '-c', cleanupSql], { stdio: 'pipe' });
            results.push({ test: 'Yalnız benzersiz UI test kayıtları temizlendi', status: 'passed', detail: { flatNumber, testEmail } });
        } catch (error) { results.push({ test: 'UI test kayıtları temizliği', status: 'failed', detail: error.message }); }
        const report = { target: base, date: '2026-12-02', tool: 'Playwright + installed Google Chrome', browserLocale: process.env.PAPYON_TEST_LOCALE || 'tr-TR', desktop: '1440x1000', mobile: '390x844', scope: 'Real MVC application, real PostgreSQL, browser UI; separate from backend/Postman checks', results, totals: { passed: results.filter(result => result.status === 'passed').length, failed: results.filter(result => result.status === 'failed').length, notRun: 0 } };
        fs.writeFileSync(evidence, JSON.stringify(report, null, 2));
        console.log(JSON.stringify(report.totals));
        if (report.totals.failed) process.exitCode = 1;
    }
})().catch(error => { console.error(error); process.exitCode = 1; });
