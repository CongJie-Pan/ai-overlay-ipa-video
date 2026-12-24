#!/usr/bin/env python3
"""合成：背景（已放慢、已加標記）＋透明角色＋配音音樂＋字幕，角色可以在指定時間換到另一邊，避開教具。
用法: compose_sides.py out/bg_notes.mp4 out/overlay.mov out/mix.wav out/subs.ass 成品.mp4 --sides "0:右,27.6:左,84.7:右:溶" [--height 0.593] [--shift 0.17] [--range 20,30]
--sides：從幾秒開始站哪邊。原片同時換鏡頭的地方直接切；沒有換鏡頭的地方加「:溶」（0.25 秒）。
--height：角色畫面高度佔全片高度的比例（V067 用 0.593，1080p 是 640 px）。--shift：角色畫面往外超出邊界的比例，讓人靠邊站。
--range：只輸出這幾秒，用來先看換邊的地方。做完看換邊前後各幾格，手不能被畫面邊緣切掉。"""
import argparse, json, subprocess
from common import need_ffmpeg, duration, default_fontsdir, filter_path
ap = argparse.ArgumentParser()
for k in ("bg", "overlay", "audio", "ass", "out"): ap.add_argument(k)
ap.add_argument("--sides", default="0:右"); ap.add_argument("--height", type=float, default=.593); ap.add_argument("--shift", type=float, default=.17); ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--range"); ap.add_argument("--fontsdir", default=default_fontsdir()); ap.add_argument("--crf", default="18"); a = ap.parse_args(); need_ffmpeg()
s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "json", a.bg], capture_output=True, text=True, check=True).stdout)["streams"][0]
W, H, D = s["width"], s["height"], duration(a.bg); h = round(H * a.height / 2) * 2; F = .25; seg = []
for x in a.sides.split(","):
    t, side, *fx = x.strip().split(":")
    if side not in "左右": raise SystemExit("--sides 只能寫 左 或 右")
    seg.append((float(t), side, bool(fx)))
n = len(seg); g = [f"[0:v]fps={a.fps}[v0]", f"[1:v]format=rgba,scale=-2:{h}:flags=lanczos,fps={a.fps}:start_time=0,split={n}" + "".join(f"[c{i}]" for i in range(n))]
for i, (t, side, diss) in enumerate(seg):
    e, out = (seg[i + 1][0], seg[i + 1][2]) if i + 1 < n else (D + 1, False); f = []
    if diss: f.append(f"fade=t=in:st={t - F / 2}:d={F}:alpha=1")
    if out: f.append(f"fade=t=out:st={e - F / 2}:d={F}:alpha=1")
    g.append(f"[c{i}]{','.join(f) or 'null'}[k{i}]"); x = f"-overlay_w*{a.shift}" if side == "左" else f"main_w-overlay_w*{1 - a.shift}"; half = .5 / a.fps
    g.append(f"[v{i}][k{i}]overlay=x={x}:y=main_h-overlay_h:eof_action=repeat:enable='gte(t,{t - (F / 2 if diss else half):.4f})*lt(t,{e + (F / 2 if out else -half):.4f})'[v{i + 1}]")
g.append(f"[v{n}]subtitles=filename={filter_path(a.ass)}:fontsdir={filter_path(a.fontsdir)},format=yuv420p[o]")
r = [float(x) for x in a.range.split(",")] if a.range else None
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.bg, "-i", a.overlay, "-i", a.audio, "-filter_complex", ";".join(g), "-map", "[o]", "-map", "2:a", *(["-ss", str(r[0]), "-t", str(r[1] - r[0])] if r else ["-t", f"{D:.3f}"]),
                "-c:v", "libx264", "-crf", a.crf, "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)
print("wrote", a.out)
