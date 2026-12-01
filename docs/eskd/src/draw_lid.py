# -*- coding: utf-8 -*-
"""Чертёж детали «Крышка» (СЕЙСМОС.А2.100) по модели SEISMOS_A2_Lid.step."""
import math
import os
import sys

from reportlab.lib.pagesizes import A3
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render
from render import draw_stamp

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out",
                   "18_DETAL_KORPUS_KRYSHKA.pdf")

SC = 2.0
LW = 0.9
THIN = 0.4
DASH = [4, 2]
AXIS = [12, 3, 2, 3]

W, H = A3


def line(c, x1, y1, x2, y2, w=LW, dash=None):
    c.saveState()
    c.setLineWidth(w)
    if dash:
        c.setDash(list(dash), 0)
    c.line(x1, y1, x2, y2)
    c.restoreState()


def rect(c, x, y, w, h, width=LW, dash=None):
    c.saveState()
    c.setLineWidth(width)
    if dash:
        c.setDash(list(dash), 0)
    c.rect(x, y, w, h, stroke=1, fill=0)
    c.restoreState()


def arrow(c, x, y, angle, size=2.6, half=0.55):
    a = math.radians(angle)
    x1 = x - size * math.cos(a) + half * math.sin(a)
    y1 = y - size * math.sin(a) - half * math.cos(a)
    x2 = x - size * math.cos(a) - half * math.sin(a)
    y2 = y - size * math.sin(a) + half * math.cos(a)
    c.saveState()
    c.setFillColorRGB(0, 0, 0)
    p = c.beginPath()
    p.moveTo(x, y)
    p.lineTo(x1, y1)
    p.lineTo(x2, y2)
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def dim_h(c, x1, x2, y, text, text_dy=2.2, size=8):
    line(c, x1, y, x2, y, THIN)
    arrow(c, x1, y, 180)
    arrow(c, x2, y, 0)
    c.setFont("DV", size)
    c.drawCentredString((x1 + x2) / 2.0, y + text_dy, text)


def dim_v(c, y1, y2, x, text, side=-1, size=8):
    line(c, x, y1, x, y2, THIN)
    arrow(c, x, y1, 270)
    arrow(c, x, y2, 90)
    c.saveState()
    c.setFont("DV", size)
    c.translate(x + side * 3.0, (y1 + y2) / 2.0)
    c.rotate(90)
    c.drawCentredString(0, 0, text)
    c.restoreState()


def leader(c, x, y, tx, ty, text, to_right=True, size=8):
    line(c, x, y, tx, ty, THIN)
    line(c, tx, ty, tx + (10 * mm if to_right else -10 * mm), ty, THIN)
    c.setFont("DV", size)
    if to_right:
        c.drawString(tx + 2 * mm, ty + 1.5, text)
    else:
        c.drawRightString(tx - 2 * mm, ty + 1.5, text)


def hatch(c, pts, step=2.2 * mm):
    c.saveState()
    p = c.beginPath()
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    p.close()
    c.clipPath(p, stroke=0, fill=0)
    xs = [pt[0] for pt in pts]
    ys = [pt[1] for pt in pts]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    c.setLineWidth(0.35)
    k = y0 - x1
    while k < y1 - x0:
        c.line(x0, x0 + k, x1, x1 + k)
        k += step
    c.restoreState()


class View:
    def __init__(self, c, ox, oy):
        self.c, self.ox, self.oy = c, ox, oy

    def p(self, x, y):
        return (self.ox + x * SC * mm, self.oy + y * SC * mm)

    def poly(self, pts, width=LW, dash=None):
        for i in range(len(pts)):
            a = self.p(*pts[i])
            b = self.p(*pts[(i + 1) % len(pts)])
            line(self.c, a[0], a[1], b[0], b[1], width, dash)


