# -*- coding: utf-8 -*-
"""Рендер документов ЕСКД: рамка по ГОСТ 2.104, основная надпись форма 2 / 2а."""
import os

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("DV", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DV-B", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))
_ob = os.path.join(FONT_DIR, "DejaVuSans-Oblique.ttf")
if os.path.exists(_ob):
    pdfmetrics.registerFont(TTFont("DV-I", _ob))

LEFT = 20 * mm
RIGHT = 5 * mm
TOP = 5 * mm
BOTTOM = 5 * mm

ST = {
    "h1": ParagraphStyle("h1", fontName="DV-B", fontSize=11, leading=15,
                         spaceBefore=8, spaceAfter=5, alignment=TA_LEFT),
    "h2": ParagraphStyle("h2", fontName="DV-B", fontSize=10.5, leading=14,
                         spaceBefore=6, spaceAfter=3, alignment=TA_LEFT),
    "p": ParagraphStyle("p", fontName="DV", fontSize=10, leading=14,
                        spaceAfter=3, alignment=TA_JUSTIFY, firstLineIndent=12),
    "pn": ParagraphStyle("pn", fontName="DV", fontSize=10, leading=14,
                         spaceAfter=3, alignment=TA_JUSTIFY),
    "li": ParagraphStyle("li", fontName="DV", fontSize=10, leading=14,
                         spaceAfter=2, leftIndent=14, alignment=TA_JUSTIFY),
    "tc": ParagraphStyle("tc", fontName="DV", fontSize=9, leading=11.5, alignment=TA_LEFT),
    "tcc": ParagraphStyle("tcc", fontName="DV", fontSize=9, leading=11.5, alignment=TA_CENTER),
    "tb": ParagraphStyle("tb", fontName="DV-B", fontSize=9, leading=11.5, alignment=TA_CENTER),
    "title": ParagraphStyle("title", fontName="DV-B", fontSize=13, leading=17,
                            alignment=TA_CENTER, spaceAfter=10),
}


def _line(c, x1, y1, x2, y2, w=0.5):
    c.setLineWidth(w)
    c.line(x1, y1, x2, y2)


def _cell(c, x, y, w, h, text="", font="DV", size=7, align="c", pad=1.2):
    if not text:
        return
    c.setFont(font, size)
    if align == "c":
        c.drawCentredString(x + w / 2.0, y + h / 2.0 - size * 0.35, text)
    else:
        c.drawString(x + pad, y + h / 2.0 - size * 0.35, text)


def draw_stamp(c, x0, y0, meta, form):
    """Основная надпись: form=2 — первый лист 185x55, form=2a — последующие 185x15."""
    h = 55 if form == 2 else 15
    w = 185 * mm
    c.setLineWidth(0.7)
    c.rect(x0, y0, w, h * mm)

    col = [7, 10, 23, 15, 10]
    xs = [x0]
    for cw in col:
        xs.append(xs[-1] + cw * mm)
    left_w = 65 * mm
    rx = x0 + left_w

    if form == 2:
        for y in (40, 45, 50, 55):
            _line(c, x0, y0 + y * mm, rx, y0 + y * mm)
        for x in xs[1:-1]:
            _line(c, x, y0 + 40 * mm, x, y0 + 55 * mm)
            _line(c, x, y0 + 5 * mm, x, y0 + 40 * mm)

        heads = ["Изм.", "Лист", "№ докум.", "Подп.", "Дата"]
        for i, t in enumerate(heads):
            _cell(c, xs[i], y0 + 50 * mm, col[i] * mm, 5 * mm, t, size=6.5)

        labels = ["Разраб.", "Пров.", "Т. контр.", "Н. контр.", "Утв."]
        y = 35
        for lab in labels:
            _cell(c, x0, y0 + y * mm, 17 * mm, 7 * mm, lab, align="l")
            _line(c, x0 + 17 * mm, y0 + y * mm, x0 + 17 * mm, y0 + (y + 7) * mm)
            _line(c, x0 + 40 * mm, y0 + y * mm, x0 + 40 * mm, y0 + (y + 7) * mm)
            _line(c, x0 + 55 * mm, y0 + y * mm, x0 + 55 * mm, y0 + (y + 7) * mm)
            _line(c, x0, y0 + y * mm, rx, y0 + y * mm)
            y -= 7

        _line(c, rx, y0 + 40 * mm, x0 + w, y0 + 40 * mm)
        _cell(c, rx, y0 + 40 * mm, 120 * mm, 15 * mm, meta.get("code", ""), font="DV-B", size=14)

        _line(c, rx, y0 + 15 * mm, x0 + w, y0 + 15 * mm)
        _line(c, rx + 70 * mm, y0 + 15 * mm, rx + 70 * mm, y0 + 40 * mm)
        lines = meta.get("title_lines") or [meta.get("title", "")]
        yy = y0 + 33 * mm
        c.setFont("DV-B", 9)
        for ln in lines[:3]:
            c.drawCentredString(rx + 35 * mm, yy, ln)
            yy -= 6 * mm

        for i, (lab, val) in enumerate([("Лит.", meta.get("lit", "О")),
                                        ("Масса", meta.get("mass", "—")),
                                        ("Масштаб", meta.get("scale", "—"))]):
            yb = y0 + (35 - i * 5) * mm
            _line(c, rx + 70 * mm, yb, x0 + w, yb)
            _cell(c, rx + 70 * mm, yb, 18 * mm, 5 * mm, lab, size=6.5)
            _cell(c, rx + 88 * mm, yb, 32 * mm, 5 * mm, str(val), size=8)
        _line(c, rx + 88 * mm, y0 + 25 * mm, rx + 88 * mm, y0 + 40 * mm)

        _line(c, rx + 70 * mm, y0 + 20 * mm, x0 + w, y0 + 20 * mm)
        _cell(c, rx + 70 * mm, y0 + 20 * mm, 20 * mm, 5 * mm, "Лист", size=6.5)
        _cell(c, rx + 70 * mm, y0 + 15 * mm, 20 * mm, 5 * mm, "Листов", size=6.5)
        _line(c, rx + 90 * mm, y0 + 20 * mm, rx + 90 * mm, y0 + 25 * mm)
    else:
        for x in xs[1:-1]:
            _line(c, x, y0, x, y0 + 15 * mm)
        heads = ["Изм.", "Лист", "№ докум.", "Подп.", "Дата"]
        for i, t in enumerate(heads):
            _cell(c, xs[i], y0 + 10 * mm, col[i] * mm, 5 * mm, t, size=6.5)
        for y in (5, 10):
            _line(c, x0, y0 + y * mm, x0 + w, y0 + y * mm)
        code = meta.get("code", "")
        _cell(c, rx, y0 + 5 * mm, 88 * mm, 10 * mm, code, font="DV-B",
              size=11 if len(code) <= 20 else 9)
        _cell(c, rx + 90 * mm, y0 + 5 * mm, 15 * mm, 10 * mm, "Лист", size=6.5)
        _line(c, rx + 90 * mm, y0, rx + 90 * mm, y0 + 15 * mm)
        _line(c, rx + 105 * mm, y0, rx + 105 * mm, y0 + 15 * mm)

    if form == 2:
        _cell(c, rx + 90 * mm, y0 + 20 * mm, 30 * mm, 5 * mm, str(meta.get("page", "")), size=8)
        _cell(c, rx + 90 * mm, y0 + 15 * mm, 30 * mm, 5 * mm, str(meta.get("total", "")), size=8)
    else:
        _cell(c, rx + 105 * mm, y0 + 5 * mm, 15 * mm, 10 * mm, str(meta.get("page", "")), size=8)


def draw_page(c, doc, meta, first):
    W, H = doc.pagesize
    c.saveState()
    c.setLineWidth(0.9)
    c.rect(LEFT, BOTTOM, W - LEFT - RIGHT, H - TOP - BOTTOM)
    draw_stamp(c, LEFT, BOTTOM, meta, 2 if first else 21)
    c.restoreState()


def build_pdf(path, meta, blocks, total=None):
    doc = BaseDocTemplate(
        path, pagesize=A4,
        leftMargin=LEFT, rightMargin=RIGHT, topMargin=TOP, bottomMargin=BOTTOM,
        title=meta.get("code", ""), author="СЕЙСМОС",
    )
    W, H = A4
    text_x = LEFT + 5 * mm
    text_w = W - LEFT - RIGHT - 10 * mm

    first_frame = Frame(text_x, BOTTOM + 60 * mm, text_w,
                        H - TOP - BOTTOM - 60 * mm - 3 * mm, id="first",
                        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    later_frame = Frame(text_x, BOTTOM + 20 * mm, text_w,
                        H - TOP - BOTTOM - 20 * mm - 3 * mm, id="later",
                        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

    def on_first(c, d):
        meta["page"] = 1
        meta["total"] = total or 1
        draw_page(c, d, meta, True)
        d.handle_nextPageTemplate("later")

    def on_later(c, d):
        meta["page"] = d.page
        meta["total"] = total or 1
        draw_page(c, d, meta, False)

    doc.addPageTemplates([
        PageTemplate(id="first", frames=[first_frame], onPage=on_first),
        PageTemplate(id="later", frames=[later_frame], onPage=on_later),
    ])

    story = []
    for kind, payload in blocks:
        if kind == "h1":
            story.append(Paragraph(payload, ST["h1"]))
        elif kind == "h2":
            story.append(Paragraph(payload, ST["h2"]))
        elif kind == "p":
            story.append(Paragraph(payload, ST["p"]))
        elif kind == "pn":
            story.append(Paragraph(payload, ST["pn"]))
        elif kind == "li":
            story.append(Paragraph("— " + payload, ST["li"]))
        elif kind == "title":
            story.append(Paragraph(payload, ST["title"]))
        elif kind == "spacer":
            story.append(Spacer(1, payload * mm))
        elif kind == "pagebreak":
            story.append(PageBreak())
        elif kind == "table":
            rows, widths = payload
            data = []
            for i, row in enumerate(rows):
                data.append([Paragraph(str(cell), ST["tb"] if i == 0 else ST["tc"]) for cell in row])
            t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
            t.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, (0, 0, 0)),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BACKGROUND", (0, 0), (-1, 0), (0.92, 0.94, 0.97)),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
            ]))
            story.append(t)
            story.append(Spacer(1, 3 * mm))
        else:
            raise ValueError(kind)

    doc.build(story)
    return doc.page


def render(path, meta, blocks):
    pages = build_pdf(path, dict(meta), blocks)
    build_pdf(path, dict(meta), blocks, total=pages)
    return pages
