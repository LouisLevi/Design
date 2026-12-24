"""Bilder für Instagram (Hochformat 4:5, 1536 × 1920 px – lange Seite Full HD –, verlustfrei als PNG in sRGB).

Aufruf: python3 instagram/build.py
Ergebnis in instagram/:
- Instagram_Aushang_dunkel.png            schwarzer Aushang (Variante B4 dunkel) ohne Abreißstreifen
- Instagram_Expose_01_….png bis _16_….png Karussell zum Exposé (in dieser Reihenfolge hochladen)
- Instagram_Expose_Karussell.zip          alle Karussell-Bilder in einer Datei
- Bildunterschriften.txt                  Texte zum Einfügen unter die Beiträge

Inhalte aus expose/build.py (Wohnungen, Mieten, Nebenkosten, Bezugstermin), Gestaltung wie die dunkle
Exposé-Variante und der schwarze Aushang. Gerendert mit doppelter Auflösung und verkleinert (schärfere Schrift).
"""
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent
REPO = ROOT.parent
sys.path.insert(0, str(REPO / "expose"))
import build as EX  # noqa: E402

NB = EX.NB
SIZE = (1536, 1920)   # 4:5, gerendert in 2160 × 2700 und verkleinert
ADDRESS, CITY, MOVE_IN, CONTACT = EX.ADDRESS, EX.CITY, EX.MOVE_IN, EX.CONTACT
R = "../renderings"
IMG = "../expose/assets/img"
SLIDES = []   # (Dateiname, HTML)


def eur(v):
    return f"{v}{NB}€"


def slide(name, inner):
    SLIDES.append((name, f'<section class="slide">{inner}</section>'))


