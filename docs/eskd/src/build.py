# -*- coding: utf-8 -*-
"""Сборка комплекта документов."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import content_hw
import content_sw
import content_sys
from render import render

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

ASCII = {
    "01_VD": "SISMOS-A2_VD", "02_VP": "SISMOS-A2_VP", "03_PZ": "SISMOS-A2_PZ",
    "04_PM": "SISMOS-A2_PM", "05_PS": "SISMOS-A2_PS", "06_TU": "SISMOS-A2_TU",
    "07_RE1": "SISMOS-A2_RE1", "08_IM": "SISMOS-A2_IM", "09_ED": "SISMOS-A2_ED",
    "10_SW_SPEC": "SISMOS-PO_SPEC", "11_SW_TZ": "SISMOS-PO_TZ",
    "12_SW_13": "SISMOS-PO_13-01", "13_SW_31": "SISMOS-PO_31-01",
    "14_SW_34": "SISMOS-PO_34-01", "15_SW_32": "SISMOS-PO_32-01",
    "16_SYS_TU": "SISMOS_TU", "17_SYS_PS": "SISMOS_PS",
}


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest = []
    for prefix, factory in content_hw.DOCS + content_sw.DOCS + content_sys.DOCS:
        meta, blocks = factory()
        safe = ASCII.get(prefix, "doc")
        path = os.path.join(OUT, "%s_%s.pdf" % (prefix, safe))
        pages = render(path, meta, blocks)
        manifest.append((meta["code"], meta["title"], os.path.basename(path), pages,
                         os.path.getsize(path)))
        print("%-22s %-46s %2d л.  %6.1f КБ" % (meta["code"], meta["title"], pages,
                                                os.path.getsize(path) / 1024.0))

    with open(os.path.join(OUT, "manifest.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["Обозначение", "Наименование", "Файл", "Листов", "Размер, байт"])
        w.writerows(manifest)
    print("\nвсего документов:", len(manifest), "| листов:",
          sum(m[3] for m in manifest))


if __name__ == "__main__":
    main()
