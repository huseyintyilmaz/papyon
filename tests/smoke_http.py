#!/usr/bin/env python3
"""Yalnız yerel Papyon'da gerçek HTTP + PostgreSQL işlev/güvenlik doğrulaması.
Python standart kütüphanesi yeterlidir. Yalnız kendi oluşturduğu fixture'ları temizler.
"""
import concurrent.futures
import datetime
import html
from html.parser import HTMLParser
import http.cookiejar
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://localhost:5080"
PG = Path(os.environ.get("PAPYON_PG_BIN", "/opt/homebrew/opt/postgresql@15/bin"))
RESULTS = []

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class Inputs(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.values = {}
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "input" and "name" in attrs:
            self.values[attrs["name"]] = attrs.get("value", "")

class Client:
    def __init__(self):
        self.cookies = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cookies), NoRedirect())
    def request(self, path, data=None, headers=None):
        body = None if data is None else urllib.parse.urlencode(data).encode()
        request = urllib.request.Request(BASE + path, body, headers=headers or {})
        try:
            response = self.opener.open(request, timeout=20)
        except urllib.error.HTTPError as error:
            response = error
        return response.code, response.headers, html.unescape(response.read().decode())
    def form(self, path):
        status, _, text = self.request(path)
        assert status == 200, (path, status)
        return Inputs(text).values
    def submit(self, path, source, data):
        token = self.form(source)["__RequestVerificationToken"]
        return self.request(path, {**data, "__RequestVerificationToken": token})
    def login(self, email):
        status, _, _ = self.submit("/Account/Login", "/Account/Login", {"Email": email, "Password": "Papyon123!"})
        assert status == 302, ("login", status)

def sql(query):
    if os.environ.get("PAPYON_TEST_DOCKER") == "1":
        return subprocess.check_output(["docker", "compose", "exec", "-T", "db", "psql",
            "-U", "papyon_owner", "-d", "papyon", "-v", "ON_ERROR_STOP=1", "-Atq", "-c", query],
            cwd=ROOT, text=True).strip()
    return subprocess.check_output([str(PG / "psql"), "-h", str(ROOT / ".local/socket"), "-p", "55432", "-U", "papyon_owner", "-d", "papyon", "-v", "ON_ERROR_STOP=1", "-Atq", "-c", query], text=True).strip()

def check(name, condition):
    RESULTS.append({"test": name, "passed": bool(condition)})
    print(("PASS " if condition else "FAIL ") + name)
    assert condition, name

