#!/usr/bin/env python3
"""Method A — one character image, mouth/blink/bob drawn from the voice volume.
Best for simple cartoon characters (dark eyes + small dark mouth on a light face), e.g. a Q-style robot.
Usage: puppet.py base_green.png voice.wav OUT_DIR --dur 76.1 [--height 215]
base_green.png: the character on a pure green background (1st frame of a Veo clip works).
Writes OUT_DIR/overlay.mov (transparent, 24 fps).
"""
import common  # utf-8 console on Windows
import os, glob, argparse, subprocess
import numpy as np, cv2, librosa
ap = argparse.ArgumentParser(); ap.add_argument("base"); ap.add_argument("voice"); ap.add_argument("out")
ap.add_argument("--dur", type=float, required=True); ap.add_argument("--height", type=int, default=215)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); FPS = 24
y, SR = librosa.load(a.voice, sr=48000); hop = SR // FPS
rms = librosa.feature.rms(y=y, frame_length=hop * 2, hop_length=hop)[0]
env = np.clip(rms / (np.percentile(rms[rms > 1e-3], 85) + 1e-6), 0, 1) ** 0.7
env = np.convolve(env, [0.25, 0.5, 0.25], mode="same")
talk = np.convolve((env > 0.15).astype(float), np.ones(12) / 12, mode="same")
im = cv2.imread(a.base)
alpha = 255 - cv2.inRange(cv2.cvtColor(im, cv2.COLOR_BGR2HSV), (35, 80, 80), (85, 255, 255))
dark = ((cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) < 70) & (alpha > 128)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(dark)
comps = sorted([(st[i][4], i) for i in range(1, n)], reverse=True)
feats = sorted([i for _, i in comps[1:4]], key=lambda i: st[i][1])   # largest = outline; next 3 = 2 eyes + mouth
eyes, mouth = sorted(feats[:2], key=lambda i: st[i][0]), feats[2]
mk = lambda i, g=9: cv2.dilate((lab == i).astype(np.uint8) * 255, np.ones((g, g), np.uint8))
no_mouth = cv2.inpaint(im, mk(mouth), 7, cv2.INPAINT_TELEA)
eye_mask = cv2.bitwise_or(mk(eyes[0]), mk(eyes[1]))
closed = cv2.inpaint(im, eye_mask, 7, cv2.INPAINT_TELEA); closed_nm = cv2.inpaint(no_mouth, eye_mask, 7, cv2.INPAINT_TELEA)
sx, sy, sw, sh, _ = st[mouth]; mcx, mcy = sx + sw // 2, sy + sh // 2
ys, xs = np.where(alpha > 128); x0, y0, x1, y1 = xs.min() - 30, ys.min() - 30, xs.max() + 30, ys.max() + 8
x0, y0 = max(0, x0), max(0, y0); W = int(round((x1 - x0) * a.height / (y1 - y0) / 2) * 2)
INK = (25, 25, 30); fd = os.path.join(a.out, "pf"); os.makedirs(fd, exist_ok=True)
for f in glob.glob(os.path.join(fd, "*.png")): os.remove(f)
for k in range(int(a.dur * FPS)):
    t = k / FPS; e = env[min(k, len(env) - 1)]; tk = talk[min(k, len(talk) - 1)]
    blink = (t % 3.7) < 0.12; op = e > 0.15
    b = (closed_nm if blink else no_mouth).copy() if op else (closed if blink else im).copy()
    if blink:
        for i in eyes:
            ex, ey, ew, eh, _ = st[i]; cv2.ellipse(b, (ex + ew // 2, ey + int(eh * .6)), (ew // 2 + 2, 6), 0, 0, 180, INK, 7, cv2.LINE_AA)
    if op:
        w, h = int(sw * (0.7 + 0.45 * e)), int(10 + 48 * e); c = (mcx, mcy + h // 3)
        cv2.ellipse(b, c, (w // 2, h // 2), 0, 0, 360, (40, 30, 70), -1, cv2.LINE_AA)
        if h > 14: cv2.ellipse(b, (c[0], c[1] + h // 4), (w // 3, h // 5), 0, 0, 360, (110, 110, 235), -1, cv2.LINE_AA)
        cv2.ellipse(b, c, (w // 2, h // 2), 0, 0, 360, INK, 4, cv2.LINE_AA)
    rgba = cv2.merge([*cv2.split(b), alpha])
    M = cv2.getRotationMatrix2D((float(mcx), float(y1)), 2.5 * tk * np.sin(t * 2 * np.pi * .45), 1.0)
    M[1, 2] -= 6 * e + 3 * tk * np.sin(t * 2 * np.pi * 1.6)
    rgba = cv2.warpAffine(rgba, M, (im.shape[1], im.shape[0]), borderValue=(0, 0, 0, 0))
    bb, g, r, al = cv2.split(rgba); g = np.minimum(g, np.maximum(bb, r))
    cv2.imwrite(os.path.join(fd, f"{k:05d}.png"), cv2.resize(cv2.merge([bb, g, r, al])[y0:y1, x0:x1], (W, a.height), interpolation=cv2.INTER_AREA))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(fd, "%05d.png"), "-c:v", "qtrle", "-pix_fmt", "argb", os.path.join(a.out, "overlay.mov")], check=True)
print("overlay.mov", W, a.height)
