"""Aushang Variante F (hell und dunkel): vollständige Außenansicht als Blickfang, darunter kleiner Karte
und Innenansicht neben Titel und Eckdaten, Kontaktblock mit QR-Code auf hellem Feld wie in Variante B.

Aufruf: python3 aushang/build_f.py
Ergebnis: aushang/Aushang_Altenbaunaer_Strasse_26_Variante_F_hell.pdf und …_dunkel.pdf (+ Vorschau-PNGs)

Gleiche Inhalte, Schriften und QR-Code wie Variante A (build.py), Karte aus aushang/karte.py
(OpenStreetMap-Daten), für die dunkle Fassung mit dunklen Kartenfarben. Außenrand 12 mm.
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
NAME = "Aushang_Altenbaunaer_Strasse_26_Variante_F"
W = 186                        # Breite der Fläche in mm
ROW_H = 45                     # Höhe von Karte und Innenansicht
MAP_W, INNEN_W = 51, 53        # Breiten in mm; die Innenansicht schließt rechts bündig ab, 2 mm Fuge
THEMES = {
    "hell": {"panel": "#f1ede6", "map_bg": "#e8e2d8", "palette": None},
    "dunkel": {"panel": "#161513", "map_bg": "#24221f", "palette": {
        "bg": "#24221f", "green": "#2a2d25", "water": "#26323a", "road": "#3c3833", "major": "#4a453f",
        "motorway": "#5a5147", "rail": "#55504a", "tram": "#c9a27a", "ink": "#ece6dc", "graphite": "#a39c92"}},
}
# kleine Karte: Haus, Bahnhof Wilhelmshöhe und Innenstadt im Bild
PLACES = [(51.31570, 9.49770, "Innenstadt", "end", -1.4),
          (51.31280, 9.44660, "Bahnhof Wilhelmshöhe", "start", 0.9)]


def prepare_images():
    im = Image.open(REPO / "renderings/aussenansichten/hochskaliert/Aussenansicht_Abend_Hof_schraeg.jpg").convert("RGB")
    px = round(W / 25.4 * 300)
    im.resize((px, round(px * im.height / im.width)), Image.LANCZOS).save(A.IMG / "e-haus.jpg", quality=92, subsampling=0)
    img_h = W * im.height / im.width
    # Innenansicht Wohnung 1. Obergeschoss: Essplatz, Fenster mit neuem Ausblick, Sofa
    im = Image.open(REPO / "renderings/fotorealistisch/auswahl/Wohnung 4 Innenansicht.jpg").convert("RGB")
    cw = round(im.height * INNEN_W / ROW_H)
    im.crop((600, 0, 600 + cw, im.height)).save(A.IMG / "f-innen.jpg", quality=92, subsampling=0)
    print(f"Außenansicht vollständig {W} × {img_h:.1f} mm, Innenansicht {cw}×{im.height} px für {INNEN_W} × {ROW_H} mm")
    return img_h


def html(theme, map_svg, img_h):
    phone = CONTACT["phone"].replace(" ", NB)
    strip = (f'<div class="strip"><div class="strip-text"><b>{A.ADDRESS}</b>'
             f'<span class="tel">{phone}</span><span class="name">{CONTACT["name"]}</span></div></div>')
    facts = [("Wohnungen", f"5, von 33 bis 65{NB}m²"), ("Kaltmiete", f"ab 595{NB}€"),
             ("Ausstattung", "Einbauküche, Fußbodenheizung"), ("Straßenbahn", "2 Minuten zu Fuß")]
    # Erstbezug steht oben in der Kopfzeile
    facts_html = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in facts)
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8">
<title>Aushang {A.ADDRESS} – Variante F {theme}</title><link rel="stylesheet" href="aushang_f.css"></head>
<body class="{"dark" if theme == "dunkel" else ""}">
<section class="page">
  <div class="grid" style="top:12mm">
    <div class="kicker top" style="grid-column:1/8">Neubauwohnungen zu vermieten</div>
    <div class="kicker top" style="grid-column:8/13;text-align:right;color:var(--top-muted)">Erstbezug ab {A.MOVE_IN}</div>
  </div>

  <div class="panel" style="--img-h:{img_h:.2f}mm">
    <img class="hero" src="img/e-haus.jpg" alt="">
    <div class="row">
      <div class="text">
        <h1 class="display title">Altenbaunaer<br>Straße 26</h1>
        <p class="city">34134 Kassel-Niederzwehren</p>
        <table class="facts">{facts_html}</table>
      </div>
      <div class="map-cell">{map_svg}</div>
      <img class="innen" src="img/f-innen.jpg" alt="">
    </div>
    <p class="caption cap"><b>Hof- und Gartenseite, Wohnung 1. Obergeschoss:</b> Visualisierungen, Einrichtung beispielhaft.
      <b>Karte:</b> Straßenbahn {"hellbraun" if theme == "dunkel" else "braun"}, © OpenStreetMap-Mitwirkende</p>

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
    import pymupdf
    img_h = prepare_images()
    A.make_qr()
    for theme, t in THEMES.items():
        svg = KARTE.build(w_mm=MAP_W, h_mm=ROW_H, km_w=6.2, center=(51.2985, 9.4760), bg=t["map_bg"],
                          palette=t["palette"], places=PLACES, out=A.IMG / f"karte_f_{theme}.svg")
        page = f"aushang_f_{theme}.html"
        (ROOT / page).write_text(html(theme, svg, img_h))
        pdf = f"{NAME}_{theme}.pdf"
        subprocess.run(["node", str(REPO / "expose" / "render.js"), f"../aushang/{page}", f"../aushang/{pdf}"], check=True)
        doc = pymupdf.open(ROOT / pdf)
        assert len(doc) == 1, f"{len(doc)} Seiten statt 1"
        doc[0].get_pixmap(dpi=110).save(ROOT / f"{NAME}_{theme}_Vorschau.png")


if __name__ == "__main__":
    main()