def build_slides():
    units = EX.UNITS
    by_size = sorted(units, key=lambda u: float(u["area"].replace(",", ".")))
    rooms = lambda u: "1 Zimmer" if u["n"] == 6 else "2 Zimmer"
    label = lambda u: {"Erdgeschoss in Richtung Garten": "Erdgeschoss, Richtung Garten",
                       "2. Obergeschoss": "2. Obergeschoss, mit Terrasse"}.get(u["label"], u["label"])
    poster = (REPO / "aushang" / "aushang_b4_dunkel.html").read_text()
    bgmap = re.search(r'<svg class="bgmap".*?</svg>', poster, flags=re.S).group(0)
    bgmap = bgmap.replace('width="210mm" height="297mm"', 'preserveAspectRatio="xMidYMid slice"', 1)
    lagemap = (REPO / "aushang" / "img" / "karte_f_dunkel.svg").read_text()
    lagemap = lagemap.replace('width="51mm" height="45mm"', "", 1)

    # 1 Titel
    slide("01_Titel", f"""
<img class="cover-img" src="{R}/aussenansichten/hochskaliert/Aussenansicht_Abend_Strasse_frontal.jpg" alt="">
<div class="cover-shade"></div>
<div class="cover-top kicker"><span>Neubau · Kassel-Niederzwehren</span><span>Visualisierung</span></div>
<div class="cover-text">
  <div class="accent-rule"></div>
  <div class="kicker">Erstbezug ab {MOVE_IN}</div>
  <h1 class="display">Wohnungen<br>zu vermieten</h1>
  <div class="cover-meta"><span>{ADDRESS}</span><span class="num">33–65{NB}m² · ab 595{NB}€</span></div>
</div>""")

    # 2 Das Haus
    slide("02_Das_Haus", f"""
<img class="hof" src="{R}/aussenansichten/hochskaliert/Aussenansicht_Abend_Hof_schraeg.jpg" alt="">
<div class="under" style="top:828px"><p class="caption"><b>Hof- und Gartenseite am Abend.</b> Visualisierung</p></div>
<div class="under" style="top:900px">
  <div class="kicker accent">{ADDRESS}</div>
  <p class="lead" style="margin-top:18px">Fünf Mietwohnungen von 33 bis 65{NB}m², vom Apartment bis zur
    Zweizimmerwohnung mit Terrasse. Alle mit neuer Einbauküche, Fußbodenheizung und Designboden.</p>
  <div class="factline"><span>Kaltmiete <b>ab 595{NB}€</b></span><span>Nebenkosten <b>ab 75{NB}€</b></span>
    <span><b>2{NB}Min.</b> zur Straßenbahn</span></div>
</div>""")

    # 3 Die Wohnungen
    rows = "".join(
        f'<div class="u"><div class="u-name">{label(u)}<span>{rooms(u)} · {EX.m2(u["area"])}</span></div>'
        f'<div class="u-rent">{eur(u["rent"])}<span>+ {eur(u["nk"])} Nebenkosten</span></div></div>' for u in by_size)
    slide("03_Die_Wohnungen", f"""{bgmap}
<div class="list-head"><div class="kicker accent">Erstbezug ab {MOVE_IN}</div><h2 class="display">Die Wohnungen</h2></div>
<div class="units">{rows}</div>
<p class="list-note">Kaltmiete und monatliche Nebenkosten. Kaution drei Kaltmieten. Flächen laut Planung.</p>""")

    # 4 Ausstattung
    feats = [("Neue Einbauküche", "inklusive aller Geräte"), ("Fußbodenheizung", "in allen Räumen, einzeln regelbar"),
             ("Bad", "mit bodengleicher Dusche"), ("Designboden", "hochwertig, in allen Räumen"),
             ("Dreifachverglasung", "elektrische Rollläden, Außenjalousien"), ("Glasfaser", "WLAN in jedem Raum")]
    items = "".join(f'<div class="feat-item"><span class="no">{i:02d}</span><div><b>{k}</b><span>{t}</span></div></div>'
                    for i, (k, t) in enumerate(feats, 1))
    slide("04_Ausstattung", f"""
<img class="top-img" style="height:470px" src="{IMG}/w2-innen.jpg" alt="">
<div class="under" style="top:486px"><p class="caption"><b>Wohnung Erdgeschoss, Richtung Garten.</b> Visualisierung – Einrichtung beispielhaft</p></div>
<div class="under" style="top:556px">
  <div class="kicker accent">Ausstattung</div>
  <h2 class="display" style="font-size:80px;line-height:84px;margin-top:10px">In jeder Wohnung</h2>
  <div class="feat">{items}</div>
  <p class="house-line"><b>Im Haus:</b> Wärmepumpe und Photovoltaik mit Speicher, Kellerraum je Wohnung,
    Waschküche, Garten. Stellplatz {eur(EX.PARKING)} im Monat, Wallbox möglich.</p>
</div>""")

    # 5–14 Wohnungen: je Innenansicht mit Eckdaten, danach die Luftansicht mit den Räumen
    short = {"Erdgeschoss": "Wohnung Erdgeschoss", "Erdgeschoss in Richtung Garten": "Erdgeschoss, Richtung Garten",
             "1. Obergeschoss": "Wohnung 1.&nbsp;Obergeschoss", "2. Obergeschoss": "Wohnung 2.&nbsp;Obergeschoss",
             "Untergeschoss": "Wohnung Untergeschoss"}
    for i, u in enumerate(units, 1):
        facts = [("Wohnfläche", EX.m2(u["area"]), True), ("Kaltmiete", eur(u["rent"]), True),
                 ("Nebenkosten", eur(u["nk"]), False)]
        if u["outdoor"]:
            facts.append((u["outdoor"][0], EX.m2(u["outdoor"][1]), False))   # „Terrasse 4,17 m²“
        facts.append(("Bezugsfrei ab", MOVE_IN, False))
        rows_f = "".join(f'<tr class="{"strong" if s else ""}"><td>{k}</td><td>{v}</td></tr>' for k, v, s in facts)
        slug = {1: "Erdgeschoss", 2: "Erdgeschoss_Garten", 4: "1_Obergeschoss", 5: "2_Obergeschoss", 6: "Untergeschoss"}[u["n"]]
        no = 3 + 2 * i
        slide(f"{no:02d}_Wohnung_{slug}", f"""
<img class="unit-img" src="{IMG}/w{u["n"]}-innen.jpg" alt="">
<div class="unit-cap"><p class="caption"><b>Wohnung {u["label"]}, {u["room_caption"]}.</b> Visualisierung – Einrichtung beispielhaft</p></div>
<div class="unit-body">
  <div>
    <div class="kicker accent">Wohnungen {i:02d} / {len(units):02d}</div>
    <h2 class="display">{EX.title_html(u["label"]).replace(". O", ".&nbsp;O")}</h2>
    <p class="sub">{u["lead"]}</p>
  </div>
  <table class="facts">{rows_f}</table>
</div>""")
        room_rows = "".join(f'<tr><td>{r}</td><td>{EX.m2(a)}</td></tr>' for r, a in u["rooms"])
        room_rows += f'<tr class="sum"><td>Wohnfläche</td><td>{EX.m2(u["area"])}</td></tr>'
        slide(f"{no + 1:02d}_Wohnung_{slug}_Luftansicht", f"""
<div class="aerial-head">
  <div class="kicker accent">Wohnungen {i:02d} / {len(units):02d} · Luftansicht</div>
  <h2 class="display">{short[u["label"]]}</h2>
</div>
<div class="aerial-box"><img src="{IMG}/dark/w{u["n"]}-luft.jpg" alt=""></div>
<div class="aerial-cap"><p class="caption"><b>Luftansicht.</b> Visualisierung – Einrichtung beispielhaft</p></div>
<div class="rooms-block">
  <div class="kicker">Räume</div>
  <table class="rooms">{room_rows}</table>
</div>""")

    # 15 Lage
    slide("15_Lage", f"""
<div class="map-box">{lagemap}</div>
<div class="under" style="top:968px"><p class="caption"><b>Lage in Kassel.</b> Straßenbahn hellbraun. Kartendaten © OpenStreetMap-Mitwirkende</p></div>
<div class="lage"><span class="big num">2</span><span class="big-text">Minuten zu Fuß<br>zur Straßenbahn</span></div>
<p class="lage-more">Autobahn in einer Minute. Einkauf, Ärzte, Schulen, Kitas und Universität in unmittelbarer Nähe.</p>""")

    # 16 Kontakt
    slide("16_Kontakt", f"""
<img class="contact-img" src="{R}/aussenansichten/hochskaliert/Aussenansicht_Abend_Strasse_schraeg.jpg" alt="">
<div class="contact">
  <div>
    <div class="kicker accent">Besichtigung und Anfragen</div>
    <h2 class="display">Jetzt anfragen</h2>
    <p class="name">{CONTACT["name"]}</p>
    <p class="phone num">{CONTACT["phone"].replace(" ", NB)}</p>
    <p class="mail">{CONTACT["mail"]}</p>
  </div>
  <figure class="qr"><div class="tile"><img src="../aushang/img/kontakt-qr.svg" alt=""></div>
    <figcaption>Code scannen,<br>Kontakt speichern</figcaption></figure>
</div>
<div class="contact-foot"><span>{ADDRESS} · {CITY}</span><span>Erstbezug ab {MOVE_IN}</span></div>""")