def view_front(c, ox, oy):
    v = View(c, ox, oy)
    v.poly([(0, 0), (38, 0), (38, 4), (0, 4)])
    v.poly([(1, 4), (37, 4), (37, 39), (1, 39)])
    v.poly([(3.5, 4), (34.5, 4), (34.5, 36.5), (3.5, 36.5)], THIN, DASH)
    line(c, *v.p(19, -4), *v.p(19, 43), THIN, AXIS)

    line(c, *v.p(0, 0), *v.p(0, -8), THIN)
    line(c, *v.p(38, 0), *v.p(38, -8), THIN)
    dim_h(c, v.p(0, 0)[0], v.p(38, 0)[0], v.p(0, -8)[1], "38", -9.0)

    line(c, *v.p(0, 4), *v.p(-7, 4), THIN)
    line(c, *v.p(0, 0), *v.p(-7, 0), THIN)
    dim_v(c, v.p(0, 0)[1], v.p(0, 4)[1], v.p(-7, 0)[0], "4")

    line(c, *v.p(0, 39), *v.p(-13, 39), THIN)
    dim_v(c, v.p(0, 0)[1], v.p(0, 39)[1], v.p(-13, 0)[0], "39")

    line(c, *v.p(38, 4), *v.p(46, 4), THIN)
    line(c, *v.p(38, 39), *v.p(46, 39), THIN)
    dim_v(c, v.p(0, 4)[1], v.p(0, 39)[1], v.p(46, 0)[0], "35", side=1)

    leader(c, *v.p(37, 28), *v.p(44, 32), "Ø36")
    leader(c, *v.p(34.5, 18), *v.p(44, 22), "Ø31")
    leader(c, *v.p(2.2, 12), *v.p(-10, 20), "2,5", to_right=False)

    c.setFont("DV-B", 10)
    c.drawString(v.p(0, 0)[0], v.p(0, 0)[1] - 34 * mm, "Вид спереди")
    c.setFont("DV", 7.5)
    c.drawString(v.p(0, 0)[0], v.p(0, 0)[1] - 38 * mm, "Масштаб 2:1")


def view_top(c, ox, oy):
    v = View(c, ox, oy)
    rect(c, *v.p(-19, -25.4), 38 * SC * mm, 50.8 * SC * mm)
    c.saveState()
    c.setLineWidth(LW)
    c.circle(*v.p(0, 0), 18 * SC * mm, stroke=1, fill=0)
    c.setLineWidth(THIN)
    c.setDash(DASH, 0)
    c.circle(*v.p(0, 0), 15.5 * SC * mm, stroke=1, fill=0)
    c.setDash(AXIS, 0)
    c.circle(*v.p(0, 0), 16.1 * SC * mm, stroke=1, fill=0)
    c.restoreState()

    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = 12.75 * sx, 19.25 * sy
            c.setLineWidth(LW)
            c.circle(*v.p(cx, cy), 1.7 * SC * mm, stroke=1, fill=0)
            line(c, *v.p(cx - 3.2, cy), *v.p(cx + 3.2, cy), THIN, AXIS)
            line(c, *v.p(cx, cy - 3.2), *v.p(cx, cy + 3.2), THIN, AXIS)

    line(c, *v.p(-21.5, 0), *v.p(21.5, 0), THIN, AXIS)
    line(c, *v.p(0, -28), *v.p(0, 28), THIN, AXIS)

    line(c, *v.p(-21, 0), *v.p(21, 0), 1.2, [10, 2, 2, 2])
    for sx in (-1, 1):
        arrow(c, *v.p(21 * sx, 0), 270, 3.4, 0.8)
        c.setFont("DV-B", 10)
        c.drawCentredString(v.p(24.5 * sx, 0)[0], v.p(0, 2.2)[1], "А")

    line(c, *v.p(-19, 25.4), *v.p(-19, 32), THIN)
    line(c, *v.p(19, 25.4), *v.p(19, 32), THIN)
    dim_h(c, v.p(-19, 0)[0], v.p(19, 0)[0], v.p(0, 32)[1], "38")

    line(c, *v.p(-19, -25.4), *v.p(-26, -25.4), THIN)
    line(c, *v.p(-19, 25.4), *v.p(-26, 25.4), THIN)
    dim_v(c, v.p(0, -25.4)[1], v.p(0, 25.4)[1], v.p(-26, 0)[0], "50,8")

    line(c, *v.p(19, -19.25), *v.p(28, -19.25), THIN)
    line(c, *v.p(19, 19.25), *v.p(28, 19.25), THIN)
    dim_v(c, v.p(0, -19.25)[1], v.p(0, 19.25)[1], v.p(28, 0)[0], "38,5", side=1)

    line(c, *v.p(-12.75, -25.4), *v.p(-12.75, -33), THIN)
    line(c, *v.p(12.75, -25.4), *v.p(12.75, -33), THIN)
    dim_h(c, v.p(-12.75, 0)[0], v.p(12.75, 0)[0], v.p(0, -33)[1], "25,5", -9.0)

    leader(c, *v.p(-12.75, 19.25), *v.p(-25, 31), "4 отв. Ø3,4", to_right=False)

    c.setFont("DV", 9)
    c.drawCentredString(v.p(0, 0)[0], v.p(0, 6)[1], "Ø31")
    c.drawCentredString(v.p(0, 0)[0], v.p(0, 12)[1], "Ø36")

    c.setFont("DV-B", 10)
    c.drawString(v.p(-19, 0)[0], v.p(0, -25.4)[1] - 35 * mm, "Вид сверху")


