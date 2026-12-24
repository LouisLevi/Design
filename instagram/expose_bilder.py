"""Das finale dunkle Exposé als Bilder: für Instagram (4:5) und in Druckauflösung.

Aufruf: python3 instagram/expose_bilder.py
Ergebnis in instagram/expose_dunkel/:
- Instagram/Expose_dunkel_Seite_01.png … _16.png   1536 × 1920 px (4:5, lange Seite Full HD), verlustfrei, Seite mittig
- A4_300dpi/Expose_dunkel_Seite_01.jpg … _16.jpg   2480 × 3508 px (A4 bei 300 dpi)
und instagram/Expose_dunkel_als_Bilder.zip mit beiden Ordnern.
Quelle: expose/Expose_Altenbaunaer_Strasse_26_dunkel.pdf (unverändert).
"""
import zipfile
from pathlib import Path

import pymupdf
from PIL import Image

ROOT = Path(__file__).parent
PDF = ROOT.parent / "expose" / "Expose_Altenbaunaer_Strasse_26_dunkel.pdf"
OUT = ROOT / "expose_dunkel"
INSTA = (1536, 1920)
PAPER = (0x16, 0x15, 0x13)   # --paper der dunklen Variante


def main():
    (OUT / "Instagram").mkdir(parents=True, exist_ok=True)
    (OUT / "A4_300dpi").mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(PDF)
    files = []
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(dpi=300, colorspace=pymupdf.csRGB, alpha=False)
        a4 = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        name = f"Expose_dunkel_Seite_{i:02d}.jpg"
        a4.save(OUT / "A4_300dpi" / name, "JPEG", quality=96, subsampling=0, optimize=True)
        h = INSTA[1]
        w = round(h * a4.width / a4.height)
        canvas = Image.new("RGB", INSTA, PAPER)
        canvas.paste(a4.resize((w, h), Image.LANCZOS), ((INSTA[0] - w) // 2, 0))
        canvas.save(OUT / "Instagram" / name.replace(".jpg", ".png"), "PNG", optimize=True)
        files += [OUT / "Instagram" / name.replace(".jpg", ".png"), OUT / "A4_300dpi" / name]
        print(name, a4.size, "→", INSTA)
    with zipfile.ZipFile(ROOT / "Expose_dunkel_als_Bilder.zip", "w", compression=zipfile.ZIP_STORED) as z:
        for f in sorted(files):
            z.write(f, f"Expose_dunkel_als_Bilder/{f.parent.name}/{f.name}")


if __name__ == "__main__":
    main()