CAPTIONS = f"""Bildunterschrift Aushang (Instagram_Aushang_dunkel.png)
-------------------------------------------------------
Wohnungen zu vermieten – Erstbezug im Neubau ab {MOVE_IN}.

{ADDRESS}, {CITY}: fünf Mietwohnungen von 33 bis 65 m², Kaltmiete ab 595 € zzgl. Nebenkosten.
Neue Einbauküche, Fußbodenheizung, Designboden und Glasfaser in jeder Wohnung. 2 Minuten zu Fuß zur Straßenbahn.

Besichtigung und Anfragen: {CONTACT["name"]}, Telefon {CONTACT["phone"]}, {CONTACT["mail"]}

#Kassel #KasselNiederzwehren #Mietwohnung #WohnungKassel #Neubau #Erstbezug #Wohnungssuche


Bildunterschrift Exposé-Karussell (Instagram_Expose_01 bis 16)
--------------------------------------------------------------
Fünf neue Mietwohnungen in Kassel-Niederzwehren – zum Durchwischen: Haus, Wohnungen mit Preisen und Luftansichten, Ausstattung, Lage und Kontakt.

Untergeschoss, 1 Zimmer, 33,24 m²: 595 € kalt + 75 € Nebenkosten
2. Obergeschoss mit Terrasse, 2 Zimmer, 44,70 m²: 715 € + 100 €
1. Obergeschoss, 2 Zimmer, 49,00 m²: 784 € + 110 €
Erdgeschoss, 2 Zimmer, 53,03 m²: 795 € + 125 €
Erdgeschoss Richtung Garten, 2 Zimmer, 65,04 m²: 995 € + 145 €

Erstbezug ab {MOVE_IN}. Kaution drei Kaltmieten. Alle Bilder sind Visualisierungen, die Einrichtung ist beispielhaft.
Das vollständige Exposé gibt es auf Anfrage: {CONTACT["name"]}, {CONTACT["phone"]}, {CONTACT["mail"]}

#Kassel #KasselNiederzwehren #Mietwohnung #WohnungKassel #Neubau #Erstbezug #Wohnungssuche #Einbauküche
"""


