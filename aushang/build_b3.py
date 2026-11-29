"""Aushang Variante B3: Variante B2 mit großer Überschrift „Wohnungen zu vermieten“ und dem Bild aus Variante B.

- Überschrift einzeilig über die volle Breite der dunklen Fläche (statt kleiner Zeile über dem Titel)
- Bild wie in Variante B: Straßenseite mit Hauseingang am Abend (jetzt 98 × 140 mm unter der Überschrift)
- Kassel-Karte als Hintergrund wie in B2, Ring an der Altenbaunaer Straße in einer freien Fläche
Texte, Kennzahlen, Kontakt, QR-Code und Abreißstreifen kommen unverändert aus build_b.py.

Aufruf: python3 aushang/build_b3.py
Ergebnis: aushang/Aushang_Altenbaunaer_Strasse_26_Variante_B3.pdf und …_Vorschau.png
"""
import importlib.util
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent
REPO = ROOT.parent


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = _load("aushang_b", "build_b.py")
B2 = _load("aushang_b2", "build_b2.py")
KARTE = B2.KARTE
A = B.A
NAME = "Aushang_Altenbaunaer_Strasse_26_Variante_B3"
PANEL = B2.PANEL
HERO = (98, 140)             # mm, unter der Überschrift
HOUSE_AT = (152, 171)        # Ring in der freien Fläche der rechten Spalte zwischen Kennzahlen und Ausstattung


def prepare_image():
    """Straßenseite mit Hauseingang (Bild aus Variante B), mittig auf 98 × 140 mm beschnitten."""
    im = Image.open(REPO / "renderings/aussenansichten/hochskaliert/Aussenansicht_Abend_Strasse_frontal.jpg").convert("RGB")
    w, h = im.size
    cw = round(h * HERO[0] / HERO[1])
    x0 = (w - cw) // 2
    im = im.crop((x0, 0, x0 + cw, h))
    px = round(HERO[0] / 25.4 * 300)
    if px < cw:
        im = im.resize((px, round(px * HERO[1] / HERO[0])), Image.LANCZOS)
    im.save(A.IMG / "b3-haus.jpg", quality=92, subsampling=0)
    print(f"b3-haus.jpg: Ausschnitt x {x0}–{x0 + cw} von {w} px, {im.width}×{im.height} px für {HERO[0]} × {HERO[1]} mm")


def html(house_at=HOUSE_AT):
    page = B.html()
    svg = KARTE.background(*PANEL, km_w=5.1, house_at=house_at, colors=B2.COLORS)
    headline = ('<div class="headline"><div class="kicker accent">Erstbezug im Neubau · ab Januar 2027</div>'
                '<h1 class="display">Wohnungen zu vermieten</h1></div>')
    rep = [
        ('<link rel="stylesheet" href="aushang_b.css">', '<link rel="stylesheet" href="aushang_b3.css">'),
        ("– Variante B</title>", "– Variante B3</title>"),
        ('<div class="panel">', '<div class="panel">' + svg + headline),
        ('src="img/b-haus.jpg"', 'src="img/b3-haus.jpg"'),
        ('''        <div class="kicker accent">Wohnungen zu vermieten</div>
        <h1 class="display title">Erstbezug<br>im Neubau</h1>
''', ""),
    ]
    for old, new in rep:
        assert page.count(old) == 1, old
        page = page.replace(old, new)
    return page


def main():
    prepare_image()
    A.make_qr()
    (ROOT / "aushang_b3.html").write_text(html())
    subprocess.run(["node", str(REPO / "expose" / "render.js"), "../aushang/aushang_b3.html",
                    f"../aushang/{NAME}.pdf"], check=True)
    import pymupdf
    doc = pymupdf.open(ROOT / f"{NAME}.pdf")
    assert len(doc) == 1, f"{len(doc)} Seiten statt 1"
    doc[0].get_pixmap(dpi=110).save(ROOT / f"{NAME}_Vorschau.png")


if __name__ == "__main__":
    main()
