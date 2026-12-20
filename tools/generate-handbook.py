#!/usr/bin/env python3
"""Depodaki Türkçe Markdown rehberlerini çevrimdışı HTML ve PDF'e çevirir.

Kullanım: python3 tools/generate-handbook.py
Gereken tek ek Python paketi: reportlab. Kaynak dosyaları değiştirmez.
"""

from __future__ import annotations

import argparse
from html import escape
from pathlib import Path
import re
import textwrap

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, HRFlowable, Image, LongTable, PageBreak,
    PageTemplate, Paragraph, Preformatted, Spacer, TableStyle, KeepTogether,
)
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parents[1]
INK = colors.HexColor('#182f3b')
ACCENT = colors.HexColor('#087f75')
MUTED = colors.HexColor('#51636d')


def register_fonts():
    candidates = [
        (Path('/System/Library/Fonts/Supplemental'),
         ('Arial.ttf', 'Arial Bold.ttf', 'Arial Italic.ttf', '/System/Library/Fonts/Menlo.ttc')),
        (Path('/usr/share/fonts/truetype/dejavu'),
         ('DejaVuSans.ttf', 'DejaVuSans-Bold.ttf', 'DejaVuSans-Oblique.ttf',
          'DejaVuSansMono.ttf')),
        (ROOT / 'tools' / 'fonts',
         ('DejaVuSans.ttf', 'DejaVuSans-Bold.ttf', 'DejaVuSans-Oblique.ttf',
          'DejaVuSansMono.ttf')),
    ]
    for folder, files in candidates:
        if all((folder / f).exists() for f in files):
            for name, f in zip(('Papyon', 'Papyon-Bold', 'Papyon-Italic', 'Papyon-Code'), files):
                pdfmetrics.registerFont(TTFont(name, str(folder / f)))
            pdfmetrics.registerFontFamily('Papyon', normal='Papyon',
                                         bold='Papyon-Bold', italic='Papyon-Italic',
                                         boldItalic='Papyon-Bold')
            return
    raise SystemExit('Türkçe destekli font bulunamadı. tools/fonts içine DejaVu fontlarını koyun.')


def blocks(source):
    """Kullanılan Markdown alt kümesini açık, küçük bir ayrıştırıcıyla işler."""
    source = source.translate({0x2010: '-', 0x2011: '-', 0x2013: '-', 0x2014: '-'})
    lines = source.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith('```'):
            language = line[3:].strip()
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code.append(lines[i])
                i += 1
            yield 'code', language, '\n'.join(code)
            i += 1
            continue
        heading = re.match(r'^(#{1,6})\s+(.+)$', line)
        if heading:
            yield 'heading', len(heading[1]), heading[2]
            i += 1
            continue
        if line.startswith('|') and i + 1 < len(lines) and re.match(r'^\s*\|?[\s:|-]+\|', lines[i + 1]):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                row = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r'[: -]+', c or '-') for c in row):
                    rows.append(row)
                i += 1
            yield 'table', None, rows
            continue
        item = re.match(r'^(?:[-*+]\s+|\d+[.)]\s+)(.+)$', line)
        if item:
            number = re.match(r'^(\d+)[.)]\s+', line)
            yield 'item', number[1] + '.' if number else '•', item[1]
            i += 1
            continue
        picture = re.fullmatch(r'!\[([^]]*)\]\(([^)]+)\)', line)
        if picture:
            yield 'image', picture[1], picture[2]
            i += 1
            continue
        if re.fullmatch(r'[-*_]{3,}', line):
            yield 'rule', None, None
            i += 1
            continue
        para = [line.lstrip('> ').strip()]
        i += 1
        while i < len(lines) and lines[i].strip():
            if re.match(r'^\s*(?:#|```|\||[-*+]\s|\d+[.)]\s|!\[)', lines[i]):
                break
            para.append(lines[i].strip().lstrip('> '))
            i += 1
        yield 'paragraph', None, ' '.join(para)


