#!/usr/bin/env python3
"""Lay out a voice track phrase by phrase (method C: replacing an on-screen presenter).
Usage: layout_phrases.py phrases.json VOICE_DIR OUT_DIR --dur 64.2 [--lufs -16] [--gap 0.12]

phrases.json:
{
 "groups": [ {"name": "鏡頭2", "start": 34.40, "end": 48.45}, ... ],     # one per segment / shot
 "phrases": [ {"id": 1, "group": "鏡頭2", "t": "嘿！", "at": 34.45}, ... ]  # at = original phrase onset (s)
}
VOICE_DIR has p01.mp3, p02.mp3 … (one file per phrase id; split sentences at commas!).
Each phrase starts at max(its "at", previous phrase end + gap); if a group would run past its
"end", the whole group is sped up evenly (ffmpeg atempo, never librosa stretch) until it fits.
Writes OUT_DIR/voice.wav (two-pass loudnorm, -16 LUFS, -1.5 dBTP) and OUT_DIR/placed.json
(vstart/vend per phrase, usable by make_subs.py).
"""
import os, json, glob, argparse, subprocess, tempfile
import numpy as np, librosa, soundfile as sf
import common  # utf-8 console on Windows
from common import need_ffmpeg

ap = argparse.ArgumentParser(); ap.add_argument("phrases"); ap.add_argument("voice_dir"); ap.add_argument("out")
ap.add_argument("--dur", type=float, required=True); ap.add_argument("--lufs", type=float, default=-16)
ap.add_argument("--gap", type=float, default=0.12)
a = ap.parse_args(); need_ffmpeg(); SR = 48000; tmp = tempfile.mkdtemp(); os.makedirs(a.out, exist_ok=True)
C = json.load(open(a.phrases, encoding="utf-8-sig")); P = {p["id"]: p for p in C["phrases"]}

def load(i):
    f = (sorted(glob.glob(os.path.join(a.voice_dir, f"p{i:02d}.*"))) or [None])[0]
    if not f: raise SystemExit(f"缺少配音檔 p{i:02d}.mp3（{P[i]['t']}）")
    y, _ = librosa.load(f, sr=SR, mono=True); return librosa.effects.trim(y, top_db=35)[0]

def tempo(y, r):
    if r <= 1.001: return y
    i, o = os.path.join(tmp, "a.wav"), os.path.join(tmp, "b.wav"); sf.write(i, y, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", i, "-af", f"atempo={r:.4f}", o], check=True)
    return librosa.load(o, sr=SR)[0]

Y = {i: load(i) for i in P}
track = np.zeros(int(a.dur * SR), np.float32); placed = []
for g in C["groups"]:
    ids = [p["id"] for p in C["phrases"] if p["group"] == g["name"]]
    def lay(r):
        out, t = [], g["start"]
        for i in ids:
            st = max(P[i]["at"], t if out else g["start"]); d = len(Y[i]) / SR / r
            out.append((i, st, st + d)); t = st + d + a.gap
        return out
    r = 1.0
    while ids and lay(r)[-1][2] > g["end"] and r < 1.6: r += 0.01
    print(f'{g["name"]}: tempo {r:.2f}' + (" ⚠ 超過 1.25 會聽起來太趕，請縮短台詞" if r > 1.25 else ""))
    for i, st, _ in lay(r):
        y = tempo(Y[i], r); s = int(st * SR); track[s:s + len(y)] += y[:len(track) - s]
        placed.append({"id": i, "group": g["name"], "orig": P[i]["t"], "new": P[i].get("sub", P[i]["t"]),
                       "vstart": round(st, 3), "vend": round(st + len(y) / SR, 3)})
        print(f'   {st:6.2f}-{st + len(y) / SR:6.2f}  {P[i]["t"]}')
raw = os.path.join(tmp, "raw.wav"); sf.write(raw, track, SR, subtype="FLOAT")
ln = f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11"
txt = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", ln + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(txt[txt.rindex("{"):txt.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                f"{ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
                "-ar", "48000", "-c:a", "pcm_s16le", os.path.join(a.out, "voice.wav")], check=True)
json.dump(placed, open(os.path.join(a.out, "placed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", os.path.join(a.out, "voice.wav"))
