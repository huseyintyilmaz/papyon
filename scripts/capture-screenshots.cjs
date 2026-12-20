// Veriyi değiştirmeden temiz demo ekran görüntülerini yeniler.
const fs = require('node:fs');
const path = require('node:path');
let playwright;
try { playwright = require('playwright'); }
catch { playwright = require('/Users/hyilmaz/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'); }
const screenshots = path.resolve(__dirname, '../docs/screenshots');
const base = 'http://localhost:5080';

(async () => {
    fs.mkdirSync(screenshots, { recursive: true });
    const chrome = process.env.PAPYON_BROWSER || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
    const browser = await playwright.chromium.launch({ headless: true, ...(fs.existsSync(chrome) ? { executablePath: chrome } : {}) });
    try {
        const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, locale: 'tr-TR' });
        async function capture(name, mobile = false) {
            await page.screenshot({ path: path.join(screenshots, name + '.png'), fullPage: true });
            if (mobile) await page.screenshot({ path: path.join(screenshots, name + '-viewport.png'), fullPage: false });
        }
        await page.goto(base + '/Account/Login');
        await capture('01-giris-masaustu');
        await page.locator('#Email').fill('yonetici@papyon.test');
        await page.locator('#Password').fill('Papyon123!'); // Yalnız yerel örnek hesap.
        await page.getByRole('button', { name: 'Giriş yap', exact: true }).click();
        await page.waitForURL(base + '/');
        await capture('02-yonetici-genel-bakis');
        await page.goto(base + '/Charges');
        await page.locator('#period-display').fill('Aralık 2026');
        await page.locator('#period-display').press('Tab');
        await page.locator('#status').selectOption('pending');
        await page.locator('#filter-submit').click();
        await page.waitForFunction(() => document.querySelector('#charge-results').getAttribute('aria-busy') === 'false');
        await capture('03-aidatlar-ajax');
        await page.goto(base + '/Charges/Edit');
        await capture('12-aidat-formu');
        await page.setViewportSize({ width: 390, height: 844 });
        await page.goto(base + '/');
        await capture('08-mobil-genel-bakis', true);
        await page.goto(base + '/Charges');
        await capture('09-mobil-aidatlar', true);
        await page.goto(base + '/Charges/Pay/1');
        await capture('13-mobil-odeme-formu', true);
        console.log('Masaüstü ve 390×844 mobil görüntüler docs/screenshots altında yenilendi.');
    } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