def inline(value, pdf=False):
    value = escape(str(value), quote=True)
    code_tokens = []
    def protect_code(match):
        code_tokens.append(match[1])
        return f'\ufff0{len(code_tokens)-1}\ufff1'
    value = re.sub(r'`([^`]+)`', protect_code, value)
    value = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', value)
    value = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<i>\1</i>', value)
    def link(m):
        target = m[2]
        if target.startswith(('https://', 'http://', '#')):
            return f'<a href="{target}">{m[1]}</a>'
        # Depo içi yollar PDF'te okunur kalır; HTML'de göreli bağlantı çalışır.
        return m[1] if pdf else f'<a href="{target}">{m[1]}</a>'
    value = re.sub(r'\[([^]]+)\]\(([^)]+)\)', link, value)
    for index, code in enumerate(code_tokens):
        tag = f'<font name="Papyon-Code">{code}</font>' if pdf else f'<code>{code}</code>'
        value = value.replace(f'\ufff0{index}\ufff1', tag)
    return value


class Handbook(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name in ('Section', 'Subsection'):
            level = 0 if flowable.style.name == 'Section' else 1
            key = f'section-{self.seq.nextf("heading")}'
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(flowable.getPlainText(), key, level=level, closed=False)
            self.notify('TOCEntry', (level, flowable.getPlainText(), self.page, key))


def page_frame(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#d9e4e7'))
    canvas.line(20 * mm, 19 * mm, 190 * mm, 19 * mm)
    canvas.setFont('Papyon', 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, 13 * mm, 'PAPYON · Proje Apartman Yönetimi')
    canvas.drawRightString(190 * mm, 13 * mm, str(doc.page))
    canvas.restoreState()


def create_pdf(source, output, title, subtitle):
    # Raporun kapağı ve PDF yazar bilgisi, Markdown'daki öğrenci bilgilerinden gelir.
    metadata = dict(re.findall(r'^\*\*(.+?):\*\* (.+)$', source.read_text(encoding='utf-8'), re.M))
    authors = []
    if all(key in metadata for key in ('Öğrenci adı soyadı', 'Öğrenci numarası', 'İkinci öğrenci')):
        authors = [metadata['Öğrenci adı soyadı'] + ' - ' + metadata['Öğrenci numarası'],
                   metadata['İkinci öğrenci']]
    styles = getSampleStyleSheet()
    body = ParagraphStyle('Body', fontName='Papyon', fontSize=10, leading=15,
                          spaceAfter=8, textColor=INK, wordWrap='CJK')
    section = ParagraphStyle('Section', parent=body, fontName='Papyon-Bold',
                             fontSize=16, leading=21, spaceBefore=20, spaceAfter=10,
                             keepWithNext=True, textColor=ACCENT)
    sub = ParagraphStyle('Subsection', parent=section, fontSize=12, leading=17,
                         spaceBefore=13, textColor=INK)
    small = ParagraphStyle('Cell', parent=body, fontSize=8, leading=11, spaceAfter=0)
    code_style = ParagraphStyle('Code', parent=body, fontName='Papyon-Code',
                               fontSize=8.5, leading=12.5, backColor=colors.HexColor('#edf3f5'),
                               borderPadding=8, spaceBefore=5, spaceAfter=10)
    doc = Handbook(str(output), pagesize=A4, title=title, author='; '.join(authors) or 'Papyon',
                   leftMargin=20*mm, rightMargin=20*mm,
                   topMargin=19*mm, bottomMargin=25*mm)
    doc.addPageTemplates(PageTemplate(id='main', frames=[Frame(doc.leftMargin,
        doc.bottomMargin, doc.width, doc.height, id='body', leftPadding=0,
        rightPadding=0, topPadding=0, bottomPadding=0)], onPage=page_frame))
    cover = ParagraphStyle('Cover', parent=body, fontName='Papyon-Bold',
                           fontSize=35, leading=43, textColor=ACCENT)
    story = [Spacer(1, 30*mm), Paragraph('PAPYON', cover), Spacer(1, 8*mm),
             Paragraph(inline(title, True), ParagraphStyle('CoverSubtitle', parent=section)),
             Paragraph(inline(subtitle, True), body),
             Spacer(1, 12*mm), HRFlowable(width='100%', color=ACCENT),
             Spacer(1, 8*mm), Paragraph('Proje Apartman Yönetimi<br/>ASP.NET Core MVC · Database First', body),
             Paragraph(inline('Proje tarihi: ' + metadata['Proje tarihi'], True)
                       if 'Proje tarihi' in metadata else 'Güncelleme tarihi: 4 Aralık 2026', body)]
    if authors:
        story.extend([Spacer(1, 8*mm), Paragraph('Hazırlayanlar', ParagraphStyle('CoverAuthors', parent=sub))])
        emails = [metadata.get('Öğrenci e-posta adresi'), metadata.get('İkinci öğrenci e-posta adresi')]
        for author, email in zip(authors, emails):
            story.append(Paragraph(inline(author, True), body))
            if email:
                story.append(Paragraph(inline('E-posta: ' + email, True), body))
            story.append(Spacer(1, 3*mm))
    if metadata.get('GitHub deposu'):
        story.extend([Spacer(1, 4*mm),
                      Paragraph('GitHub deposu', ParagraphStyle('CoverRepository', parent=sub)),
                      Paragraph(inline(metadata['GitHub deposu'], True), body)])
    story.append(PageBreak())
    toc = TableOfContents()
    toc.tableStyle = TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ])
    toc.levelStyles = [ParagraphStyle('Toc0', parent=body, fontSize=9.3, leading=12, leftIndent=0,
                                      firstLineIndent=0, spaceBefore=4, spaceAfter=0),
                       ParagraphStyle('Toc1', parent=body, fontSize=8.5, leading=11, leftIndent=12,
                                      firstLineIndent=0, spaceBefore=2, spaceAfter=0)]
    story.extend([Paragraph('İçindekiler', ParagraphStyle('ContentsHeading', parent=section)), toc, PageBreak()])
    for kind, extra, value in blocks(source.read_text(encoding='utf-8')):
        if kind == 'heading':
            # Kaynak başlığı kapakta zaten var; bölüm seviyelerini düzleştir.
            if extra == 1:
                continue
            story.append(Paragraph(inline(value, True), section if extra == 2 else sub))
        elif kind == 'code':
            wrapped = '\n'.join('\n'.join(textwrap.wrap(line.expandtabs(4), width=88,
                replace_whitespace=False, drop_whitespace=False)) or ' ' for line in value.splitlines())
            story.append(Preformatted(wrapped, code_style, maxLineLength=110))
        elif kind == 'table':
            count = max(len(row) for row in value)
            rows = [[Paragraph(inline(c, True), small) for c in row] + ['']*(count-len(row)) for row in value]
            table = LongTable(rows, colWidths=[doc.width/count]*count, repeatRows=1, hAlign='LEFT')
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dcefeb')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f8f9')]),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
                ('LINEBELOW', (0, 0), (-1, 0), .7, ACCENT),
            ]))
            story.extend([KeepTogether([table]) if len(rows) <= 5 else table, Spacer(1, 9)])
        elif kind == 'item':
            story.append(Paragraph(extra + ' ' + inline(value, True), body))
        elif kind == 'image':
            path = (source.parent / value).resolve()
            if path.is_file():
                img = Image(str(path))
                img._restrictSize(doc.width, doc.height - 55*mm)
                figure = [img, Paragraph(inline(extra, True), small), Spacer(1, 10)]
                if 'screenshots' in path.parts:
                    # Kısa ekran başlığı/açıklaması görselden ayrı sayfada kalmasın.
                    intro = []
                    while story and isinstance(story[-1], Paragraph) and story[-1].style.name == 'Body':
                        intro.insert(0, story.pop())
                    if story and isinstance(story[-1], Paragraph) and story[-1].style.name == 'Subsection':
                        intro.insert(0, story.pop())
                        story.append(KeepTogether(intro + figure))
                    else:
                        story.extend(intro + figure)
                else:
                    story.extend(figure)
        elif kind == 'rule':
            story.extend([Spacer(1, 5), HRFlowable(width='100%', color=colors.HexColor('#d9e4e7'))])
        else:
            story.append(Paragraph(inline(value, True), body))
    doc.multiBuild(story)


