"""Aushang Variante E: ein zusammenhängendes Tableau – vollständige Außenansicht, darunter nahtlos
Lagekarte mit roter Nadel und Eckdaten, unten Kontakt mit QR-Code, alles auf einer warmen Fläche.

Aufruf: python3 aushang/build_e.py
Ergebnis: aushang/Aushang_Altenbaunaer_Strasse_26_Variante_E.pdf und …_Vorschau.png

Gleiche Inhalte, Schriften und QR-Code wie Variante A (build.py), Karte aus aushang/karte.py
(OpenStreetMap-Daten). Die Fläche hat dieselbe Farbe wie der Kartengrund, deshalb gehen Foto, Karte und
Text ineinander über. Außenrand 12 mm (druckt auf jedem Drucker).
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


A = _load("aushang_a", "build.py")
KARTE = _load("aushang_karte", "karte.py")
NB, CONTACT = A.NB, A.CONTACT
NAME = "Aushang_Altenbaunaer_Strasse_26_Variante_E"
SRC = REPO / "renderings/aussenansichten/hochskaliert/Aussenansicht_Abend_Hof_schraeg.jpg"
W = 186                                   # Breite der Fläche in mm
MAP = (A.span(7) + 2, 57)                 # Karte randabfallend bis zum linken Rand der Fläche


def prepare_image():
    """Außenansicht vollständig (ohne Beschnitt), nur auf 300 dpi bei 186 mm Breite verkleinert."""
    im = Image.open(SRC).convert("RGB")
    px = round(W / 25.4 * 300)
    h = round(px * im.height / im.width)
    im.resize((px, h), Image.LANCZOS).save(A.IMG / "e-haus.jpg", quality=92, subsampling=0)
    h_mm = W * im.height / im.width
    print(f"e-haus.jpg: {px}×{h} px, vollständig, {W} × {h_mm:.1f} mm")
    return h_mm


def html(map_svg, img_h):
    phone = CONTACT["phone"].replace(" ", NB)
    strip = (f'<div class="strip"><div class="strip-text"><b>{A.ADDRESS}</b>'
             f'<span class="tel">{phone}</span><span class="name">{CONTACT["name"]}</span></div></div>')
    facts = [("Wohnungen", f"5, von 33 bis 65{NB}m²"), ("Kaltmiete", f"ab 595{NB}€"),
             ("Ausstattung", "Einbauküche, Fußbodenheizung"), ("Straßenbahn", "2 Minuten zu Fuß"),
             ("Erstbezug", f"ab {A.MOVE_IN}")]
    facts_html = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in facts)
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8">
<title>Aushang {A.ADDRESS} – Variante E</title><link rel="stylesheet" href="aushang_e.css"></head><body>
<section class="page">
  <div class="grid" style="top:12mm">
    <div class="kicker top" style="grid-column:1/8">Neubauwohnungen zu vermieten</div>
    <div class="kicker top" style="grid-column:8/13;text-align:right;color:var(--graphite)">Kassel-Niederzwehren</div>
  </div>

  <div class="panel" style="--img-h:{img_h:.2f}mm">
    <img class="hero" src="img/e-haus.jpg" alt="">
    <div class="row">
      <div class="map-cell">{map_svg}</div>
      <div class="text">
        <h1 class="display title">Altenbaunaer<br>Straße 26</h1>
        <table class="facts">{facts_html}</table>
      </div>
    </div>
    <p class="caption cap">
      <b>Hof- und Gartenseite am Abend.</b> Visualisierung.
      <b>Karte:</b> Straßenbahnlinien in Braun. Kartendaten © OpenStreetMap-Mitwirkende</p>
    <div class="contact">
      <div class="c-name">
        <div class="kicker">Besichtigung und Anfragen</div>
        <p class="name">{CONTACT["name"]}</p>
      </div>
      <div class="c-tel">
        <p class="phone num">{phone}</p>
        <p class="mail">{CONTACT["mail"]}</p>
      </div>
      <figure class="qr">
        <figcaption>Scannen und<br>Kontakt<br>speichern</figcaption>
        <img src="img/kontakt-qr.svg" alt="QR-Code: Kontakt {A.QR_NAME} speichern">
      </figure>
    </div>
  </div>

  <div class="strips">{strip * 8}</div>
</section></body></html>"""


def main():
    img_h = prepare_image()
    A.make_qr()
    svg = KARTE.build(w_mm=round(MAP[0], 2), h_mm=MAP[1], km_w=8.6, center=(51.2978, 9.4700),
                      out=A.IMG / "karte_e.svg", bg="#e8e2d8")   # etwas dunkler als die Fläche
    (ROOT / "aushang_e.html").write_text(html(svg, img_h))
    subprocess.run(["node", str(REPO / "expose" / "render.js"), "../aushang/aushang_e.html",
                    f"../aushang/{NAME}.pdf"], check=True)
    import pymupdf
    doc = pymupdf.open(ROOT / f"{NAME}.pdf")
    assert len(doc) == 1, f"{len(doc)} Seiten statt 1"
    doc[0].get_pixmap(dpi=110).save(ROOT / f"{NAME}_Vorschau.png")


if __name__ == "__main__":
    main()
