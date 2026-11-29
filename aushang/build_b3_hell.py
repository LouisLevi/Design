"""Aushang Variante B3 in heller Fassung: gleiche Gestaltung und Inhalte wie build_b3.py (dunkel),
Fläche in warmem Hellbeige, dunkle Schrift, Hintergrundkarte in leichtem Grau, Akzent Nussholz.

Aufruf: python3 aushang/build_b3_hell.py
Ergebnis: aushang/Aushang_Altenbaunaer_Strasse_26_Variante_B3_hell.pdf und …_Vorschau.png
"""
import importlib.util
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
REPO = ROOT.parent
_spec = importlib.util.spec_from_file_location("aushang_b3", ROOT / "build_b3.py")
B3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B3)
A = B3.A
NAME = "Aushang_Altenbaunaer_Strasse_26_Variante_B3_hell"
COLORS = {"bg": None, "minor": "#e2dcd2", "mid": "#dbd4c9", "major": "#d7cfc4", "motorway": "#d5cdc1",
          "rail": "#e1dbd1", "marker": "#7a5840"}


def main():
    B3.prepare_image()
    A.make_qr()
    page = B3.html(colors=COLORS)
    for old, new in [('href="aushang_b3.css"', 'href="aushang_b3_hell.css"'),
                     ("– Variante B3</title>", "– Variante B3 hell</title>")]:
        assert page.count(old) == 1, old
        page = page.replace(old, new)
    (ROOT / "aushang_b3_hell.html").write_text(page)
    subprocess.run(["node", str(REPO / "expose" / "render.js"), "../aushang/aushang_b3_hell.html",
                    f"../aushang/{NAME}.pdf"], check=True)
    import pymupdf
    doc = pymupdf.open(ROOT / f"{NAME}.pdf")
    assert len(doc) == 1, f"{len(doc)} Seiten statt 1"
    doc[0].get_pixmap(dpi=110).save(ROOT / f"{NAME}_Vorschau.png")


if __name__ == "__main__":
    main()