def main():
    suffix = uuid.uuid4().hex[:10]
    number = "T-" + suffix
    email = "test-" + suffix + "@papyon.test"
    apartment_id = user_id = announcement_id = None
    manager, resident, fresh, anonymous = Client(), Client(), Client(), Client()
    try:
        status, headers, _ = anonymous.request("/")
        check("Anonim kullanıcı dashboard yerine login'e yönlenir", status == 302 and "/Account/Login" in headers.get("Location", ""))
        check("Eksik CSRF ile login POST reddedilir", anonymous.request("/Account/Login", {"Email": "x@y.test", "Password": "x"})[0] == 400)
        check("Hatalı parola oturum açmaz", anonymous.submit("/Account/Login", "/Account/Login", {"Email": "yonetici@papyon.test", "Password": "yanlis"})[0] == 200)
        manager.login("yonetici@papyon.test")
        resident.login("sakin@papyon.test")
        for path in ["/", "/Apartments", "/Residents", "/Charges", "/Announcements"]:
            check("Yönetici ekranı açılır: " + path, manager.request(path)[0] == 200)
        status, headers, _ = resident.request("/Apartments")
        check("Sakin yönetici ekranına doğrudan URL ile erişemez", status == 302 and "AccessDenied" in headers.get("Location", ""))
        check("Yetkisiz sayfası HTTP403 döner", resident.request("/Account/AccessDenied")[0] == 403)
        check("Silme GET ile çalışmaz", manager.request("/Apartments/Delete/9999999")[0] == 405)
        check("Token'sız yönetici POST reddedilir", manager.request("/Apartments/Delete/9999999", {})[0] == 400)

        status, _, _ = fresh.submit("/Account/Register", "/Account/Register", {"FullName": "Test Sakini", "Email": email.upper(), "Password": "Papyon123!", "ConfirmPassword": "Papyon123!", "Role": "Manager", "ApartmentId": "1"})
        check("Register başarılı ve normal login'e yönlenir", status == 302)
        user_id = int(sql(f'''SELECT "Id" FROM "AppUsers" WHERE "Email"='{email}' '''))
        check("Role/apartment injection dikkate alınmaz ve e-posta normalize olur", sql(f'''SELECT "Role"||':'||COALESCE("ApartmentId"::text,'null') FROM "AppUsers" WHERE "Id"={user_id}''') == "Resident:null")
        check("Parola düz metin saklanmaz", sql(f'''SELECT length("PasswordHash")>50 AND "PasswordHash"<>'Papyon123!' FROM "AppUsers" WHERE "Id"={user_id}''') == "t")
        fresh.login(email)
        check("Atanmamış sakin finansal kayıt göremez", 'data-count="0"' in fresh.request("/Charges", headers={"X-Requested-With": "XMLHttpRequest"})[2])

        status, _, _ = manager.submit("/Apartments/Edit", "/Apartments/Edit", {"Id": "0", "Number": number, "Floor": "2", "OwnerName": "Test Sahibi"})
        check("Daire oluşturma", status == 302)
        apartment_id = int(sql(f'''SELECT "Id" FROM "Apartments" WHERE "Number"='{number}' '''))
        check("Daire güncelleme", manager.submit("/Apartments/Edit", f"/Apartments/Edit/{apartment_id}", {"Id": apartment_id, "Number": number, "Floor": "3", "OwnerName": "Güncel Test Sahibi"})[0] == 302 and sql(f'''SELECT "Floor" FROM "Apartments" WHERE "Id"={apartment_id}''') == "3")
        check("Yinelenen daire validasyonla reddedilir", manager.submit("/Apartments/Edit", "/Apartments/Edit", {"Id": "0", "Number": number, "Floor": "2", "OwnerName": "Tekrar"})[0] == 200)
        check("Sakin daireye atanır", manager.submit("/Residents/Edit", f"/Residents/Edit/{user_id}", {"Id": user_id, "FullName": "Test Sakini", "ApartmentId": apartment_id})[0] == 302)

        base_charge = {"Id": "0", "ApartmentId": apartment_id, "Period": "2027-01", "Amount": "100,50", "DueDate": "2027-01-15", "Description": "Test aidatı"}
        check("Virgüllü tutarla aidat oluşturulur", manager.submit("/Charges/Edit", "/Charges/Edit", base_charge)[0] == 302)
        charge_id = int(sql(f'''SELECT "Id" FROM "Charges" WHERE "ApartmentId"={apartment_id} AND "Period"='2027-01-01' '''))
        check("TR para DB'de doğru ondalık değere dönüşür", sql(f'''SELECT "Amount" FROM "Charges" WHERE "Id"={charge_id}''') == "100.50")
        duplicate = manager.submit("/Charges/Edit", "/Charges/Edit", base_charge)
        check("Yinelenen daire/dönem HTTP500 yerine form hatası döner", duplicate[0] == 200 and "döneme ait aidat var" in duplicate[2])
        for amount in ["0", "-1", "0.50", "1.234,56"]:
            response = manager.submit("/Charges/Edit", "/Charges/Edit", {**base_charge, "Period": "2027-02", "Amount": amount})
            check("Geçersiz para reddedilir: " + amount, response[0] == 200 and 'validation-summary-errors' in response[2])
        check("0,50 minimumun üstünde kabul edilir", manager.submit("/Charges/Edit", "/Charges/Edit", {**base_charge, "Period": "2027-02", "Amount": "0,50"})[0] == 302)
        half_id = int(sql(f'''SELECT "Id" FROM "Charges" WHERE "ApartmentId"={apartment_id} AND "Period"='2027-02-01' '''))
        check("Aidat güncelleme", manager.submit("/Charges/Edit", f"/Charges/Edit/{half_id}", {**base_charge, "Id": half_id, "Period": "2027-02", "Amount": "1,50"})[0] == 302)
        check("Ödemesiz aidat silinebilir", manager.submit(f"/Charges/Delete/{half_id}", "/Charges", {})[0] == 302 and sql(f'''SELECT count(*) FROM "Charges" WHERE "Id"={half_id}''') == "0")
        own_rows = fresh.request("/Charges", headers={"X-Requested-With": "XMLHttpRequest"})
        check("AJAX gerçek partial döner ve yalnız atanmış daire görünür", own_rows[0] == 200 and number in own_rows[2] and 'data-count="1"' in own_rows[2] and "<!DOCTYPE" not in own_rows[2])
        seed_other = int(sql(f'''SELECT min("Id") FROM "Charges" WHERE "ApartmentId"<>{apartment_id}'''))
        check("Sakin başka dairenin detayına id değiştirerek erişemez", fresh.request(f"/Charges/Details/{seed_other}")[0] == 404)
        check("Sakin ödeme ekranına erişemez", fresh.request(f"/Charges/Pay/{charge_id}")[0] == 302)
        check("Sakin forged payment POST ile ödeme ekleyemez", fresh.submit("/Charges/Pay", "/Charges", {"ChargeId": charge_id, "Amount": "1", "PaidOn": "2026-12-02", "RequestId": str(uuid.uuid4())})[0] == 302)
        check("Geçersiz AJAX dönemi HTTP400", fresh.request("/Charges?period=bozuk", headers={"X-Requested-With": "XMLHttpRequest"})[0] == 400)

        pay_form = manager.form(f"/Charges/Pay/{charge_id}")
        payment = {"ChargeId": charge_id, "Amount": "0,50", "PaidOn": datetime.date.today().isoformat(), "Note": "", "RequestId": pay_form["RequestId"]}
        check("Kısmi ödeme boş notla kaydedilir", manager.request("/Charges/Pay", {**payment, "__RequestVerificationToken": pay_form["__RequestVerificationToken"]})[0] == 302)
        check("Bakiye DB'den 100,00 hesaplanır", sql(f'''SELECT c."Amount"-COALESCE(sum(p."Amount"),0) FROM "Charges" c LEFT JOIN "Payments" p ON p."ChargeId"=c."Id" WHERE c."Id"={charge_id} GROUP BY c."Amount"''') == "100.00")
        check("Aynı RequestId ikinci ödeme yaratmaz", manager.submit("/Charges/Pay", f"/Charges/Pay/{charge_id}", payment)[0] == 302 and sql(f'''SELECT count(*) FROM "Payments" WHERE "ChargeId"={charge_id}''') == "1")
        check("Fazla ödeme reddedilir", manager.submit("/Charges/Pay", f"/Charges/Pay/{charge_id}", {**payment, "Amount": "100,01", "RequestId": str(uuid.uuid4())})[0] == 200)
        check("Gelecek tarihli ödeme reddedilir", manager.submit("/Charges/Pay", f"/Charges/Pay/{charge_id}", {**payment, "Amount": "1", "PaidOn": "2099-01-01", "RequestId": str(uuid.uuid4())})[0] == 200)
        check("Ödeme olan aidat edit GET engellenir", manager.request(f"/Charges/Edit/{charge_id}")[0] == 302)
        check("Ödeme olan aidat edit POST engellenir", manager.submit("/Charges/Edit", "/Charges/Edit", {**base_charge, "Id": charge_id})[0] == 200)
        check("Ödeme geçmişi olan aidat silinmez", manager.submit(f"/Charges/Delete/{charge_id}", "/Charges", {})[0] == 302 and sql(f'''SELECT count(*) FROM "Charges" WHERE "Id"={charge_id}''') == "1")
        partial = fresh.request("/Charges?status=partial", headers={"X-Requested-With": "XMLHttpRequest"})
        check("Kısmi ödeme AJAX filtresinde görünür", partial[0] == 200 and 'data-count="1"' in partial[2] and "Kısmi" in partial[2])
        pending = fresh.request("/Charges?status=pending", headers={"X-Requested-With": "XMLHttpRequest"})
        check("Borcu olanlar filtresi kısmi ödemeyi kapsar", 'data-count="1"' in pending[2])

        # Aynı anda 80+80 ödeme: 100 bakiye için toplam asla 100'ü aşmamalı.
        form_a, form_b = manager.form(f"/Charges/Pay/{charge_id}"), manager.form(f"/Charges/Pay/{charge_id}")
        def concurrent_pay(form):
            return manager.request("/Charges/Pay", {**payment, "Amount": "80", "RequestId": form["RequestId"], "__RequestVerificationToken": form["__RequestVerificationToken"]})[0]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            statuses = list(executor.map(concurrent_pay, [form_a, form_b]))
        paid = sql(f'''SELECT sum("Amount") FROM "Payments" WHERE "ChargeId"={charge_id}''')
        check("Eşzamanlı fazla ödeme korunur; bir istek kabul bir istek ret", sorted(statuses) == [200, 302] and paid == "80.50")
        check("Tam ödeme kaydedilir", manager.submit("/Charges/Pay", f"/Charges/Pay/{charge_id}", {**payment, "Amount": "20", "RequestId": str(uuid.uuid4())})[0] == 302)
        check("Ödendi filtresi tam ödemeyi gösterir", 'data-count="1"' in fresh.request("/Charges?status=paid", headers={"X-Requested-With": "XMLHttpRequest"})[2])

        title = "Test duyurusu " + suffix
        check("Duyuru oluşturma", manager.submit("/Announcements/Edit", "/Announcements/Edit", {"Id": 0, "Title": title, "Body": "<script>alert(1)</script>"})[0] == 302)
        announcement_id = int(sql(f'''SELECT "Id" FROM "Announcements" WHERE "Title"='{title}' '''))
        _, _, body = fresh.request("/Announcements")
        # HTML unescape yardımcıdan geldiği için ham yanıtı ayrıca kontrol etmek gerekir.
        raw = fresh.opener.open(BASE + "/Announcements").read().decode()
        check("Duyuru metni HTML olarak çalıştırılmaz, encode edilir", "&lt;script&gt;alert(1)&lt;/script&gt;" in raw)
        check("Duyuru güncelleme", manager.submit("/Announcements/Edit", f"/Announcements/Edit/{announcement_id}", {"Id": announcement_id, "Title": title, "Body": "Güncel metin"})[0] == 302)
        check("Duyuru silme", manager.submit(f"/Announcements/Delete/{announcement_id}", "/Announcements", {})[0] == 302 and sql(f'''SELECT count(*) FROM "Announcements" WHERE "Id"={announcement_id}''') == "0")
        check("Sakini/geçmişi olan daire silinmez", manager.submit(f"/Apartments/Delete/{apartment_id}", "/Apartments", {})[0] == 302 and sql(f'''SELECT count(*) FROM "Apartments" WHERE "Id"={apartment_id}''') == "1")
        check("Logout GET çalışmaz", fresh.request("/Account/Logout")[0] == 405)
        check("Logout POST sonrası korunan sayfa login'e yönlenir", fresh.submit("/Account/Logout", "/Charges", {})[0] == 302 and fresh.request("/Charges")[0] == 302)
    finally:
        # Yalnız bu test çalışmasının tam ID'leri temizlenir; demo/kullanıcı kayıtları korunur.
        if announcement_id:
            sql(f'''DELETE FROM "Announcements" WHERE "Id"={announcement_id}''')
        if apartment_id:
            sql(f'''BEGIN; DELETE FROM "Payments" WHERE "ChargeId" IN (SELECT "Id" FROM "Charges" WHERE "ApartmentId"={apartment_id}); DELETE FROM "Charges" WHERE "ApartmentId"={apartment_id}; UPDATE "AppUsers" SET "ApartmentId"=NULL WHERE "ApartmentId"={apartment_id}; DELETE FROM "Apartments" WHERE "Id"={apartment_id}; COMMIT;''')
        if user_id:
            sql(f'''DELETE FROM "AppUsers" WHERE "Id"={user_id} AND "Email"='{email}' ''')
        target = ROOT / "docs/verification/backend-tests.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps({"target": BASE, "database": "isolated Papyon PostgreSQL:55432", "date": datetime.date.today().isoformat(), "results": RESULTS, "passed": sum(r["passed"] for r in RESULTS), "total": len(RESULTS)}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
    print(f"\n{len(RESULTS)} gerçek HTTP/DB kontrolü başarılı; yalnız test fixture'ları temizlendi.")
