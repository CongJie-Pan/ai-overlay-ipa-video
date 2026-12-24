#!/usr/bin/env python3
"""Method B — talking clips from a video AI (e.g. Veo), mouth timing aligned to the final voice by DTW.
Each clip must say the SAME words as the final voice for its sentence group, and should start AND end
on the same character image (start frame = end frame), so clips join without the character changing.
Usage: veo_lipsync.py groups.json placed.json voice.wav OUT_DIR --dur 76.1 [--height 300] [--crop x0,x1,y0,y1]
groups.json: [{"clip": "path/c0.mp4", "ids": [1, 2]}, ...]  (ids = sentence ids that clip speaks)
Writes OUT_DIR/overlay.mov.
"""
import common  # utf-8 console on Windows
import os, glob, json, argparse, subprocess
import numpy as np, cv2, librosa
from scipy.ndimage import uniform_filter1d
ap = argparse.ArgumentParser(); ap.add_argument("groups"); ap.add_argument("placed"); ap.add_argument("voice"); ap.add_argument("out")
ap.add_argument("--dur", type=float, required=True); ap.add_argument("--height", type=int, default=300)
ap.add_argument("--crop", default="330,950,30,720")
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); FPS, FSR, HOP = 24, 16000, 160
X0, X1, Y0, Y1 = map(int, a.crop.split(","))
P = {s["id"]: s for s in json.load(open(a.placed, encoding="utf-8-sig"))}
G = json.load(open(a.groups, encoding="utf-8-sig"))
load = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(FSR), "-"], capture_output=True).stdout, np.float32).copy()
def feats(y):
    m = librosa.feature.mfcc(y=y, sr=FSR, n_mfcc=13, hop_length=HOP, n_fft=512)
    e = np.log(librosa.feature.rms(y=y, frame_length=512, hop_length=HOP) + 1e-4)
    f = np.vstack([m[1:], 2 * e]); return (f - f.mean(1, keepdims=True)) / (f.std(1, keepdims=True) + 1e-6)
voice = load(a.voice); clips = []
for g in G:
    y = load(g["clip"]); iv = librosa.effects.split(y, top_db=30, frame_length=1024, hop_length=HOP)
    vs, ve = iv[0][0] / FSR, iv[-1][1] / FSR; ts, te = P[g["ids"][0]]["vstart"], P[g["ids"][-1]]["vend"]
    _, wp = librosa.sequence.dtw(X=feats(voice[int(ts * FSR):int(te * FSR)]), Y=feats(y[int(vs * FSR):int(ve * FSR)]))
    wp = wp[::-1]; u = np.arange(0, te - ts, 1 / FPS)
    v = np.maximum.accumulate(uniform_filter1d(np.interp(u, wp[:, 0] * HOP / FSR, wp[:, 1] * HOP / FSR), 5))
    cap = cv2.VideoCapture(g["clip"]); fr = []
    while True:
        ok, im = cap.read()
        if not ok: break
        fr.append(im)
    clips.append(dict(fr=fr, n=len(fr), vs=vs, ve=ve, ts=ts, te=te, u=u, v=np.clip(v, 0, ve - vs) + vs))
    print(os.path.basename(g["clip"]), f"speech {vs:.2f}-{ve:.2f} -> {ts:.2f}-{te:.2f}")
N = int(a.dur * FPS); sched = [None] * N
for gi, c in enumerate(clips):
    for j, t in enumerate(c["u"]):
        k = int(round((c["ts"] + t) * FPS))
        if 0 <= k < N: sched[k] = (gi, c["v"][j])
def fill(n0, n1, prev, nxt):  # tail of prev clip (back to neutral pose), hold, head of next clip
    if n1 <= n0: return
    tail = clips[prev]["n"] / FPS - clips[prev]["ve"] if prev is not None else 0
    head = clips[nxt]["vs"] if nxt is not None else 0
    g = (n1 - n0) / FPS; k = min(1.0, g / (tail + head)) if tail + head > 0 else 1.0
    for n in range(n0, n1):
        t = (n - n0) / FPS
        if prev is not None and t < tail * k: sched[n] = (prev, clips[prev]["ve"] + t / k)
        elif nxt is not None and t >= g - head * k: sched[n] = (nxt, (t - (g - head * k)) / k)
        else: sched[n] = (nxt, 0.0) if nxt is not None else (prev, clips[prev]["n"] / FPS - .05)
B = [(int(round(c["ts"] * FPS)), int(round(c["te"] * FPS))) for c in clips]
fill(0, B[0][0], None, 0)
for i in range(len(clips) - 1): fill(B[i][1], B[i + 1][0], i, i + 1)
fill(B[-1][1], N, len(clips) - 1, None)
def key(im):
    al = 255 - cv2.inRange(cv2.cvtColor(im, cv2.COLOR_BGR2HSV), (35, 70, 70), (85, 255, 255))
    al = cv2.GaussianBlur(cv2.erode(al, np.ones((2, 2), np.uint8)), (3, 3), 0)
    b, g, r = cv2.split(im); return cv2.merge([b, np.minimum(g, np.maximum(b, r)), r, al])
get = lambda gi, t: clips[gi]["fr"][min(clips[gi]["n"] - 1, max(0, int(round(t * FPS))))]
W = int(round((X1 - X0) * a.height / (Y1 - Y0) / 2) * 2); fd = os.path.join(a.out, "fr"); os.makedirs(fd, exist_ok=True)
for f in glob.glob(os.path.join(fd, "*.png")): os.remove(f)
last, prev = -99, None
for n in range(N):
    gi, t = sched[n]; im = get(gi, t)
    if n and sched[n - 1][0] != gi: last, prev = n, sched[n - 1]
    if n - last < 6 and prev:  # 0.25 s cross-fade at clip switches
        w = (n - last + 1) / 7; im = cv2.addWeighted(get(prev[0], prev[1] + (n - last + 1) / FPS), 1 - w, im, w, 0)
    cv2.imwrite(os.path.join(fd, f"{n:05d}.png"), cv2.resize(key(im)[Y0:Y1, X0:X1], (W, a.height), interpolation=cv2.INTER_AREA))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(fd, "%05d.png"), "-c:v", "qtrle", "-pix_fmt", "argb", os.path.join(a.out, "overlay.mov")], check=True)
print("overlay.mov", W, a.height)
