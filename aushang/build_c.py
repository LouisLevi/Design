"""Aushang Variante C: hell und plakativ, große „5“ als Blickfang, Bildreihe mit Haus und Innenansichten.

Aufruf: python3 aushang/build_c.py
Ergebnis: aushang/Aushang_Altenbaunaer_Strasse_26_Variante_C.pdf und …_Vorschau.png

Gleiche Inhalte, Schriften und QR-Code wie Variante A (build.py), weißes Papier mit 12 mm Rand.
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
NB, CONTACT, PARKING, UNITS, m2, eur = A.NB, A.CONTACT, A.PARKING, A.UNITS, A.m2, A.eur
NAME = "Aushang_Altenbaunaer_Strasse_26_Variante_C"
R = REPO / "renderings"
BAND_H = 56  # Höhe der Bildreihe in mm
# Bildreihe: (Quelle, Datei, Spalten, waagerechte Lage 0…1 oder Pixel, senkrechte Lage 0…1)
BAND = [
    (R / "aussenansichten/hochskaliert/Aussenansicht_Abend_Strasse_frontal.jpg", "c-haus.jpg", 4, 0.5, 0.45),
    (R / "fotorealistisch/auswahl/Wohnung 2 Innenansicht.jpg", "c-innen-garten.jpg", 5, 0.5, 0.5),
    (R / "fotorealistisch/auswahl/Wohnung 1 Innenansicht.jpg", "c-innen-eg.jpg", 3, 300, 0.5),
]


def prepare_images():
    for src, name, cols, fx, fy in BAND:
        w_mm = A.span(cols)
        ratio = w_mm / BAND_H
        im = Image.open(src).convert("RGB")
        w, h = im.size
        cw, ch = (round(h * ratio), h) if w / h > ratio else (w, round(w / ratio))
        x0 = min(fx, w - cw) if isinstance(fx, int) else round((w - cw) * fx)
        y0 = round((h - ch) * fy)
        im = im.crop((x0, y0, x0 + cw, y0 + ch))
        px = round(w_mm / 25.4 * 300)
        if px < cw:
            im = im.resize((px, round(px / ratio)), Image.LANCZOS)
        im.save(A.IMG / name, quality=92, subsampling=0)
        print(f"{name}: {im.width}×{im.height} px für {w_mm:.1f} × {BAND_H} mm")


def html():
    units = sorted(UNITS, key=lambda u: float(u["area"].replace(",", ".")))

    def where(u):
        name = {"Erdgeschoss in Richtung Garten": "Erdgeschoss, Richtung Garten",
                "2. Obergeschoss": "2. Obergeschoss, Terrasse"}.get(u["label"], u["label"])
        return f'{name}<span>{"1 Zimmer" if u["n"] == 6 else "2 Zimmer"}</span>'

    rows = "".join(f'<div class="u"><span class="a num">{m2(u["area"])}</span><span class="w">{where(u)}</span>'
                   f'<span class="p num">{eur(u["rent"])}</span></div>' for u in units)
    phone = CONTACT["phone"].replace(" ", NB)
    strip = (f'<div class="strip"><div class="strip-text"><b>{A.ADDRESS}</b>'
             f'<span class="tel">{phone}</span><span class="mail">{CONTACT["mail"]}</span></div></div>')
    caps = ["<b>Straßenseite.</b> Visualisierung", "<b>Wohnung Erdgeschoss, Richtung Garten.</b> Visualisierung",
            "<b>Wohnung Erdgeschoss.</b> Visualisierung"]
    cols = [(1, 5), (5, 10), (10, 13)]
    band = "".join(f'<figure style="grid-column:{a}/{b}"><img src="img/{name}" alt=""><figcaption class="caption">{c}</figcaption></figure>'
                   for (src, name, n, fx, fy), (a, b), c in zip(BAND, cols, caps))
    parking = PARKING.split(",")[0]
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8">
<title>Aushang {A.ADDRESS} – Variante C</title><link rel="stylesheet" href="aushang_c.css"></head><body>
<section class="page">
  <div class="grid" style="top:12mm">
    <div class="kicker top" style="grid-column:1/9">Zu vermieten · Erstbezug ab {A.MOVE_IN}</div>
    <div class="kicker" style="grid-column:9/13;text-align:right">Kassel-Niederzwehren</div>
  </div>

  <div class="grid" style="top:21mm;height:72mm">
    <div class="five num" style="grid-column:1/4"><span>5</span></div>
    <div class="head" style="grid-column:4/13">
      <h1 class="display">neue Wohnungen<br>im Neubau</h1>
      <p class="lead">{A.ADDRESS}, {A.CITY}</p>
      <p class="facts">33 bis 65{NB}m²<i></i>Kaltmiete ab 595{NB}€<i></i>2 Minuten zur Straßenbahn</p>
    </div>
  </div>

  <div class="grid band" style="top:99mm">{band}</div>

  <div class="grid" style="top:166mm;align-items:start">
    <div style="grid-column:1/8">
      <div class="kicker">Die Wohnungen</div>
      <div class="units">{rows}</div>
      <p class="small" style="margin-top:1.8mm">Kaltmieten zzgl. Nebenkosten, Kaution drei Kaltmieten. Flächen laut Planung.</p>
    </div>
    <div style="grid-column:9/13">
      <div class="kicker">Ausstattung</div>
      <p class="body">Neue Einbauküche mit allen Geräten, Bad mit bodengleicher Dusche, Designboden und
        Fußbodenheizung. Wärmepumpe und Photovoltaik mit Speicher, Dreifachverglasung, Glasfaser und WLAN
        in jedem Raum. Kellerraum, Waschküche und Garten. Stellplätze für {parking}{NB}€ im Monat, Wallbox möglich.</p>
    </div>
  </div>

  <div class="grid contact" style="top:221mm">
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
    (ROOT / "aushang_c.html").write_text(html())
    subprocess.run(["node", str(REPO / "expose" / "render.js"), "../aushang/aushang_c.html",
                    f"../aushang/{NAME}.pdf"], check=True)
    import pymupdf
    doc = pymupdf.open(ROOT / f"{NAME}.pdf")
    assert len(doc) == 1, f"{len(doc)} Seiten statt 1"
    doc[0].get_pixmap(dpi=110).save(ROOT / f"{NAME}_Vorschau.png")


if __name__ == "__main__":
    main()