def create_html(source, output, title):
    chunks = []
    navigation = []
    for idx, (kind, extra, value) in enumerate(blocks(source.read_text(encoding='utf-8'))):
        if kind == 'heading':
            chunks.append(f'<h{extra} id="b{idx}">{inline(value)}</h{extra}>')
            if extra == 2:
                navigation.append(f'<a href="#b{idx}">{inline(value)}</a>')
        elif kind == 'code':
            chunks.append(f'<pre><code>{escape(value)}</code></pre>')
        elif kind == 'table':
            chunks.append('<div class="table-wrap"><table>')
            for n, row in enumerate(value):
                tag = 'th' if n == 0 else 'td'
                chunks.append('<tr>' + ''.join(f'<{tag}>{inline(c)}</{tag}>' for c in row) + '</tr>')
            chunks.append('</table></div>')
        elif kind == 'item':
            chunks.append(f'<p class="item">{extra} {inline(value)}</p>')
        elif kind == 'rule':
            chunks.append('<hr>')
        elif kind == 'image':
            image_path = escape(value, quote=True)
            chunks.append(f'<figure><a href="{image_path}"><img src="{image_path}" alt="{escape(extra, quote=True)}"></a><figcaption>{escape(extra)}</figcaption></figure>')
        else:
            chunks.append(f'<p>{inline(value)}</p>')
    css = '''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f2f6f7;color:#182f3b;font:17px/1.75 system-ui,sans-serif}header{padding:36px max(24px,calc((100vw - 1160px)/2));background:#133e43;color:white}header b{font-size:30px}main{display:grid;grid-template-columns:250px minmax(0,1fr);gap:42px;max-width:1160px;margin:35px auto;padding:0 24px}nav{position:sticky;top:20px;align-self:start;max-height:90vh;overflow:auto;font-size:14px}nav a{display:block;margin:9px 0;color:#087f75}article{background:white;padding:35px 42px;border-radius:15px;min-width:0}h1{font-size:32px;line-height:1.25}h2{font-size:25px;color:#087f75;margin-top:42px;scroll-margin-top:24px}h3{font-size:20px;margin-top:28px}a{color:#087f75}pre{padding:18px;background:#152f3b;color:#f1f9fa;overflow:auto;border-radius:8px;font:13px/1.7 ui-monospace,monospace}code{font-family:ui-monospace,monospace;overflow-wrap:anywhere}p code,td code{background:#edf3f5;padding:2px 4px;border-radius:3px}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;vertical-align:top;padding:12px;border-bottom:1px solid #dce6e9}th{background:#dcefeb}.table-wrap{overflow-x:auto}.item{padding-left:10px}img{max-width:100%}figure{margin:24px 0}figcaption{font-size:14px;color:#51636d}@media(max-width:800px){main{display:block;margin-top:20px}nav{position:static;max-height:none;margin-bottom:25px}article{padding:24px}h1{font-size:27px}}@media print{header,nav{display:none}main{display:block;margin:0;padding:0}article{padding:0}pre{white-space:pre-wrap;color:black;background:#edf3f5}h2,h3{break-after:avoid}tr{break-inside:avoid}}'''
    output.write_text('<!doctype html><html lang="tr"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{escape(title)} · Papyon</title><style>{css}</style></head><body>'
        '<header><b>PAPYON</b><div>'
        + ('Proje Apartman Yönetimi · Web Programlama Proje Raporu' if source.name == 'RAPOR.md'
           else 'Proje Apartman Yönetimi · Öğrenme ve sunum paketi') + '</div></header>'
        f'<main><nav aria-label="İçindekiler"><strong>İçindekiler</strong>{"".join(navigation)}</nav>'
        f'<article>{"".join(chunks)}</article></main></body></html>', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--title', default='Papyon Proje Rehberi')
    args = parser.parse_args()
    register_fonts()
    if args.source:
        if not args.output:
            parser.error('--source kullanırken --output da gereklidir')
        jobs = [(args.source, args.output, args.title,
                 'BLM5227 · Web Programlama' if args.source.name == 'RAPOR.md'
                 else 'Uygulama üzerinden adım adım açıklamalar')]
    else:
        jobs = [(ROOT/'docs/PROJE_REHBERI.md', ROOT/'docs/PAPYON_REHBERI.pdf',
                 'Sıfırdan Papyon Proje Rehberi', '.NET bilmeyenler için kod, veritabanı ve ekranların açıklaması'),
                (ROOT/'docs/RAPOR.md', ROOT/'docs/RAPOR.pdf',
                 'Web Programlama Proje Raporu', 'BLM5227 · Web Programlama')]
    for source, output, title, subtitle in jobs:
        if not source.exists():
            raise SystemExit(f'Kaynak belge bulunamadı: {source}')
        output.parent.mkdir(parents=True, exist_ok=True)
        create_pdf(source, output, title, subtitle)
        create_html(source, output.with_suffix('.html'), title)
        print(f'{output}\n{output.with_suffix(".html")}')


if __name__ == '__main__':
    main()
