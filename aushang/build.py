"""Aushang (A4 hoch) für Schwarze Bretter in Universitäten, Supermärkten usw.

Aufruf: python3 aushang/build.py
Ergebnis: aushang/Aushang_Altenbaunaer_Strasse_26.pdf und …_Vorschau.png (+ aushang.html zum Prüfen)

Inhalte aus dem Exposé (expose/build.py). Gestaltung wie das Exposé (Newsreader und IBM Plex Sans,
Nussholz-Akzent), aber mit 12 mm Rand ringsum, damit jeder Büro- und Copyshop-Drucker das Blatt
vollständig druckt. Unten acht Abreißstreifen mit Telefonnummer und E-Mail.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent
REPO = ROOT.parent
sys.path.insert(0, str(REPO / "expose"))
from build import ADDRESS, CITY, CONTACT, MOVE_IN, NB, PARKING, UNITS, eur, m2  # noqa: E402

IMG = ROOT / "img"
NAME = "Aushang_Altenbaunaer_Strasse_26"

# Raster: 12 Spalten auf 186 mm (Rand 12 mm), Steg 4 mm → Spalte 11,83 mm
COL, GUT = (186 - 11 * 4) / 12, 4


def span(n):
    return n * COL + (n - 1) * GUT


def prepare_images():
    """Bilder auf das Format der Bildfelder schneiden, 300 dpi bei Druckgröße."""
    IMG.mkdir(exist_ok=True)
    h_mm = 80
    jobs = [  # (Quelle, Datei, Breite mm, waagerechte Lage 0…1 bzw. Pixel)
        (REPO / "renderings/aussenansichten/hochskaliert/Aussenansicht_Abend_Hof_schraeg.jpg", "haus.jpg", span(8), 0.5),
        (REPO / "renderings/fotorealistisch/auswahl/Wohnung 4 Innenansicht.jpg", "innen.jpg", span(4), 1050),
    ]
    for src, name, w_mm, fx in jobs:
        im = Image.open(src).convert("RGB")
        w, h = im.size
        ratio = w_mm / h_mm
        cw, ch = (round(h * ratio), h) if w / h > ratio else (w, round(w / ratio))
        x0 = fx if isinstance(fx, int) else round((w - cw) * fx)
        y0 = (h - ch) // 2
        im = im.crop((x0, y0, x0 + cw, y0 + ch))
        px = round(w_mm / 25.4 * 300)
        if px < cw:
            im = im.resize((px, round(px / ratio)), Image.LANCZOS)
        im.save(IMG / name, quality=92, subsampling=0)
        print(f"{name}: {im.width}×{im.height} px für {w_mm:.1f} × {h_mm} mm")


def html():
    units = sorted(UNITS, key=lambda u: float(u["area"].replace(",", ".")))

    def label(u):
        return {"Erdgeschoss in Richtung Garten": "Erdgeschoss, Richtung Garten",
                "2. Obergeschoss": "2. Obergeschoss, mit Terrasse"}.get(u["label"], u["label"])

    rows = "".join(
        f'<tr><td class="unit">{label(u)}</td><td>{"1 Zimmer" if u["n"] == 6 else "2 Zimmer"}</td>'
        f'<td class="r num">{m2(u["area"])}</td><td class="r num">{eur(u["rent"])}</td></tr>' for u in units)
    feats = [
        ("Küche", "Neue Einbauküche mit allen Geräten"),
        ("Bad", "Bodengleiche Dusche, Handtuchheizkörper"),
        ("Boden", "Designboden mit Fußbodenheizung"),
        ("Energie", "Wärmepumpe, Photovoltaik mit Speicher"),
        ("Fenster", "Dreifachverglasung, elektrische Rollläden"),
        ("Internet", "Glasfaser, WLAN in jedem Raum"),
        ("Im Haus", "Kellerraum, Waschküche, Garten"),
        ("Stellplatz", f"{eur(PARKING.split(',')[0])} im Monat, Wallbox möglich"),
    ]
    feat_html = "".join(f"<dt>{k}</dt><dd>{t}</dd>" for k, t in feats)
    phone = CONTACT["phone"].replace(" ", NB)
    strip = (f'<div class="strip"><div class="strip-text"><b>{ADDRESS}</b>'
             f'<span class="tel">{phone}</span><span class="mail">{CONTACT["mail"]}</span></div></div>')
    strips = strip * 8

    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8">
<title>Aushang {ADDRESS}</title><link rel="stylesheet" href="aushang.css"></head><body>
<section class="page">
  <div class="grid" style="top:12mm">
    <div class="kicker top" style="grid-column:1/7">Neubauwohnungen zu vermieten</div>
    <div class="kicker top" style="grid-column:7/13;text-align:right;color:var(--graphite)">Erstbezug ab {MOVE_IN}</div>
  </div>

  <div class="grid" style="top:18.5mm">
    <figure style="grid-column:1/9"><img src="img/haus.jpg" alt="">
      <figcaption class="caption"><b>Hof- und Gartenseite am Abend.</b> Visualisierung</figcaption></figure>
    <figure style="grid-column:9/13"><img src="img/innen.jpg" alt="">
      <figcaption class="caption"><b>Wohnung 1. Obergeschoss.</b> Visualisierung – Einrichtung beispielhaft</figcaption></figure>
  </div>

  <div class="grid" style="top:113.5mm">
    <div style="grid-column:1/7">
      <div class="rule-accent" style="width:14.5mm"></div>
      <h1 class="display title">Altenbaunaer<br>Straße 26</h1>
      <div class="kicker" style="margin-top:3.5mm">{CITY}</div>
    </div>
    <div style="grid-column:8/13;padding-top:2.5mm">
      <p class="lead">Fünf Mietwohnungen von 33 bis 65{NB}m², vom Apartment bis zur Zweizimmerwohnung
        mit Terrasse. Alle mit neuer Einbauküche, Fußbodenheizung und Designboden.</p>
      <div class="hook"><span class="big num">2</span>
        <span class="small">Minuten zu Fuß zur Straßenbahn. Universität, Einkauf und Ärzte in unmittelbarer Nähe.</span></div>
    </div>
  </div>

  <div class="grid" style="top:168mm;align-items:start">
    <div style="grid-column:1/7">
      <div class="kicker">Die Wohnungen</div>
      <table class="overview"><thead><tr><th>Geschoss</th><th>Zimmer</th>
        <th class="r">Wohnfläche</th><th class="r">Kaltmiete</th></tr></thead><tbody>{rows}</tbody></table>
      <p class="small" style="margin-top:2mm">Kaltmieten zzgl. Nebenkosten, Kaution drei Kaltmieten. Flächen laut Planung.</p>
    </div>
    <div style="grid-column:8/13">
      <div class="kicker">Ausstattung</div>
      <dl class="spec">{feat_html}</dl>
    </div>
  </div>

  <div class="grid contact" style="top:225.5mm">
    <div style="grid-column:1/7">
      <div class="kicker">Besichtigung und Anfragen</div>
      <p class="name">{CONTACT["name"]}</p>
    </div>
    <div style="grid-column:8/13">
      <p class="phone num">{phone}</p>
      <p class="mail">{CONTACT["mail"]}</p>
    </div>
  </div>

  <div class="strips">{strips}</div>
</section></body></html>"""


def main():
    prepare_images()
    (ROOT / "aushang.html").write_text(html())
    subprocess.run(["node", str(REPO / "expose" / "render.js"), "../aushang/aushang.html",
                    f"../aushang/{NAME}.pdf"], check=True)
    import pymupdf
    doc = pymupdf.open(ROOT / f"{NAME}.pdf")
    assert len(doc) == 1, f"{len(doc)} Seiten statt 1"
    doc[0].get_pixmap(dpi=110).save(ROOT / f"{NAME}_Vorschau.png")


if __name__ == "__main__":
    main()
