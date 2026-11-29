"""Lagekarte Kassel als SVG: eigene, ruhige Gestaltung aus OpenStreetMap-Daten, rote Nadel am Haus.

Aufruf: python3 aushang/karte.py            (schreibt aushang/img/karte.svg)
Daten: Overpass-Abfrage aus aushang/karte_abfrage.overpassql, zwischengespeichert in
~/.cache/expose/osm_kassel.json (wird bei Bedarf neu geladen).
Kartendaten © OpenStreetMap-Mitwirkende, Lizenz ODbL – Quellenangabe steht in der Bildunterschrift.

Die Karte ist eine Vektorgrafik in mm (Breite W × Höhe H); Beschriftungen stehen als Text im SVG und
werden mit den Schriften der Seite gesetzt (das SVG wird direkt ins HTML eingebettet).
"""
import json
import math
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
CACHE = Path.home() / ".cache" / "expose" / "osm_kassel.json"
QUERY = ROOT / "karte_abfrage.overpassql"
SERVERS = ["https://overpass.private.coffee/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
           "https://overpass-api.de/api/interpreter"]

HOUSE = (51.2807113, 9.4597151)          # Altenbaunaer Straße 26 (Gebäude laut OpenStreetMap)
PLACES = [  # (Breite, Länge, Beschriftung, Ausrichtung, senkrechter Versatz in mm)
    (51.31570, 9.49770, "Innenstadt", "start", 0),
    (51.31280, 9.44660, "Bahnhof Wilhelmshöhe", "end", -1.9),   # über der Straßenbahnlinie
]

COL = {  # Farben (hell, warm)
    "bg": "#f1ede6", "green": "#e1e5d6", "water": "#cdd9de", "road": "#ffffff", "major": "#ffffff",
    "motorway": "#e7ddce", "rail": "#bdb4a7", "tram": "#8a6548", "ink": "#1b1a18", "graphite": "#67625b",
    "pin": "#c4161c",
}


FONT = ROOT.parent / "expose" / "assets" / "fonts" / "IBMPlexSans-Medium.ttf"


def text_w(text, size, spacing=0.1):
    """Breite einer Beschriftung in mm (IBM Plex Sans Medium), für das Feld hinter dem Text."""
    from PIL import ImageFont
    return ImageFont.truetype(str(FONT), 200).getlength(text) / 200 * size + spacing * len(text)


def plate(x, y, text, size, anchor, fill):
    """Feld in Kartenfarbe hinter einer Beschriftung (y = Grundlinie), damit Linien sie nicht kreuzen."""
    w = text_w(text, size)
    x0 = x - w if anchor == "end" else x
    return (f'<rect x="{x0 - 0.6:.2f}" y="{y - size * 0.86:.2f}" width="{w + 1.2:.2f}" height="{size * 1.2:.2f}" '
            f'fill="{fill}"/>')


def load(cache=CACHE, query=QUERY):
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        data = urllib.parse.urlencode({"data": query.read_text()}).encode()
        for url in SERVERS:
            try:
                req = urllib.request.Request(url, data=data, headers={"User-Agent": "expose-karte/1.0"})
                cache.write_bytes(urllib.request.urlopen(req, timeout=300).read())
                json.loads(cache.read_text())
                break
            except Exception as err:  # nächster Server
                print(url, err)
    return json.loads(cache.read_text())["elements"]


# Hintergrundkarte: größerer Ausschnitt, nur Straßen und Bahnlinien
BG_CACHE = Path.home() / ".cache" / "expose" / "osm_kassel_hintergrund.json"
BG_QUERY = ROOT / "karte_hintergrund.overpassql"
BG_BOX = (51.215, 9.360, 51.350, 9.590)   # Süd, West, Nord, Ost – wie in der Abfrage


class Proj:
    """Ausschnitt um einen Mittelpunkt; gleicher Maßstab in beiden Richtungen (Breitenkreis-Korrektur)."""

    def __init__(self, center, km_w, w_mm, h_mm):
        self.lat0, self.lon0 = center
        self.w, self.h = w_mm, h_mm
        self.mm_per_km = w_mm / km_w
        self.kx = 111.32 * math.cos(math.radians(self.lat0))
        self.ky = 110.57

    def __call__(self, lat, lon):
        return (self.w / 2 + (lon - self.lon0) * self.kx * self.mm_per_km,
                self.h / 2 - (lat - self.lat0) * self.ky * self.mm_per_km)


def rings(ways):
    """Wegstücke einer Multipolygon-Relation zu geschlossenen Ringen verbinden."""
    segs = [list(w) for w in ways if len(w) > 1]
    out = []
    while segs:
        ring = segs.pop()
        changed = True
        while ring[0] != ring[-1] and changed:
            changed = False
            for i, s in enumerate(segs):
                if s[0] == ring[-1]:
                    ring += s[1:]
                elif s[-1] == ring[-1]:
                    ring += s[::-1][1:]
                elif s[-1] == ring[0]:
                    ring = s[:-1] + ring
                elif s[0] == ring[0]:
                    ring = s[::-1][:-1] + ring
                else:
                    continue
                segs.pop(i)
                changed = True
                break
        out.append(ring)
    return out


