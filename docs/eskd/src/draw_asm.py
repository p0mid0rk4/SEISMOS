# -*- coding: utf-8 -*-
"""Сборочный чертёж СЕЙСМОС.А2.000 «Модуль в корпусе» (А3, 2:1)."""
import os
import sys

from reportlab.lib.pagesizes import A3
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render
from draw_lid import (AXIS, DASH, LW, THIN, View, arrow, dim_h, dim_v, hatch,
                      leader, line, rect)
from render import draw_stamp

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out",
                   "20_SB_SISMOS-A2.000.pdf")

W, H = A3


def pos(c, x, y, tx, ty, num):
    """Полка-выноска с номером позиции."""
    line(c, x, y, tx, ty, THIN)
    r = 3.2 * mm
    c.setLineWidth(THIN)
    c.circle(tx, ty, r, stroke=1, fill=0)
    c.setFont("DV-B", 8)
    c.drawCentredString(tx, ty - 1.4, str(num))


def section(c, ox, oy):
    v = View(c, ox, oy)

    # наружный контур
    outer = [(-19, 45), (-17, 45), (-17, 0), (-4, 0), (0, -10.3), (4, 0),
             (17, 0), (17, 45), (19, 45), (19, 49), (18, 49), (18, 88),
             (-18, 88), (-18, 49), (-19, 49)]
    v.poly(outer)

    # внутренняя полость
    cav = [(-14.5, 4), (14.5, 4), (14.5, 49), (15.5, 49), (15.5, 85.5),
           (-15.5, 85.5), (-15.5, 49), (-14.5, 49)]
    v.poly(cav)

    # штриховка стенок
    hatch(c, [v.p(-17, 0), v.p(-14.5, 0), v.p(-14.5, 45), v.p(-17, 45)])
    hatch(c, [v.p(14.5, 0), v.p(17, 0), v.p(17, 45), v.p(14.5, 45)])
    hatch(c, [v.p(-19, 45), v.p(-14.5, 45), v.p(-14.5, 49), v.p(-19, 49)])
    hatch(c, [v.p(14.5, 45), v.p(19, 45), v.p(19, 49), v.p(14.5, 49)])
    hatch(c, [v.p(-18, 49), v.p(-15.5, 49), v.p(-15.5, 88), v.p(-18, 88)])
    hatch(c, [v.p(15.5, 49), v.p(18, 49), v.p(18, 88), v.p(15.5, 88)])
    hatch(c, [v.p(-15.5, 85.5), v.p(15.5, 85.5), v.p(15.5, 88), v.p(-15.5, 88)])
    hatch(c, [v.p(-17, 0), v.p(17, 0), v.p(17, 4), v.p(-17, 4)], 3.0 * mm)

    # геофон
    rect(c, *v.p(-12.7, 2), 25.4 * 2 * mm, 33 * 2 * mm)
    line(c, *v.p(0, 0), *v.p(0, 40), THIN, AXIS)

    # уплотнение
    for sx in (-1, 1):
        hatch(c, [v.p(12.85 * sx, 35), v.p(14.5 * sx, 35),
                  v.p(14.5 * sx, 45), v.p(12.85 * sx, 45)], 1.6 * mm)

    # платы
    for z in (52, 58, 64):
        rect(c, *v.p(-12.75, z), 25.5 * 2 * mm, 1.2 * 2 * mm, LW)

    # верхний компонент
    rect(c, *v.p(-8, 64), 16 * 2 * mm, 18.4 * 2 * mm)

    # винты М3
    for sx in (-1, 1):
        rect(c, *v.p(12.75 * sx - 1.5, 39), 3 * 2 * mm, 10 * 2 * mm, THIN)
        line(c, *v.p(12.75 * sx, 37), *v.p(12.75 * sx, 51), THIN, AXIS)

    # кабельные манжеты
    for sx in (-1, 1):
        rect(c, *v.p(19 * sx - 7 * sx, 42), 14 * 2 * mm, 10 * 2 * mm)
        line(c, *v.p(19 * sx, 47), *v.p(34 * sx, 47), THIN, AXIS)

    # размеры

    line(c, *v.p(18, 88), *v.p(30, 88), THIN)
    line(c, *v.p(18, 0), *v.p(30, 0), THIN)
    dim_v(c, v.p(0, 0)[1], v.p(0, 88)[1], v.p(33, 0)[0], "98,3", side=1)

    line(c, *v.p(17, 49), *v.p(24, 49), THIN)
    line(c, *v.p(17, 88), *v.p(24, 88), THIN)
    dim_v(c, v.p(0, 49)[1], v.p(0, 88)[1], v.p(23, 0)[0], "39", side=1)

    line(c, *v.p(-17, 0), *v.p(-24, 0), THIN)
    dim_v(c, v.p(0, 0)[1], v.p(0, 45)[1], v.p(-24, 0)[0], "45")

    dim_v(c, v.p(0, -10.3)[1], v.p(0, 0)[1], v.p(-24, 0)[0], "10,3")

    leader(c, *v.p(15.5, 80), *v.p(24, 76), "Ø31", to_right=True)
    leader(c, *v.p(18, 60), *v.p(24, 56), "Ø36", to_right=True)
    leader(c, *v.p(12.7, 20), *v.p(-26, 24), "Ø25,4", to_right=False)
    leader(c, *v.p(13.6, 40), *v.p(-26, 34), "Ø25,7", to_right=False)
    leader(c, *v.p(-8, 83.9), *v.p(-28, 87), "3,10", to_right=False)

    # позиции
    pos(c, *v.p(-16, 20), *v.p(-28, 12), 1)
    pos(c, *v.p(-17, 70), *v.p(-28, 78), 2)
    pos(c, *v.p(-13.6, 42), *v.p(-30, 44), 3)
    pos(c, *v.p(12.75, 44), *v.p(28, 40), 4)
    pos(c, *v.p(12.75, 61), *v.p(28, 62), 5)
    pos(c, *v.p(11, 12), *v.p(28, 14), 6)

    c.setFont("DV-B", 10)
    c.drawString(v.p(-19, 0)[0], v.p(0, 0)[1] - 32 * mm, "Модуль в корпусе. Разрез")


