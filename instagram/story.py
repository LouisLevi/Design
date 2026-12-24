"""Instagram-Story (9:16, 1080 × 1920 px) im Stil des schwarzen Aushangs.

Aufruf: python3 instagram/story.py
Ergebnis: instagram/Instagram_Story.png, 1080 × 1920 px (Full HD hochkant), verlustfrei (+ story.html zum Prüfen)
Oben (Profilzeile) und unten (Antwortfeld, Sticker) bleiben frei von Text: wichtige Inhalte zwischen
y = 250 und y = 1620 px.
"""
import importlib.util
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent
REPO = ROOT.parent
_spec = importlib.util.spec_from_file_location("insta", ROOT / "build.py")
IB = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(IB)
EX, NB = IB.EX, IB.NB


def html():
    poster = (REPO / "aushang" / "aushang_b4_dunkel.html").read_text()
    bgmap = re.search(r'<svg class="bgmap".*?</svg>', poster, flags=re.S).group(0)
    bgmap = bgmap.replace('width="210mm" height="297mm"', 'preserveAspectRatio="xMidYMax slice"', 1)
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Instagram-Story</title>
<link rel="stylesheet" href="karussell.css"><link rel="stylesheet" href="story.css"></head><body>
<section class="story">
  {bgmap}
  <img class="story-img" src="../renderings/aussenansichten/hochskaliert/Aussenansicht_Abend_Strasse_frontal.jpg" alt="">
  <div class="story-shade"></div>
  <div class="story-fade"></div>
  <div class="story-text">
    <div class="accent-rule"></div>
    <div class="kicker accent">Erstbezug ab {EX.MOVE_IN}</div>
    <h1 class="display">Wohnungen<br>zu vermieten</h1>
    <p class="story-address">{EX.ADDRESS}, Kassel-Niederzwehren</p>
    <div class="story-facts num"><span>5 Wohnungen</span><span>33–65{NB}m²</span><span>ab 595{NB}€ kalt</span></div>
    <p class="story-feat">Neue Einbauküche, Fußbodenheizung und Glasfaser in jeder Wohnung</p>
    <div class="story-contact">
      <div class="kicker">Besichtigung und Anfragen · {EX.CONTACT["name"]}</div>
      <p class="phone display num">{EX.CONTACT["phone"].replace(" ", NB)}</p>
    </div>
  </div>
  <div class="story-cap caption">Visualisierung</div>
</section></body></html>"""


def main():
    (ROOT / "story.html").write_text(html())
    tmp = ROOT / "_tmp"
    tmp.mkdir(exist_ok=True)
    IB.render({"html": str(ROOT / "story.html"), "out_dir": str(tmp), "scale": 2, "viewport": {"width": 1200, "height": 2100},
               "shots": [{"selector": ".story", "file": "story.png"}]})
    im = Image.open(tmp / "story.png").convert("RGB")
    assert abs(im.width / im.height - 9 / 16) < 0.002, im.size
    im.resize((1080, 1920), Image.LANCZOS).save(ROOT / "Instagram_Story.png", "PNG", optimize=True)
    (tmp / "story.png").unlink()
    tmp.rmdir()
    print("Instagram_Story.png 1080 × 1920")


if __name__ == "__main__":
    main()
