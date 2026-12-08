#!/usr/bin/env python3
"""Final video: background (original without sound and burned-in subtitles)
+ transparent character overlay (bottom-right) + new voice + new subtitles.
Usage: compose.py BG.mp4 overlay.mov voice.wav subs.ass OUT.mp4 [--dur SEC] [--fontsdir DIR] [--right 10] [--bottom 6]
Works on Windows, macOS and Linux (paths with drive letters, spaces or Chinese are fine).
"""
import argparse, subprocess
from common import need_ffmpeg, default_fontsdir, filter_path, duration

ap = argparse.ArgumentParser()
for k in ("bg", "overlay", "voice", "ass", "out"): ap.add_argument(k)
ap.add_argument("--dur", type=float); ap.add_argument("--fontsdir", default=default_fontsdir())
ap.add_argument("--right", type=int, default=10); ap.add_argument("--bottom", type=int, default=6)
a = ap.parse_args(); need_ffmpeg()
dur = a.dur or duration(a.bg)
vf = (f"[0:v][1:v]overlay=x=W-w-{a.right}:y=H-h-{a.bottom}:eof_action=pass,"
      f"subtitles=filename={filter_path(a.ass)}:fontsdir={filter_path(a.fontsdir)},format=yuv420p[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.bg, "-i", a.overlay, "-i", a.voice, "-filter_complex", vf,
                "-map", "[o]", "-map", "2:a", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
                "-c:a", "aac", "-b:a", "160k", "-t", f"{dur:.3f}", a.out], check=True)
print("wrote", a.out)