def view_top(c, ox, oy):
    v = View(c, ox, oy)
    rect(c, *v.p(-19, -25.4), 38 * 2 * mm, 50.8 * 2 * mm)
    c.setLineWidth(LW)
    c.circle(*v.p(0, 0), 18 * 2 * mm, stroke=1, fill=0)
    c.setLineWidth(THIN)
    c.setDash(DASH, 0)
    c.circle(*v.p(0, 0), 15.5 * 2 * mm, stroke=1, fill=0)
    c.setDash(AXIS, 0)
    c.circle(*v.p(0, 0), 16.1 * 2 * mm, stroke=1, fill=0)
    c.setDash([], 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = 12.75 * sx, 19.25 * sy
            c.setLineWidth(LW)
            c.circle(*v.p(cx, cy), 1.7 * 2 * mm, stroke=1, fill=0)
            c.circle(*v.p(cx, cy), 1.5 * 2 * mm, stroke=1, fill=0)
            line(c, *v.p(cx - 3.4, cy), *v.p(cx + 3.4, cy), THIN, AXIS)
            line(c, *v.p(cx, cy - 3.4), *v.p(cx, cy + 3.4), THIN, AXIS)
    line(c, *v.p(-22, 0), *v.p(22, 0), THIN, AXIS)
    line(c, *v.p(0, -28), *v.p(0, 28), THIN, AXIS)

    line(c, *v.p(-19, 25.4), *v.p(-19, 32), THIN)
    line(c, *v.p(19, 25.4), *v.p(19, 32), THIN)
    dim_h(c, v.p(-19, 0)[0], v.p(19, 0)[0], v.p(0, 32)[1], "38")

    line(c, *v.p(19, -25.4), *v.p(27, -25.4), THIN)
    line(c, *v.p(19, 25.4), *v.p(27, 25.4), THIN)
    dim_v(c, v.p(0, -25.4)[1], v.p(0, 25.4)[1], v.p(27, 0)[0], "50,8", side=1)

    pos(c, *v.p(-12.75, 19.25), *v.p(-28, 30), 4)
    pos(c, *v.p(0, 16.1), *v.p(26, 12), 2)

    c.setFont("DV-B", 10)
    c.drawString(v.p(-19, 0)[0], v.p(0, -25.4)[1] - 18 * mm, "Вид сверху")


def tech(c, x, y):
    c.setFont("DV-B", 9)
    c.drawString(x, y, "Технические требования")
    c.setFont("DV", 8)
    items = [
        "1. * Размеры для справок. Сборка: SEISMOS_A2_With_Lid.step.",
        "2. Перед сборкой проверить комплектность модуля СЕЙСМОС.А2",
        "   и отсутствие повреждений уплотнения.",
        "3. Герметик наносить в паз крышки 1,6 × 0,8 непрерывным слоем.",
        "4. Крышку крепить четырьмя винтами М3×10, затягивать",
        "   равномерно крест-накрест. Под полкой остаётся 6 мм винта.",
        "5. Геофон устанавливать через уплотнение, посадка Ø25,7.",
        "6. Зазор над верхним компонентом 3,10 мм.",
        "7. Герметичность корпуса в сборе — не ниже IP67.",
        "8. Маркировать обозначением и заводским номером.",
    ]
    yy = y - 5.0 * mm
    for it in items:
        c.drawString(x, yy, it)
        yy -= 4.2 * mm


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    c = canvas.Canvas(OUT, pagesize=A3)
    c.setTitle("СЕЙСМОС.А2.000 СБ Модуль в корпусе")

    c.setLineWidth(0.9)
    c.rect(render.LEFT, render.BOTTOM, W - render.LEFT - render.RIGHT,
           H - render.TOP - render.BOTTOM)
    meta = {"code": "СЕЙСМОС.А2.000 СБ",
            "title_lines": ["Модуль в корпусе", "Сборочный чертёж"],
            "lit": "О", "mass": "—", "scale": "2:1", "page": 1, "total": 1}
    draw_stamp(c, render.LEFT, render.BOTTOM, meta, 2)

    section(c, 88 * mm, 108 * mm)
    view_top(c, 222 * mm, 268 * mm)
    tech(c, 168 * mm, 178 * mm)

    c.showPage()
    c.save()
    print("готово:", OUT, os.path.getsize(OUT), "байт")


if __name__ == "__main__":
    main()