def path(pts, proj, close=False):
    xy = [proj(lat, lon) for lat, lon in pts]
    d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in xy)
    return d + ("Z" if close else "")


def build(w_mm=107, h_mm=60, km_w=9.9, center=(51.2985, 9.4745), out=ROOT / "img" / "karte.svg", bg=None,
          palette=None, places=None):
    """palette: Farben, die COL überschreiben (z. B. für die dunkle Fassung); places: eigene Ortsliste."""
    C = {**COL, **(palette or {})}
    places = PLACES if places is None else places
    els = load()
    proj = Proj(center, km_w, w_mm, h_mm)
    green, water, roads, rails, trams, rivers = [], [], {}, [], [], []
    for e in els:
        t = e.get("tags", {})
        if e["type"] == "way":
            g = [(p["lat"], p["lon"]) for p in e.get("geometry", [])]
            if len(g) < 2:
                continue
            closed = g[0] == g[-1]
            if t.get("highway"):
                roads.setdefault(t["highway"].replace("_link", ""), []).append(g)
            elif t.get("railway") in ("rail", "light_rail"):
                rails.append(g)
            elif t.get("railway") == "tram":
                trams.append(g)
            elif t.get("waterway") == "river":
                rivers.append(g)
            elif t.get("natural") == "water" and closed:
                water.append([g])
            elif closed:
                green.append([g])
        elif e["type"] == "relation":
            members = [[(p["lat"], p["lon"]) for p in m.get("geometry", [])] for m in e.get("members", [])
                       if m.get("type") == "way" and m.get("geometry")]
            target = water if e.get("tags", {}).get("natural") == "water" else green
            target.append(rings(members))

    def poly(groups, fill):
        ds = []
        for group in groups:
            d = " ".join(path(r, proj, True) for r in group if len(r) > 2)
            if d:
                ds.append(f'<path d="{d}" fill="{fill}" fill-rule="evenodd"/>')
        return "".join(ds)

    def lines(gs, stroke, width, extra=""):
        if not gs:
            return ""
        d = " ".join(path(g, proj) for g in gs)
        return (f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" '
                f'stroke-linecap="round" stroke-linejoin="round"{extra}/>')

    minor = sum((roads.get(k, []) for k in ("residential", "unclassified", "living_street", "pedestrian")), [])
    mid = roads.get("tertiary", []) + roads.get("secondary", [])
    major = roads.get("primary", []) + roads.get("trunk", [])
    mways = roads.get("motorway", [])

    hx, hy = proj(*HOUSE)
    labels = []
    fill = bg or C["bg"]
    for lat, lon, text, anchor, dy in places:
        x, y = proj(lat, lon)
        dx = 1.8 if anchor == "start" else -1.8
        labels.append(plate(x + dx, y + 0.9 + dy, text, 2.15, anchor, fill) +
                      f'<circle cx="{x:.2f}" cy="{y:.2f}" r="0.75" fill="{C["ink"]}"/>'
                      f'<text x="{x + dx:.2f}" y="{y + 0.9 + dy:.2f}" text-anchor="{anchor}" class="map-label">{text}</text>')
    # Nadel: Spitze genau auf dem Haus
    pin = (f'<g transform="translate({hx:.2f},{hy:.2f})">'
           f'<path d="M0,0 C-0.6,-2.2 -2.6,-3.4 -2.6,-5.6 A2.6,2.6 0 1 1 2.6,-5.6 C2.6,-3.4 0.6,-2.2 0,0Z" '
           f'fill="{C["pin"]}" stroke="{C.get("pin_edge", "#ffffff")}" stroke-width="0.35"/>'
           f'<circle cx="0" cy="-5.6" r="0.95" fill="#ffffff"/></g>'
           + plate(hx + 3.6, hy - 4.6, "Altenbaunaer Straße 26", 2.5, "start", fill) +
           f'<text x="{hx + 3.6:.2f}" y="{hy - 4.6:.2f}" class="map-label map-house">Altenbaunaer Straße 26</text>')
    km = proj.mm_per_km
    sx, sy = w_mm - 4 - km, h_mm - 3.2
    scale = (f'<g class="map-scale"><line x1="{sx:.2f}" y1="{sy}" x2="{sx + km:.2f}" y2="{sy}" stroke="{C["ink"]}" stroke-width="0.3"/>'
             f'<line x1="{sx:.2f}" y1="{sy - 0.8}" x2="{sx:.2f}" y2="{sy + 0.01}" stroke="{C["ink"]}" stroke-width="0.3"/>'
             f'<line x1="{sx + km:.2f}" y1="{sy - 0.8}" x2="{sx + km:.2f}" y2="{sy + 0.01}" stroke="{C["ink"]}" stroke-width="0.3"/>'
             f'<text x="{sx + km / 2:.2f}" y="{sy - 1.2}" text-anchor="middle" class="map-small">1 km</text></g>')
    svg = (f'<svg class="map" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w_mm} {h_mm}" '
           f'width="{w_mm}mm" height="{h_mm}mm"><defs><clipPath id="mapclip"><rect width="{w_mm}" height="{h_mm}"/></clipPath></defs>'
           f'<g clip-path="url(#mapclip)"><rect width="{w_mm}" height="{h_mm}" fill="{bg or C["bg"]}"/>'
           + poly(green, C["green"]) + poly(water, C["water"])
           + lines(rivers, C["water"], 0.9)
           + lines(minor, C["road"], 0.32) + lines(mid, C["major"], 0.55) + lines(major, C["major"], 0.8)
           + lines(mways, C["motorway"], 1.0)
           + lines(rails, C["rail"], 0.28)
           + lines(trams, C["tram"], 0.3)
           + "".join(labels) + pin + scale + "</g></svg>")
    out.parent.mkdir(exist_ok=True)
    out.write_text(svg)
    print(f"{out.name}: {w_mm} × {h_mm} mm, Haus bei x {hx:.1f} mm, y {hy:.1f} mm, {len(svg) / 1e6:.1f} MB")
    return svg