def render(job):
    path = ROOT / "_job.json"
    path.write_text(json.dumps(job))
    subprocess.run(["node", str(ROOT / "render.js"), str(path)], check=True)
    path.unlink()


def finish(png, out):
    im = Image.open(png).convert("RGB")
    assert abs(im.width / im.height - 0.8) < 0.003, (png, im.size)
    im.resize(SIZE, Image.LANCZOS).save(out, "PNG", optimize=True)
    png.unlink()


def main():
    tmp = ROOT / "_tmp"
    tmp.mkdir(exist_ok=True)
    # Aushang: A4-Seite ohne Abreißstreifen, oberer Teil 210 × 262,5 mm = genau 4:5
    render({"html": str(REPO / "aushang" / "aushang_b4_dunkel.html"), "out_dir": str(tmp), "scale": 2160 / (210 / 25.4 * 96),
            "shots": [{"selector": ".page", "file": "aushang.png", "hide": ".strips", "height_mm": 262.5}]})
    finish(tmp / "aushang.png", ROOT / "Instagram_Aushang_dunkel.png")

    build_slides()
    head = ('<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Instagram-Karussell Exposé</title>'
            '<link rel="stylesheet" href="karussell.css"></head><body>')
    (ROOT / "karussell.html").write_text(head + "\n".join(h for _, h in SLIDES) + "</body></html>")
    render({"html": str(ROOT / "karussell.html"), "out_dir": str(tmp), "scale": 2,
            "shots": [{"selector": ".slide", "index": i, "file": f"{n}.png"} for i, (n, _) in enumerate(SLIDES)]})
    names = []
    for n, _ in SLIDES:
        out = ROOT / f"Instagram_Expose_{n}.png"
        finish(tmp / f"{n}.png", out)
        names.append(out)
    tmp.rmdir()
    with zipfile.ZipFile(ROOT / "Instagram_Expose_Karussell.zip", "w", compression=zipfile.ZIP_STORED) as z:
        for p in names:
            z.write(p, p.name)
    (ROOT / "Bildunterschriften.txt").write_text(CAPTIONS)
    print(len(names), "Karussell-Bilder,", "Aushang-Bild, Bildunterschriften")


if __name__ == "__main__":
    main()
