"""Aushang Variante B: dunkles Tableau mit hochformatigem Titelbild, große Kennzahlen, QR-Code.

Aufruf: python3 aushang/build_b.py
Ergebnis: aushang/Aushang_Altenbaunaer_Strasse_26_Variante_B.pdf und …_Vorschau.png

Gleiche Inhalte und Schriften wie Variante A (build.py), aber eigene Gestaltung: ein warm-anthrazitfarbenes
Feld innerhalb von 12 mm weißem Rand (druckt auf jedem Drucker), links das Titelbild der Straßenseite
mit Eingang, rechts Titel, Kennzahlen und Ausstattung. Darunter auf weißem Papier die Abreißstreifen.
"""
import importlib.util
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent
REPO = ROOT.parent
_spec = importlib.util.spec_from_file_location("aushang_a", ROOT / "build.py")
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)
NB, CONTACT, PARKING = A.NB, A.CONTACT, A.PARKING
NAME = "Aushang_Altenbaunaer_Strasse_26_Variante_B"


def prepare_image():
    """Titelbild (Straßenseite mit Eingang) auf das Bildfeld 98 × 163 mm schneiden, 300 dpi."""
    w_mm, h_mm = 98, 163
    im = Image.open(REPO / "renderings/aussenansichten/hochskaliert/Aussenansicht_Abend_Strasse_frontal.jpg").convert("RGB")
    w, h = im.size
    cw = round(h * w_mm / h_mm)
    x0 = (w - cw) // 2
    im = im.crop((x0, 0, x0 + cw, h))
    px = round(w_mm / 25.4 * 300)
    if px < cw:
        im = im.resize((px, round(px * h_mm / w_mm)), Image.LANCZOS)
    im.save(A.IMG / "b-haus.jpg", quality=92, subsampling=0)
    print(f"b-haus.jpg: {im.width}×{im.height} px für {w_mm} × {h_mm} mm")


def html():
    figures = [
        ("5", "Mietwohnungen mit ein oder zwei Zimmern"),
        (f"33–65{NB}m²", "Wohnfläche"),
        (f"ab 595{NB}€", "Kaltmiete zzgl. Nebenkosten"),
        (f"2{NB}Min.", "zu Fuß zur Straßenbahn"),
        (f"Jan.{NB}2027", "Erstbezug"),
    ]
    fig_html = "".join(f'<div class="fig"><span class="val num">{v}</span><span class="lab">{t}</span></div>'
                       for v, t in figures)
    phone = CONTACT["phone"].replace(" ", NB)
    strip = (f'<div class="strip"><div class="strip-text"><b>{A.ADDRESS}</b>'
             f'<span class="tel">{phone}</span><span class="mail">{CONTACT["mail"]}</span></div></div>')
    parking = PARKING.split(",")[0]
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8">
<title>Aushang {A.ADDRESS} – Variante B</title><link rel="stylesheet" href="aushang_b.css"></head><body>
<section class="page">
  <div class="panel">
    <img class="hero" src="img/b-haus.jpg" alt="">
    <p class="caption hero-cap"><b>Straßenseite mit Hauseingang.</b> Visualisierung</p>

    <div class="side">
      <div>
        <div class="kicker accent">Wohnungen zu vermieten</div>
        <h1 class="display title">Erstbezug<br>im Neubau</h1>
        <p class="address">{A.ADDRESS}<br>{A.CITY}</p>
      </div>
      <div class="figs">{fig_html}</div>
      <div>
        <div class="kicker">Ausstattung</div>
        <p class="body">Neue Einbauküche mit allen Geräten, Bad mit bodengleicher Dusche, Designboden und
          Fußbodenheizung. Wärmepumpe und Photovoltaik mit Speicher, Dreifachverglasung, Glasfaser und WLAN
          in jedem Raum. Kellerraum, Waschküche, Garten, Stellplätze für {parking}{NB}€ im Monat, Wallbox möglich.</p>
      </div>
    </div>

    <div class="contact">
      <div>
        <div class="kicker">Besichtigung und Anfragen</div>
        <p class="name">{CONTACT["name"]}</p>
        <p class="phone num">{phone}</p>
        <p class="mail">{CONTACT["mail"]}</p>
      </div>
      <figure class="qr"><div class="tile"><img src="img/kontakt-qr.svg" alt="QR-Code: Kontakt {A.QR_NAME} speichern"></div>
        <figcaption>Code scannen,<br>Kontakt speichern</figcaption></figure>
    </div>
  </div>

  <div class="strips">{strip * 8}</div>
</section></body></html>"""


def main():
    prepare_image()
    A.make_qr()
    (ROOT / "aushang_b.html").write_text(html())
    subprocess.run(["node", str(REPO / "expose" / "render.js"), "../aushang/aushang_b.html",
                    f"../aushang/{NAME}.pdf"], check=True)
    import pymupdf
    doc = pymupdf.open(ROOT / f"{NAME}.pdf")
    assert len(doc) == 1, f"{len(doc)} Seiten statt 1"
    doc[0].get_pixmap(dpi=110).save(ROOT / f"{NAME}_Vorschau.png")


if __name__ == "__main__":
    main()