def view_section(c, ox, oy):
    v = View(c, ox, oy)
    v.poly([(0, 0), (38, 0), (38, 4), (37, 4), (37, 39), (1, 39), (1, 4), (0, 4)])
    v.poly([(3.5, 4), (34.5, 4), (34.5, 36.5), (3.5, 36.5)])

    hatch(c, [v.p(0, 0), v.p(3.5, 0), v.p(3.5, 4), v.p(1, 4), v.p(1, 39), v.p(0, 39)])
    hatch(c, [v.p(34.5, 0), v.p(38, 0), v.p(38, 39), v.p(37, 39), v.p(37, 4), v.p(34.5, 4)])
    hatch(c, [v.p(1, 36.5), v.p(37, 36.5), v.p(37, 39), v.p(1, 39)])

    for x0 in (3.5, 32.9):
        line(c, *v.p(x0, 0), *v.p(x0, 0.8))
        line(c, *v.p(x0 + 1.6, 0), *v.p(x0 + 1.6, 0.8))
        line(c, *v.p(x0, 0.8), *v.p(x0 + 1.6, 0.8))

    line(c, *v.p(19, -4), *v.p(19, 43), THIN, AXIS)

    line(c, *v.p(0, 39), *v.p(0, 45), THIN)
    line(c, *v.p(3.5, 39), *v.p(3.5, 45), THIN)
    dim_h(c, v.p(0, 0)[0], v.p(3.5, 0)[0], v.p(0, 45)[1], "3,5")

    line(c, *v.p(34.5, 39), *v.p(34.5, 45), THIN)
    line(c, *v.p(38, 39), *v.p(38, 45), THIN)
    dim_h(c, v.p(34.5, 0)[0], v.p(38, 0)[0], v.p(0, 45)[1], "3,5")

    line(c, *v.p(38, 36.5), *v.p(45, 36.5), THIN)
    line(c, *v.p(38, 39), *v.p(45, 39), THIN)
    dim_v(c, v.p(0, 36.5)[1], v.p(0, 39)[1], v.p(45, 0)[0], "2,5", side=1)

    leader(c, *v.p(4.3, 0.4), *v.p(-9, -9), "1,6×0,8", to_right=False)

    c.setFont("DV-B", 10)
    c.drawString(v.p(0, 0)[0], v.p(0, 0)[1] - 12 * mm, "Разрез А–А")


def tech_requirements(c, x, y):
    c.setFont("DV-B", 9)
    c.drawString(x, y, "Технические требования")
    c.setFont("DV", 8)
    items = [
        "1. Размеры для справок. Модель: SEISMOS_A2_Lid.step.",
        "2. Материал и покрытие — по корпусу изделия; в модели не заданы.",
        "3. Неуказанные предельные отклонения размеров: ±0,2 мм.",
        "4. Неуказанные радиусы 1 мм. Острые кромки притупить.",
        "5. Отверстия Ø3,4 — 4 шт., по осям 25,5 × 38,5, под винты М3×10.",
        "   В исходной модели отверстия Ø2,5: при гладком исполнении",
        "   нарезать резьбу М3.",
        "6. Паз 1,6 × 0,8 — под наносимый герметик.",
        "7. Герметичность в сборе с корпусом — IP67, проверять на образце.",
    ]
    yy = y - 5.0 * mm
    for it in items:
        c.drawString(x, yy, it)
        yy -= 4.2 * mm


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    c = canvas.Canvas(OUT, pagesize=A3)
    c.setTitle("СЕЙСМОС.А2.100 Крышка. Чертёж детали")

    c.setLineWidth(0.9)
    c.rect(render.LEFT, render.BOTTOM, W - render.LEFT - render.RIGHT,
           H - render.TOP - render.BOTTOM)
    meta = {"code": "СЕЙСМОС.А2.100",
            "title_lines": ["Крышка", "Чертёж детали"],
            "lit": "О", "mass": "—", "scale": "2:1", "page": 1, "total": 1}
    draw_stamp(c, render.LEFT, render.BOTTOM, meta, 2)

    view_front(c, 62 * mm, 250 * mm)
    view_top(c, 215 * mm, 270 * mm)
    view_section(c, 62 * mm, 120 * mm)
    tech_requirements(c, 158 * mm, 162 * mm)

    c.showPage()
    c.save()
    print("готово:", OUT, os.path.getsize(OUT), "байт")


if __name__ == "__main__":
    main()
