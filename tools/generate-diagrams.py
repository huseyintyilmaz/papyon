#!/usr/bin/env python3
"""Rehber için MVC ve veritabanı ilişkisi çizimlerini üretir (Pillow gerekir)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'assets'
FONT_ROOT = Path('/System/Library/Fonts/Supplemental')
if not (FONT_ROOT / 'Arial.ttf').exists():
    FONT_ROOT = Path('/usr/share/fonts/truetype/dejavu')
FONT = FONT_ROOT / ('Arial.ttf' if (FONT_ROOT / 'Arial.ttf').exists() else 'DejaVuSans.ttf')
BOLD = FONT_ROOT / ('Arial Bold.ttf' if (FONT_ROOT / 'Arial Bold.ttf').exists() else 'DejaVuSans-Bold.ttf')
BG, INK, TEAL, LINE = '#f1f6f7', '#182f3b', '#087f75', '#79949e'


def font(size, bold=False):
    return ImageFont.truetype(str(BOLD if bold else FONT), size)


def arrow(draw, start, end, label=None):
    draw.line([start, end], fill=LINE, width=4)
    x, y = end
    sx, sy = start
    if abs(x-sx) > abs(y-sy):
        sign = 1 if x > sx else -1
        draw.polygon([(x, y), (x-12*sign, y-7), (x-12*sign, y+7)], fill=LINE)
    else:
        sign = 1 if y > sy else -1
        draw.polygon([(x, y), (x-7, y-12*sign), (x+7, y-12*sign)], fill=LINE)
    if label:
        px, py = (sx+x)//2, (sy+y)//2
        bbox = draw.textbbox((0, 0), label, font=font(26))
        tw = bbox[2] - bbox[0]
        if abs(x-sx) > abs(y-sy):
            px, py = px-tw//2, py-38
        else:
            px, py = px+14, py-12
        draw.rectangle((px-4, py-2, px+tw+4, py+30), fill=BG)
        draw.text((px, py), label, fill=INK, font=font(26))


def box(draw, xy, title, lines, width=450, height=250):
    x, y = xy
    draw.rounded_rectangle((x, y, x+width, y+height), radius=20, fill='white', outline='#c9dce0', width=2)
    draw.rounded_rectangle((x, y, x+width, y+58), radius=20, fill=TEAL)
    draw.rectangle((x, y+30, x+width, y+58), fill=TEAL)
    draw.text((x+22, y+13), title, font=font(27, True), fill='white')
    for i, line in enumerate(lines):
        draw.text((x+22, y+78+i*31), line, font=font(28), fill=INK)


def database_diagram():
    image = Image.new('RGB', (1700, 1020), BG)
    d = ImageDraw.Draw(image)
    d.text((50, 35), 'Papyon veritabanı: 5 tablo, açık ilişkiler', font=font(44, True), fill=INK)
    d.text((50, 95), 'Önce database/schema.sql çalışır. Sonra EF Core mevcut şemadan C# modellerini üretir.', font=font(28), fill=INK)
    box(d, (50, 190), 'Apartments · Daireler', ['Id (PK)', 'Number · Floor', 'OwnerName'])
    box(d, (620, 190), 'AppUsers · Kullanıcılar', ['Id (PK) · ApartmentId (FK)', 'FullName · Email · Role', 'PasswordHash · CreatedAt'])
    box(d, (1190, 190), 'Announcements · Duyurular', ['Id (PK) · AuthorId (FK)', 'Title · Body', 'PublishedAt'])
    box(d, (50, 590), 'Charges · Aidatlar', ['Id (PK) · ApartmentId (FK)', 'Period · Amount · DueDate', 'Description'])
    box(d, (620, 590), 'Payments · Ödemeler', ['Id (PK) · ChargeId (FK)', 'RecordedById (FK) · Amount', 'PaidOn · Note · RequestId'])
    arrow(d, (500, 320), (620, 320), '1:N')
    arrow(d, (1070, 320), (1190, 320), '1:N')
    arrow(d, (270, 440), (270, 590), '1:N')
    arrow(d, (845, 440), (845, 590), '1:N')
    arrow(d, (500, 720), (620, 720), '1:N')
    d.text((1190, 610), 'PK: Birincil anahtar', font=font(26, True), fill=INK)
    d.text((1190, 658), 'FK: Başka tabloya referans', font=font(28), fill=INK)
    d.text((1190, 706), '1:N: Bir kayda bağlı çok kayıt', font=font(28), fill=INK)
    d.text((50, 905), 'Örnek: Bir dairenin birçok aylık aidatı; bir aidatın birçok kısmi ödemesi olabilir.', font=font(28), fill=INK)
    d.text((50, 953), 'Kullanıcının ApartmentId değeri boş olabilir. Daire atamasını yönetici yapar.', font=font(28), fill=INK)
    image.save(OUT/'veritabani-iliskileri.png')


def mvc_diagram():
    image = Image.new('RGB', (1700, 1010), BG)
    d = ImageDraw.Draw(image)
    d.text((50, 35), 'Bir isteğin Papyon içindeki yolculuğu', font=font(44, True), fill=INK)
    d.text((50, 102), 'Örnek: Sakin aidat listesini açar veya ay filtresini değiştirir.', font=font(27), fill=INK)
    box(d, (50, 250), 'Tarayıcı', ['HTML · Bootstrap', 'jQuery: olayı yakalar', 'AJAX: isteği gönderir'], width=340)
    box(d, (470, 250), 'Controller', ['İsteği karşılar', 'Yetkiyi kontrol eder', 'Veriyi ve View seçer'], width=340)
    box(d, (890, 250), 'DbContext + LINQ', ['C# sorgusunu alır', 'EF Core SQL üretir', 'Sonucu modele taşır'], width=340)
    box(d, (1310, 250), 'PostgreSQL', ['Tabloları saklar', 'SQL sorgusunu çalıştırır', 'İlişkileri korur'], width=340)
    arrow(d, (390, 365), (470, 365))
    arrow(d, (810, 365), (890, 365))
    arrow(d, (1230, 365), (1310, 365))
    box(d, (470, 650), 'Razor View', ['C# verisinden HTML üretir', 'Normal sayfa veya', 'yalnız tablo (partial view)'], width=500)
    arrow(d, (640, 500), (640, 650), 'Veri')
    arrow(d, (470, 775), (220, 775), 'HTML yanıtı')
    arrow(d, (220, 775), (220, 500))
    d.text((1050, 660), 'Geri dönüşte:', font=font(28, True), fill=INK)
    d.text((1050, 710), 'Veritabanı sonucu Controller’a gelir.', font=font(28), fill=INK)
    d.text((1050, 755), 'Controller modeli View’a verir.', font=font(28), fill=INK)
    d.text((1050, 800), 'jQuery gelen tabloyu DOM’a yerleştirir.', font=font(28), fill=INK)
    d.text((50, 940), 'DOM: Ekrandaki HTML elemanları. AJAX sayesinde yalnız ilgili bölüm yenilenebilir.', font=font(27), fill=INK)
    image.save(OUT/'mvc-ajax-akisi.png')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    database_diagram()
    mvc_diagram()
    print(OUT)
