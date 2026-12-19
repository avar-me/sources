#!/usr/bin/env python3
"""Hand-verified row fixes for paremii OCR pages (checked against the scans).

Each fix is an exact substring replacement on books/paremii/out/pNNN.html;
idempotent (a fix whose `old` is gone and whose `new` is present is skipped).
Run on the OCR host:  python fix_paremii_rows.py [books_dir]
"""
from __future__ import annotations

import sys
from pathlib import Path

BOOKS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/home/ubuntu/av-books-ocr/books")
OUT = BOOKS / "paremii" / "out"

FIXES = [
    # p39: the definition of «Газ/алъ/алъул, ххам» was glued to the previous
    # row (Гажи) and its own row lost its definition cell (row dropped by parser).
    (39, "<br>Гьорлъан канлъи бихьулеб тӀеренаб ххам</td></tr>", "</td></tr>"),
    (39, "<tr><td>Газ/алъ/алъул, ххам</td></tr>",
         "<tr><td>Газ/алъ/алъул, ххам</td><td>Гьорлъан канлъи бихьулеб тӀеренаб ххам</td></tr>"),
    # p118: first printed line "2. Духовка. 3. Кура гӀор (Грузия) Кочегар," is the
    # continuation of the previous page's entry, not part of «Корогъан».
    (118, "<tr><td>Корогъан</td><td>2. Духовка. 3. Кура гӀор (Грузия) Кочегар, Истопник, печник, кочегар</td></tr>",
          "<tr><td></td><td>2. Духовка. 3. Кура гӀор (Грузия) Кочегар,</td></tr>\n"
          "<tr><td>Корогъан</td><td>Истопник, печник, кочегар</td></tr>"),
    # p189: headword printed «Пуркъан» (between ПунцӀураб and Пурман), not «Къуръан».
    (189, "<tr><td>Къуръан</td><td>Священное Писание.", "<tr><td>Пуркъан</td><td>Священное Писание."),
    # p221: «АхӀун Къуръан цӀали» belongs to Тажвид (next row), duplicated into the
    # continuation row.
    (221, "развалюха, (ирон.) <i>АхӀун Къуръан цӀали</i></td></tr>", "развалюха, (ирон.)</td></tr>"),
    # p226: «Потник, (кьолода гьоркье тӀамулеб)» belongs to Терлек (next row).
    (226, " Потник, <i>(кьолода гьоркье тӀамулеб)</i></td></tr>\n<tr><td>Терлек", "</td></tr>\n<tr><td>Терлек"),
]


def main() -> None:
    for page, old, new in FIXES:
        path = OUT / f"p{page:03d}.html"
        text = path.read_text(encoding="utf-8")
        if old in text:
            if text.count(old) != 1:
                raise SystemExit(f"p{page}: pattern not unique: {old[:50]!r}")
            path.write_text(text.replace(old, new), encoding="utf-8")
            print(f"p{page}: fixed")
        elif new in text:
            print(f"p{page}: already fixed")
        else:
            raise SystemExit(f"p{page}: pattern not found: {old[:50]!r}")


if __name__ == "__main__":
    main()
