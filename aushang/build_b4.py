"""Aushang Variante B4 (dunkel und hell): Gestaltung von B3, Inhalte der ersten Variante A.

Aus Variante A (build.py): Einleitung, „2 Minuten zu Fuß zur Straßenbahn …“, die fünf Wohnungen mit Geschoss,
Zimmern, Wohnfläche und Kaltmiete, Hinweis zu Nebenkosten und Kaution sowie die Ausstattungstabelle.
Aus B3: große Überschrift „Wohnungen zu vermieten“, Bild der Straßenseite, Kassel-Karte im Hintergrund,
Adresse, Kontakt mit QR-Code auf hellem Feld und Abreißstreifen.

Aufruf: python3 aushang/build_b4.py
Ergebnis: aushang/Aushang_Altenbaunaer_Strasse_26_Variante_B4_dunkel.pdf und …_hell.pdf (+ Vorschau-PNGs)
"""
import importlib.util
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
REPO = ROOT.parent


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B3 = _load("aushang_b3", "build_b3.py")
B3H = _load("aushang_b3_hell", "build_b3_hell.py")
A = B3.A
NB, m2, eur = A.NB, A.m2, A.eur
NAME = "Aushang_Altenbaunaer_Strasse_26_Variante_B4"
MOVE_IN = "März 2027"   # bezugsbereit ab (für B4 geändert; Exposé und frühere Varianten: Januar 2027)
THEMES = {  # Thema: (Kartenfarben, Stylesheet von B3, eigenes Stylesheet)
    "dunkel": (B3.B2.COLORS, "aushang_b3.css", "aushang_b4.css"),
    "hell": (B3H.COLORS, "aushang_b3_hell.css", "aushang_b4_hell.css"),
}
HOUSE_AT = (171, 47.4)  # Ring rechts neben der Ortszeile der Adresse


def content():
    """Inhalt der rechten Spalte unter der Adresse – Texte und Angaben wie in Variante A."""
    units = sorted(A.UNITS, key=lambda u: float(u["area"].replace(",", ".")))

    def label(u):
        return {"Erdgeschoss in Richtung Garten": "Erdgeschoss, Richtung Garten",
                "2. Obergeschoss": "2. Obergeschoss, mit Terrasse"}.get(u["label"], u["label"])

    rows = "".join(
        f'<div class="u"><div class="u-name">{label(u)}'
        f'<span>{"1 Zimmer" if u["n"] == 6 else "2 Zimmer"} · {m2(u["area"])}</span></div>'
        f'<div class="u-rent num">{eur(u["rent"])}<span>+ {eur(u["nk"])} NK</span></div></div>' for u in units)
    feats = [
        ("Küche", "Neue Einbauküche mit allen Geräten"),
        ("Bad", "Bodengleiche Dusche, Handtuchheizkörper"),
        ("Boden", "Designboden mit Fußbodenheizung"),
        ("Energie", "Wärmepumpe, Photovoltaik mit Speicher"),
        ("Fenster", "Dreifachverglasung, elektrische Rollläden"),
        ("Internet", "Glasfaser, WLAN in jedem Raum"),
        ("Im Haus", "Kellerraum, Waschküche, Garten"),
        ("Stellplatz", f"{eur(A.PARKING.split(',')[0])} im Monat, Wallbox möglich"),
    ]
    spec = "".join(f"<dt>{k}</dt><dd>{t}</dd>" for k, t in feats)
    return (
        '      <div class="intro">\n'
        f'        <p class="lead">Fünf Mietwohnungen von 33 bis 65{NB}m², vom Apartment bis zur Zweizimmerwohnung '
        'mit Terrasse. Alle mit neuer Einbauküche, Fußbodenheizung und Designboden.</p>\n'
        '        <div class="hook"><span class="big num">2</span><span class="small">Minuten zu Fuß zur Straßenbahn. '
        'Universität, Einkauf und Ärzte in unmittelbarer Nähe.</span></div>\n'
        '      </div>\n'
        '      <div>\n'
        '        <div class="kicker accent">Die Wohnungen</div>\n'
        f'        <div class="units">{rows}</div>\n'
        '        <p class="note">Kaltmiete und monatliche Nebenkosten (NK). Kaution drei Kaltmieten. Flächen laut Planung.</p>\n'
        '      </div>\n'
        '      <div>\n'
        '        <div class="kicker accent">Ausstattung</div>\n'
        f'        <dl class="spec">{spec}</dl>\n'
        '      </div>\n')


def html(theme):
    colors, css_b3, css_b4 = THEMES[theme]
    page = B3.html(house_at=HOUSE_AT, colors=colors)
    page, n = re.subn(r'      <div class="figs">.*?(?=    </div>\n\n    <div class="contact">)', content(), page, flags=re.S)
    assert n == 1, "rechte Spalte nicht gefunden"
    for old, new in [(f'href="aushang_b3.css"', f'href="{css_b4}"'),
                     ("– Variante B3</title>", f"– Variante B4 {theme}</title>"),
                     ("Erstbezug im Neubau · ab Januar 2027", f"Erstbezug im Neubau · ab {MOVE_IN}")]:
        assert page.count(old) == 1, old
        page = page.replace(old, new)
    return page


def main():
    import pymupdf
    B3.prepare_image()
    A.make_qr()
    for theme in THEMES:
        page = f"aushang_b4_{theme}.html"
        (ROOT / page).write_text(html(theme))
        pdf = f"{NAME}_{theme}.pdf"
        subprocess.run(["node", str(REPO / "expose" / "render.js"), f"../aushang/{page}", f"../aushang/{pdf}"], check=True)
        doc = pymupdf.open(ROOT / pdf)
        assert len(doc) == 1, f"{len(doc)} Seiten statt 1"
        doc[0].get_pixmap(dpi=110).save(ROOT / f"{NAME}_{theme}_Vorschau.png")


if __name__ == "__main__":
    main()
