"""Instagram-Reel aus dem Karussell: die 16 Bilder nacheinander mit weicher Überblendung, in hoher Qualität.

Aufruf: python3 instagram/reel.py   (zuerst instagram/build.py, das karussell.html erzeugt)
Ergebnis:
- instagram/Instagram_Reel_Expose.mp4      1080 × 1920 (Full HD, 9:16), 30 Bilder/s, H.264 mit hoher Datenrate
- instagram/Instagram_Reel_Expose_4K.mp4   2160 × 3840 (4K, 9:16), gleiche Bilder und Zeiten
- instagram/Instagram_Reel_Titelbild.png   Titelbild (Cover) 1080 × 1920
Beide Videos mit stiller Tonspur (Musik lässt sich in Instagram darüberlegen) und BT.709-Farbangaben.

Qualität: Die Bilder werden direkt aus karussell.html in 2160 × 2700 px gerendert (nicht aus den verkleinerten
PNGs); die Full-HD-Fassung wird daraus mit Lanczos verkleinert. Jedes 4:5-Bild steht auf der Hintergrundfarbe
des Karussells, etwas oberhalb der Mitte, damit die Bedienelemente von Instagram unten nichts verdecken.
"""
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent
BG = (0x16, 0x15, 0x13)          # Hintergrund des Karussells
FADE = 0.6                       # Überblendung in Sekunden
FPS = 30
DEFAULT = 3.5                    # Standzeit je Bild in Sekunden; Bilder mit viel Text länger
LONGER = {"03_Die_Wohnungen": 5.0, "04_Ausstattung": 4.5, "16_Kontakt": 5.0}
# Fassung: (Datei, Breite, Höhe, Abstand oben, CRF, Preset, Level)
VERSIONS = [("Instagram_Reel_Expose.mp4", 1080, 1920, 200, 12, "veryslow", "4.2"),
            ("Instagram_Reel_Expose_4K.mp4", 2160, 3840, 400, 14, "slow", "5.1")]


def slide_names():
    names = [p.stem.removeprefix("Instagram_Expose_") for p in sorted(ROOT.glob("Instagram_Expose_*.png"))]
    assert len(names) == 16, f"{len(names)} Karussell-Bilder gefunden"
    return names


def render_slides(tmp, names):
    """Alle Karussell-Bilder in 2160 × 2700 px aus karussell.html (wie build.py, aber ohne Verkleinerung)."""
    job = {"html": str(ROOT / "karussell.html"), "out_dir": str(tmp), "scale": 2,
           "shots": [{"selector": ".slide", "index": i, "file": f"{n}.png"} for i, n in enumerate(names)]}
    (tmp / "job.json").write_text(json.dumps(job))
    subprocess.run(["node", str(ROOT / "render.js"), str(tmp / "job.json")], check=True, stdout=subprocess.DEVNULL)


def frames(tmp, names, w, h, top):
    out = []
    for n in names:
        src = Image.open(tmp / f"{n}.png").convert("RGB")
        img_w, img_h = w, round(w * 5 / 4)
        if src.size != (img_w, img_h):
            src = src.resize((img_w, img_h), Image.LANCZOS)
        canvas = Image.new("RGB", (w, h), BG)
        canvas.paste(src, (0, top))
        p = tmp / f"frame_{w}_{n}.png"
        canvas.save(p)
        out.append((p, LONGER.get(n, DEFAULT)))
    return out


def encode(clips, out, crf, preset, level):
    args = ["ffmpeg", "-y", "-loglevel", "error"]
    for i, (p, d) in enumerate(clips):
        length = d + (FADE if i < len(clips) - 1 else 0)
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{length:.3f}", "-i", str(p)]
    total = sum(d for _, d in clips)
    args += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
    chain, prev, offset = [], "[0:v]", 0.0
    for k in range(1, len(clips)):          # Versatz k = Summe der Standzeiten der ersten k Bilder
        offset += clips[k - 1][1]
        chain.append(f"{prev}[{k}:v]xfade=transition=fade:duration={FADE}:offset={offset:.3f}[v{k}]")
        prev = f"[v{k}]"
    chain.append(f"{prev}scale=out_color_matrix=bt709:out_range=tv:flags=lanczos,format=yuv420p[out]")
    args += ["-filter_complex", ";".join(chain), "-map", "[out]", "-map", f"{len(clips)}:a",
             "-c:v", "libx264", "-preset", preset, "-tune", "stillimage", "-crf", str(crf),
             "-profile:v", "high", "-level", level, "-g", str(FPS * 2), "-r", str(FPS),
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
             "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(ROOT / out)]
    subprocess.run(args, check=True)
    return total


def main():
    names = slide_names()
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        render_slides(tmp, names)
        for out, w, h, top, crf, preset, level in VERSIONS:
            clips = frames(tmp, names, w, h, top)
            total = encode(clips, out, crf, preset, level)
            if w == 1080:
                Image.open(clips[0][0]).save(ROOT / "Instagram_Reel_Titelbild.png")
            print(out, f"{w} × {h}, {total:.1f} s, {(ROOT / out).stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
