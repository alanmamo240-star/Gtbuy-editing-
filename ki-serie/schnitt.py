#!/usr/bin/env python3
"""Fügt KI-Clips zu einer fertigen Reel-Folge zusammen (9:16, 1080x1920).

Aufruf:
    python3 ki-serie/schnitt.py <clip-ordner> "<Serientitel>" "<Untertitel>" [ausgabe.mp4]

Clips im Ordner werden alphabetisch sortiert (szene1.mp4, szene2.mp4, ...).
Ergebnis: Titel am Anfang, Überblendungen, Film-Look, Endkarte "Fortsetzung folgt".
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

W, H, FPS = 1080, 1920, 30
XFADE = 0.5          # Länge der Überblendung in Sekunden
END_CARD = 2.5       # Länge der Endkarte
TITLE_DUR = 3.0      # wie lange der Titel sichtbar ist
FONT_TITLE = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SUB = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
         "-of", "json", str(path)],
        check=True, capture_output=True, text=True).stdout
    info = json.loads(out)
    has_audio = any(s.get("codec_type") == "audio" for s in info.get("streams", []))
    return float(info["format"]["duration"]), has_audio


def esc(text):
    """Text für ffmpeg drawtext absichern."""
    return (text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")
            .replace("%", "\\%").replace(",", "\\,"))


def normalize(src, dst):
    """Clip auf 1080x1920 / 30 fps / Stereo-Ton bringen (füllt fehlenden Ton mit Stille)."""
    dur, has_audio = probe(src)
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"fps={FPS},setsar=1,format=yuv420p")
    cmd = ["ffmpeg", "-y", "-i", str(src)]
    if not has_audio:
        cmd += ["-f", "lavfi", "-t", f"{dur}", "-i", "anullsrc=r=48000:cl=stereo"]
    cmd += ["-vf", vf, "-map", "0:v:0", "-map", "0:a:0" if has_audio else "1:a:0",
            "-ar", "48000", "-ac", "2", "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            "-c:a", "aac", "-b:a", "192k", "-shortest", str(dst)]
    run(cmd)
    return probe(dst)[0]


def end_card(dst):
    text1 = esc("Fortsetzung folgt…")
    text2 = esc("Teil 2")
    vf = (f"drawtext=fontfile={FONT_SUB}:text='{text1}':fontsize=78:fontcolor=white:"
          f"x=(w-text_w)/2:y=h/2-90:alpha='min(1,t/0.6)',"
          f"drawtext=fontfile={FONT_TITLE}:text='{text2}':fontsize=110:fontcolor=0xE8D2A6:"
          f"x=(w-text_w)/2:y=h/2+20:alpha='min(1,max(0,(t-0.5)/0.6))'")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0806:s={W}x{H}:r={FPS}:d={END_CARD}",
         "-f", "lavfi", "-t", f"{END_CARD}", "-i", "anullsrc=r=48000:cl=stereo",
         "-vf", vf + ",format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "16",
         "-c:a", "aac", "-b:a", "192k", "-shortest", str(dst)])
    return END_CARD


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    clip_dir = Path(sys.argv[1])
    title, subtitle = sys.argv[2], sys.argv[3]
    out = Path(sys.argv[4]) if len(sys.argv) > 4 else clip_dir.parent / (
        title.lower().replace(" ", "_") + "_" + clip_dir.parent.name.replace("-", "") + ".mp4")

    clips = sorted(p for p in clip_dir.iterdir() if p.suffix.lower() in VIDEO_EXT)
    if not clips:
        sys.exit(f"Keine Clips in {clip_dir} gefunden.")
    print(f"{len(clips)} Clips gefunden: " + ", ".join(c.name for c in clips))

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        parts, durs = [], []
        for i, c in enumerate(clips):
            p = tmp / f"n{i}.mp4"
            durs.append(normalize(c, p))
            parts.append(p)
        p = tmp / "end.mp4"
        durs.append(end_card(p))
        parts.append(p)

        # Überblendungen verketten
        inputs, fc = [], []
        for p in parts:
            inputs += ["-i", str(p)]
        vlast, alast, offset = "0:v", "0:a", 0.0
        for i in range(1, len(parts)):
            offset += durs[i - 1] - XFADE
            fc.append(f"[{vlast}][{i}:v]xfade=transition=fade:duration={XFADE}:offset={offset:.3f}[v{i}]")
            fc.append(f"[{alast}][{i}:a]acrossfade=d={XFADE}[a{i}]")
            vlast, alast = f"v{i}", f"a{i}"

        # Film-Look + Titel
        t, s = esc(title.upper()), esc(subtitle)
        fade = f"if(lt(t,0.4),t/0.4,if(lt(t,{TITLE_DUR - 0.6}),1,max(0,({TITLE_DUR}-t)/0.6)))"
        fc.append(
            f"[{vlast}]eq=contrast=1.04:saturation=0.92:gamma=0.98,"
            f"colorbalance=rs=0.03:bs=-0.03:rh=0.02:bh=-0.02,"
            f"noise=alls=7:allf=t,vignette=PI/5,"
            f"drawtext=fontfile={FONT_TITLE}:text='{t}':fontsize=104:fontcolor=white:"
            f"shadowcolor=black@0.6:shadowx=0:shadowy=4:x=(w-text_w)/2:y=h*0.70:"
            f"alpha='{fade}':enable='lt(t,{TITLE_DUR})',"
            f"drawtext=fontfile={FONT_SUB}:text='{s}':fontsize=60:fontcolor=0xE8D2A6:"
            f"shadowcolor=black@0.6:shadowx=0:shadowy=3:x=(w-text_w)/2:y=h*0.70+130:"
            f"alpha='{fade}':enable='lt(t,{TITLE_DUR})',format=yuv420p[vout]")
        run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc),
             "-map", "[vout]", "-map", f"[{alast}]", "-c:v", "libx264", "-preset", "medium",
             "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])

    total = sum(durs) - XFADE * (len(durs) - 1)
    print(f"Fertig: {out}  ({total:.1f} s)")


if __name__ == "__main__":
    main()