if __name__ == "__main__":
    build()


def background(w_mm, h_mm, km_w, house_at, colors, out=None, clip_id="bgclip"):
    """Karte nur als Gestaltungselement: Straßen und Bahnlinien in gedämpften Tönen, ohne Beschriftung,
    dazu ein kleiner Ring an der Altenbaunaer Straße. house_at: Lage des Hauses im Bild (x, y in mm).
    colors: bg (None = transparent), minor, mid, major, motorway, rail, marker."""
    mm_per_km = w_mm / km_w
    kx = 111.32 * math.cos(math.radians(HOUSE[0]))
    center = (HOUSE[0] + (house_at[1] - h_mm / 2) / mm_per_km / 110.57,
              HOUSE[1] - (house_at[0] - w_mm / 2) / mm_per_km / kx)
    proj = Proj(center, km_w, w_mm, h_mm)
    # Kontrolle: Ausschnitt muss innerhalb der geladenen Daten liegen (Abfrage-Rechteck)
    lat_half = h_mm / 2 / mm_per_km / 110.57
    lon_half = w_mm / 2 / mm_per_km / kx
    s_, w_, n_, e_ = BG_BOX
    assert s_ <= center[0] - lat_half and center[0] + lat_half <= n_, "Ausschnitt größer als die Kartendaten (Breite)"
    assert w_ <= center[1] - lon_half and center[1] + lon_half <= e_, "Ausschnitt größer als die Kartendaten (Länge)"
    roads, rails = {}, []
    for e in load(BG_CACHE, BG_QUERY):
        t = e.get("tags", {})
        if e["type"] != "way":
            continue
        g = [(p["lat"], p["lon"]) for p in e.get("geometry", [])]
        if len(g) < 2:
            continue
        if t.get("highway"):
            roads.setdefault(t["highway"].replace("_link", ""), []).append(g)
        elif t.get("railway") in ("rail", "light_rail", "tram"):
            rails.append(g)

    def lines(gs, stroke, width):
        if not gs:
            return ""
        d = " ".join(path(g, proj) for g in gs)
        return (f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>')

    minor = sum((roads.get(k, []) for k in ("residential", "unclassified", "living_street", "pedestrian")), [])
    mid = roads.get("tertiary", []) + roads.get("secondary", [])
    major = roads.get("primary", []) + roads.get("trunk", [])
    hx, hy = proj(*HOUSE)
    c = colors
    marker = (f'<circle cx="{hx:.2f}" cy="{hy:.2f}" r="2.1" fill="none" stroke="{c["marker"]}" stroke-width="0.35"/>'
              f'<circle cx="{hx:.2f}" cy="{hy:.2f}" r="0.6" fill="{c["marker"]}"/>')
    svg = (f'<svg class="bgmap" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w_mm} {h_mm}" width="{w_mm}mm" '
           f'height="{h_mm}mm" aria-hidden="true"><defs><clipPath id="{clip_id}"><rect width="{w_mm}" height="{h_mm}"/>'
           f'</clipPath></defs><g clip-path="url(#{clip_id})">'
           + (f'<rect width="{w_mm}" height="{h_mm}" fill="{c["bg"]}"/>' if c.get("bg") else "")
           + lines(rails, c["rail"], 0.25)
           + lines(minor, c["minor"], 0.28) + lines(mid, c["mid"], 0.5) + lines(major, c["major"], 0.75)
           + lines(roads.get("motorway", []), c["motorway"], 0.95)
           + marker + "</g></svg>")
    if out:
        out.write_text(svg)
    print(f"Hintergrundkarte {w_mm} × {h_mm} mm, {km_w} km breit, Haus bei {hx:.1f} / {hy:.1f} mm, {len(svg) / 1e6:.1f} MB")
    return svg
