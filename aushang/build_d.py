"""Aushang Variante D: Bilder im Vordergrund – großes Titelbild, Lagekarte mit roter Nadel, Luftansicht.

Aufruf: python3 aushang/build_d.py
Ergebnis: aushang/Aushang_Altenbaunaer_Strasse_26_Variante_D.pdf und …_Vorschau.png

Gleiche Inhalte, Schriften und QR-Code wie Variante A (build.py); Karte aus aushang/karte.py
(OpenStreetMap-Daten, eigene Gestaltung). Weißes Papier mit 12 mm Rand.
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
NAME = "Aushang_Altenbaunaer_Strasse_26_Variante_D"
HERO = (186, 100)          # mm
MAP = (A.span(7), 57)      # mm
AERIAL_W = A.span(5)


def prepare_images():
    im = Image.open(REPO / "renderings/aussenansichten/hochskaliert/Aussenansicht_Abend_Hof_schraeg.jpg").convert("RGB")
    w, h = im.size
    ratio = HERO[0] / HERO[1]
    ch = round(w / ratio)
    y0 = round((h - ch) * 0.62)          # etwas mehr Himmel weg als Vordergrund
    im = im.crop((0, y0, w, y0 + ch))
    im.save(A.IMG / "d-haus.jpg", quality=92, subsampling=0)
    print(f"d-haus.jpg: {im.width}×{im.height} px für {HERO[0]} × {HERO[1]} mm ({im.width / HERO[0] * 25.4:.0f} dpi)")
    # Luftansicht Wohnung Erdgeschoss (freigestellt auf Weiß, aus dem Exposé)
    Image.open(REPO / "expose/assets/img/w1-luft.jpg").save(A.IMG / "d-luft.jpg", quality=93, subsampling=0)


def html(map_svg):
    phone = CONTACT["phone"].replace(" ", NB)
    strip = (f'<div class="strip"><div class="strip-text"><b>{A.ADDRESS}</b>'
             f'<span class="tel">{phone}</span><span class="mail">{CONTACT["name"]}</span></div></div>')
    facts = [("Wohnfläche", f"33–65{NB}m²"), ("Kaltmiete", f"ab 595{NB}€"),
             ("Küche", "neue Einbauküche"), ("Straßenbahn", "2 Min. zu Fuß")]
    facts_html = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in facts)
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8">
<title>Aushang {A.ADDRESS} – Variante D</title><link rel="stylesheet" href="aushang_d.css"></head><body>
<section class="page">
  <div class="grid" style="top:12mm">
    <div class="kicker top" style="grid-column:1/8">Neubauwohnungen zu vermieten</div>
    <div class="kicker top" style="grid-column:8/13;text-align:right;color:var(--graphite)">Erstbezug ab {A.MOVE_IN}</div>
  </div>

  <div class="grid" style="top:18.5mm">
    <figure style="grid-column:1/13"><img class="hero" src="img/d-haus.jpg" alt="">
      <figcaption class="caption"><b>Hof- und Gartenseite am Abend.</b> Visualisierung</figcaption></figure>
  </div>

  <div class="grid" style="top:127mm;align-items:start">
    <div style="grid-column:1/9">
      <h1 class="display title">{A.ADDRESS}</h1>
      <p class="lead">Fünf Mietwohnungen von 33 bis 65{NB}m² in Kassel-Niederzwehren,
        vom Apartment bis zur Zweizimmerwohnung mit Terrasse.</p>
    </div>
    <table class="facts" style="grid-column:9/13">{facts_html}</table>
  </div>

  <div class="grid" style="top:158mm;align-items:start">
    <figure style="grid-column:1/8">{map_svg}
      <figcaption class="caption"><b>Lage in Kassel.</b> Braune Linien: Straßenbahn.
        Kartendaten © OpenStreetMap-Mitwirkende</figcaption></figure>
    <figure style="grid-column:8/13"><div class="aerial"><img src="img/d-luft.jpg" alt=""></div>
      <figcaption class="caption"><b>Wohnung Erdgeschoss, Luftansicht.</b> Visualisierung – Einrichtung beispielhaft</figcaption></figure>
  </div>

  <div class="grid contact" style="top:228.5mm">
    <div style="grid-column:1/5">
      <div class="kicker">Besichtigung und Anfragen</div>
      <p class="name">{CONTACT["name"]}</p>
    </div>
    <div style="grid-column:5/10">
      <p class="phone num">{phone}</p>
      <p class="mail">{CONTACT["mail"]}</p>
    </div>
    <figure class="qr" style="grid-column:10/13">
      <figcaption>Scannen und<br>Kontakt<br>speichern</figcaption>
      <img src="img/kontakt-qr.svg" alt="QR-Code: Kontakt {A.QR_NAME} speichern">
    </figure>
  </div>

  <div class="strips">{strip * 8}</div>
</section></body></html>"""


def main():
    prepare_images()
    A.make_qr()
    svg = KARTE.build(w_mm=round(MAP[0], 2), h_mm=MAP[1])
    (ROOT / "aushang_d.html").write_text(html(svg))
    subprocess.run(["node", str(REPO / "expose" / "render.js"), "../aushang/aushang_d.html",
                    f"../aushang/{NAME}.pdf"], check=True)
    import pymupdf
    doc = pymupdf.open(ROOT / f"{NAME}.pdf")
    assert len(doc) == 1, f"{len(doc)} Seiten statt 1"
    doc[0].get_pixmap(dpi=110).save(ROOT / f"{NAME}_Vorschau.png")


if __name__ == "__main__":
    main()
