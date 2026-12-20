#!/usr/bin/env python3
"""Yerel ödeme simülasyonunu gerçek HTTP ve PostgreSQL ile doğrular.

Mevcut kullanıcı verisini değiştirmez; yalnız benzersiz kendi kayıtlarını temizler.
Kart alanları tarayıcıda kalır, test isteğinde ödeme kimliği/tutar/token bulunur.
"""
import concurrent.futures
import datetime
import json
from pathlib import Path
import uuid
from zoneinfo import ZoneInfo

from smoke_http import Client, Inputs, sql

ROOT = Path(__file__).resolve().parents[1]
RESULTS = []


def check(name, passed):
    RESULTS.append({"test": name, "passed": bool(passed)})
    print(("PASS " if passed else "FAIL ") + name)
    assert passed, name


def main():
    suffix = uuid.uuid4().hex[:10]
    apartments = []
    users = []
    manager, payer, other, anonymous = Client(), Client(), Client(), Client()
    try:
        manager.login("yonetici@papyon.test")
        charges = []
        for index, client in enumerate((payer, other)):
            number = f"P-{suffix}-{index}"
            email = f"pay-{suffix}-{index}@papyon.test"
            result = client.submit("/Account/Register", "/Account/Register", {
                "FullName": "Ödeme Test Sakini", "Email": email,
                "Password": "Papyon123!", "ConfirmPassword": "Papyon123!"})
            assert result[0] == 302
            user_id = int(sql(f'''SELECT "Id" FROM "AppUsers" WHERE "Email"='{email}' '''))
            users.append(user_id)
            client.login(email)
            result = manager.submit("/Apartments/Edit", "/Apartments/Edit", {
                "Id": 0, "Number": number, "Floor": 1, "OwnerName": "Ödeme Testi"})
            assert result[0] == 302
            apartment_id = int(sql(f'''SELECT "Id" FROM "Apartments" WHERE "Number"='{number}' '''))
            apartments.append(apartment_id)
            assert manager.submit("/Residents/Edit", f"/Residents/Edit/{user_id}", {
                "Id": user_id, "FullName": "Ödeme Test Sakini", "ApartmentId": apartment_id})[0] == 302
            assert manager.submit("/Charges/Edit", "/Charges/Edit", {
                "Id": 0, "ApartmentId": apartment_id, "Period": "2031-03", "Amount": "1250,50",
                "DueDate": "2031-03-15", "Description": "Ödeme kontrolü " + suffix})[0] == 302
            charges.append(int(sql(f'''SELECT "Id" FROM "Charges" WHERE "ApartmentId"={apartment_id}''')))

        charge_id, foreign_id = charges
        page = f"/Charges/Checkout/{charge_id}"
        check("Anonim ödeme ekranı girişe yönlenir", anonymous.request(page)[0] == 302)
        check("Yöneticiye sakin kart ekranı açılmaz", manager.request(page)[0] == 302)
        status, _, body = payer.request(page)
        form = Inputs(body).values
        check("Sakinin ödeme ekranı açılır; kart alanları sunucu formuna alınmaz",
              status == 200 and all(x in body for x in ("CardNumber", "CardCvv", "CardExpiry"))
              and not any(x in form for x in ("CardNumber", "CardCvv", "CardExpiry", "CardHolder")))
        check("Ekran metninde demo/simülasyon etiketi bulunmaz",
              "simülasyon" not in body.lower() and "demo" not in body.lower())
        check("Başka dairenin ödeme ekranı bulunamaz", payer.request(f"/Charges/Checkout/{foreign_id}")[0] == 404)
        check("Başka daireye POST da engellenir", payer.request("/Charges/Checkout", {
            **form, "ChargeId": foreign_id, "Amount": "50"})[0] == 404)
        check("CSRF token olmadan ödeme reddedilir", payer.request("/Charges/Checkout", {
            "ChargeId": charge_id, "Amount": "50", "RequestId": str(uuid.uuid4())})[0] == 400)

        def submit(amount, request_id=None, extras=None):
            return payer.request("/Charges/Checkout", {
                "ChargeId": charge_id, "Amount": amount,
                "RequestId": request_id or str(uuid.uuid4()),
                "__RequestVerificationToken": form["__RequestVerificationToken"], **(extras or {})})

        for amount in ("0", "-1", "1250.50", "1300,00"):
            check("Geçersiz/fazla ödeme reddedilir: " + amount, submit(amount)[0] == 200)
        check("Eksik işlem kimliği reddedilir", submit("10", extras={"RequestId": ""})[0] == 200)
        check("Reddedilen ödemeler DB'ye yazılmaz", sql(f'''SELECT count(*) FROM "Payments" WHERE "ChargeId"={charge_id}''') == "0")

        request_id = str(uuid.uuid4())
        check("200,50 kısmi ödeme kabul edilir", submit("200,50", request_id,
            {"PaidOn": "1999-01-01", "RecordedById": "1", "Note": "istemciden gelen"})[0] == 302)
        expected_date = datetime.datetime.now(ZoneInfo("Europe/Istanbul")).date().isoformat()
        record = sql(f'''SELECT "Amount"::text||'|'||"RecordedById"||'|'||"PaidOn"||'|'||"Note" FROM "Payments" WHERE "RequestId"='{request_id}' ''')
        check("DB ödeme tutarını/sakini/sunucu tarihini kaydeder", record == f"200.50|{users[0]}|{expected_date}|Kart ile ödeme")
        check("1250,50 borçtan 200,50 düşülünce 1050,00 kalır", sql(f'''SELECT c."Amount"-COALESCE(sum(p."Amount"),0) FROM "Charges" c LEFT JOIN "Payments" p ON p."ChargeId"=c."Id" WHERE c."Id"={charge_id} GROUP BY c."Amount"''') == "1050.00")
        dashboard = payer.request("/")[2]
        check("Ana sayfa güncel borcu ve ödemeyi gösterir", "1.050,00" in dashboard and "200,50" in dashboard)
        check("Aynı işlem ikinci kez ödeme oluşturmaz", submit("200,50", request_id)[0] == 302
              and sql(f'''SELECT count(*) FROM "Payments" WHERE "ChargeId"={charge_id}''') == "1")
        check("Başkasının işlem kimliği başka aidatta kullanılamaz", other.submit("/Charges/Checkout", f"/Charges/Checkout/{foreign_id}", {
            "ChargeId": foreign_id, "Amount": "10", "RequestId": request_id})[0] == 200)

        # Kalan1050 için eşzamanlı750+750 gönderildiğinde yalnız biri kaydedilebilir.
        clients = (Client(), Client())
        for client in clients:
            client.login(f"pay-{suffix}-0@papyon.test")
        forms = [client.form(page) for client in clients]
        def parallel_pay(pair):
            client, posted = pair
            return client.request("/Charges/Checkout", {**posted, "Amount": "750"})[0]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            statuses = list(pool.map(parallel_pay, zip(clients, forms)))
        check("Eşzamanlı ödemeler borcu aşmaz", sorted(statuses) == [200, 302]
              and sql(f'''SELECT sum("Amount") FROM "Payments" WHERE "ChargeId"={charge_id}''') == "950.50")
        final_id = str(uuid.uuid4())
        check("Kalan 300,00 ödeme tamamlanır", submit("300", final_id)[0] == 302)
        check("Borç sıfırlanınca da tekrar POST çift kayıt oluşturmaz", submit("300", final_id)[0] == 302
              and sql(f'''SELECT count(*) FROM "Payments" WHERE "ChargeId"={charge_id}''') == "3")
        check("Borcu biten aidat yeniden ödeme ekranı açmaz", payer.request(page)[0] == 302)
        paid_rows = payer.request("/Charges?status=paid", headers={"X-Requested-With": "XMLHttpRequest"})[2]
        check("Liste ödendi durumuna geçer ve ödeme düğmesini kaldırır", "Ödendi" in paid_rows
              and '/Charges/Checkout' not in paid_rows and 'data-count="1"' in paid_rows)
        check("Ana borç sıfır; tahsilat1250,50 olarak güncellenir", "₺0,00" in payer.request("/")[2])
    finally:
        for apartment_id in apartments:
            sql(f'''BEGIN; DELETE FROM "Payments" WHERE "ChargeId" IN (SELECT "Id" FROM "Charges" WHERE "ApartmentId"={apartment_id}); DELETE FROM "Charges" WHERE "ApartmentId"={apartment_id}; UPDATE "AppUsers" SET "ApartmentId"=NULL WHERE "ApartmentId"={apartment_id}; DELETE FROM "Apartments" WHERE "Id"={apartment_id}; COMMIT;''')
        for user_id in users:
            sql(f'''DELETE FROM "AppUsers" WHERE "Id"={user_id}''')
        target = ROOT / "docs/verification/checkout-tests.json"
        target.write_text(json.dumps({"target":"http://localhost:5080", "date":"2026-12-04",
            "results":RESULTS, "passed":sum(r["passed"] for r in RESULTS), "total":len(RESULTS)},
            ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
    print(f"{len(RESULTS)} ödeme kontrolü geçti; yalnız test kayıtları temizlendi.")
