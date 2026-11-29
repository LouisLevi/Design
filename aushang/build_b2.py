"""Aushang Variante B2: Variante B mit zwei Änderungen.

1. Im Hintergrund der dunklen Fläche liegt die Karte von Kassel als reines Gestaltungselement: nur Straßen und
   Bahnlinien in leichtem Grau, ohne Beschriftung, mit einem unauffälligen Ring an der Altenbaunaer Straße.
2. Bild: Hof- und Gartenseite am Abend (wie in den Varianten D–F) statt der Straßenseite. Das Bildfeld ist
   dafür etwas niedriger (98 × 122 mm statt 98 × 163 mm), damit das Haus vollständig zu sehen ist.

Alles andere (Texte, Kennzahlen, Kontakt, QR-Code, Abreißstreifen) kommt unverändert aus build_b.py.
Aufruf: python3 aushang/build_b2.py
Ergebnis: aushang/Aushang_Altenbaunaer_Strasse_26_Variante_B2.pdf und …_Vorschau.png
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
KARTE = _load("aushang_karte", "karte.py")
A = B.A
NAME = "Aushang_Altenbaunaer_Strasse_26_Variante_B2"
PANEL = (186, 235)           # mm, wie Variante B
HERO = (98, 122)             # mm
HOUSE_AT = (49, 160)         # Ring in der freien Fläche der linken Spalte (mm in der Fläche)
COLORS = {"bg": None, "minor": "#2a2825", "mid": "#312e2b", "major": "#35322e", "motorway": "#37342f",
          "rail": "#282623", "marker": "#c9a27a"}


def prepare_image():
    """Hof- und Gartenseite: ganzes Haus im Hochformat 98 × 122 mm (seitlich nur Nachbarhäuser beschnitten)."""
    im = Image.open(REPO / "renderings/aussenansichten/hochskaliert/Aussenansicht_Abend_Hof_schraeg.jpg").convert("RGB")
    w, h = im.size
    cw = round(h * HERO[0] / HERO[1])
    x0 = min(max(round(w * 0.545 - cw / 2), 0), w - cw)
    im = im.crop((x0, 0, x0 + cw, h))
    px = round(HERO[0] / 25.4 * 300)
    if px < cw:
        im = im.resize((px, round(px * HERO[1] / HERO[0])), Image.LANCZOS)
    im.save(A.IMG / "b2-haus.jpg", quality=92, subsampling=0)
    print(f"b2-haus.jpg: Ausschnitt x {x0}–{x0 + cw} von {w} px, {im.width}×{im.height} px für {HERO[0]} × {HERO[1]} mm")


def html():
    page = B.html()
    svg = KARTE.background(*PANEL, km_w=5.1, house_at=HOUSE_AT, colors=COLORS)
    rep = [
        ('<link rel="stylesheet" href="aushang_b.css">', '<link rel="stylesheet" href="aushang_b2.css">'),
        ("– Variante B</title>", "– Variante B2</title>"),
        ('<div class="panel">', '<div class="panel">' + svg),
        ('src="img/b-haus.jpg"', 'src="img/b2-haus.jpg"'),
        ("<b>Straßenseite mit Hauseingang.</b> Visualisierung", "<b>Hof- und Gartenseite am Abend.</b> Visualisierung"),
    ]
    for old, new in rep:
        assert page.count(old) == 1, old
        page = page.replace(old, new)
    return page


def main():
    prepare_image()
    A.make_qr()
    (ROOT / "aushang_b2.html").write_text(html())
    subprocess.run(["node", str(REPO / "expose" / "render.js"), "../aushang/aushang_b2.html",
                    f"../aushang/{NAME}.pdf"], check=True)
    import pymupdf
    doc = pymupdf.open(ROOT / f"{NAME}.pdf")
    assert len(doc) == 1, f"{len(doc)} Seiten statt 1"
    doc[0].get_pixmap(dpi=110).save(ROOT / f"{NAME}_Vorschau.png")


if __name__ == "__main__":
    main()
