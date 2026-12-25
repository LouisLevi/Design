"""Instagram-Reel aus dem Karussell: die 16 Bilder nacheinander mit weicher Überblendung.

Aufruf: python3 instagram/reel.py   (zuerst instagram/build.py für die Karussell-Bilder)
Ergebnis: instagram/Instagram_Reel_Expose.mp4 – 1080 × 1920 (9:16), 30 Bilder/s, H.264, etwa 60 s,
          mit stiller Tonspur (Musik lässt sich in Instagram darüberlegen)
          instagram/Instagram_Reel_Titelbild.png – Titelbild (Cover) im selben Format

Jedes 4:5-Bild steht auf der Hintergrundfarbe des Karussells, etwas oberhalb der Mitte, damit die
Bedienelemente von Instagram unten (Beschreibung, Knöpfe) nichts Wichtiges verdecken.
"""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent
OUT = ROOT / "Instagram_Reel_Expose.mp4"
W, H = 1080, 1920
IMG_H = 1350                     # 4:5-Bild in voller Breite
TOP = 200                        # oben 200 px, unten 370 px frei (Bedienelemente von Instagram)
BG = (0x16, 0x15, 0x13)          # Hintergrund des Karussells
FADE = 0.6                       # Überblendung in Sekunden
FPS = 30
# Standzeit je Bild in Sekunden; Bilder mit viel Text länger
LONGER = {"03_Die_Wohnungen": 5.0, "04_Ausstattung": 4.5, "16_Kontakt": 5.0}
DEFAULT = 3.5


def frames(tmp):
    files = sorted(ROOT.glob("Instagram_Expose_*.png"))
    assert len(files) == 16, f"{len(files)} Karussell-Bilder gefunden"
    out = []
    for f in files:
        key = f.stem.removeprefix("Instagram_Expose_")
        canvas = Image.new("RGB", (W, H), BG)
        canvas.paste(Image.open(f).convert("RGB").resize((W, IMG_H), Image.LANCZOS), (0, TOP))
        p = tmp / f"{key}.png"
        canvas.save(p)
        out.append((p, LONGER.get(key, DEFAULT)))
    return out


def main():
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        clips = frames(tmp)
        args = ["ffmpeg", "-y", "-loglevel", "error"]
        for i, (p, d) in enumerate(clips):
            length = d + (FADE if i < len(clips) - 1 else 0)
            args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{length:.3f}", "-i", str(p)]
        total = sum(d for _, d in clips)
        args += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
        # Überblendungen: Versatz k = Summe der Standzeiten der ersten k Bilder
        chain, prev, offset = [], "[0:v]", 0.0
        for k in range(1, len(clips)):
            offset += clips[k - 1][1]
            label = f"[v{k}]"
            chain.append(f"{prev}[{k}:v]xfade=transition=fade:duration={FADE}:offset={offset:.3f}{label}")
            prev = label
        chain.append(f"{prev}format=yuv420p[out]")
        args += ["-filter_complex", ";".join(chain), "-map", "[out]", "-map", f"{len(clips)}:a",
                 "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-r", str(FPS),
                 "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(OUT)]
        subprocess.run(args, check=True)
        Image.open(clips[0][0]).save(ROOT / "Instagram_Reel_Titelbild.png")
    print(OUT.name, f"{total:.1f} s")


if __name__ == "__main__":
    main()
