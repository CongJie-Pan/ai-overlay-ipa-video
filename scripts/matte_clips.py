#!/usr/bin/env python3
"""做法 E：把綠幕說話片段去背，照順序接成一支透明的角色影片。
用法: matte_clips.py out/overlay.mov s1.mp4 s2.mp4+s2_t51.mp4 s3.mp4 …
  「s2.mp4+s2_t51.mp4」：用補拍的片段取代 s2 最後同長度的格數（teacher_clips_h3.py 會說要用哪一個）。
AI 生成的綠幕常會漂成別的顏色，甚至變成黑板，單純去綠會失敗，所以先用 RobustVideoMatting 認出人，再依每格的底色清邊緣。
模型（15 MB）第一次使用時從作者的 GitHub 下載到 ~/.cache/ai-overlay-ipa/。只用 CPU，15 秒的片段約 1 分鐘。"""
import argparse, os, subprocess, urllib.request
from collections import Counter
from pathlib import Path
import cv2, numpy as np, onnxruntime as ort
from common import need_ffmpeg
URL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"


def model():
    p = Path.home() / ".cache" / "ai-overlay-ipa" / "rvm_mobilenetv3_fp32.onnx"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True); t = p.with_suffix(".part"); urllib.request.urlretrieve(URL, t); t.replace(p)
    return ort.InferenceSession(str(p), providers=["CPUExecutionProvider"])


def read(p):
    v = cv2.VideoCapture(p); Q = []
    while (r := v.read())[0]: Q.append(r[1])
    if not Q: raise SystemExit(f"讀不到影片：{p}")
    return Q


def alphas(net, Q):
    r = [np.zeros([1, 1, 1, 1], np.float32)] * 4; ratio = np.array([.6], np.float32); A = []
    for f in [Q[0]] * 4 + Q:                       # 前 4 格重複，讓模型先穩定
        x = (f[..., ::-1].transpose(2, 0, 1)[None] / 255).astype(np.float32)
        _, p, *r = net.run(None, dict(src=x, r1i=r[0], r2i=r[1], r3i=r[2], r4i=r[3], downsample_ratio=ratio)); A.append(p[0, 0])
    return A[4:]


def clean(f, a):
    B = np.median(f[:f.shape[0] // 4, :f.shape[1] // 6].reshape(-1, 3), 0); sat = B.max() - B.min(); fi = f.astype(np.float32); d = np.abs(fi - B).max(2)
    out = a < .05; grn = fi[..., 1] - np.maximum(fi[..., 0], fi[..., 2]); flat = (d < 30)[out].mean() > .97
    mode = "綠底" if sat > 60 and ((grn > 60)[out].mean() > .97 or (flat and B[1] == B.max())) else "淺色底" if flat and B.max() > 150 else "花底"
    if mode == "花底": a = np.clip((a - .2) / .75, 0, 1)                    # 底色花掉或太暗：完全用 AI 去背
    elif mode == "綠底":
        near = cv2.dilate((a < .5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))) > 0
        t = np.clip((cv2.GaussianBlur(grn, (0, 0), .9) / max(sat, 1) - .12) / .73, 0, 1); k = 1 - t * t * (3 - 2 * t)
        zone = cv2.dilate((a > .3).astype(np.uint8), np.ones((25, 25), np.uint8)) > 0; a = np.where(near, np.where(zone, k, np.minimum(a, k)), a)
    else:                                                                  # 灰底、粉底和膚色、白襯衫太接近：只去掉與外面相連的底色
        m = ((d < 8) | (a < .1)).astype(np.uint8); _, lab = cv2.connectedComponents(m, connectivity=4)
        bg = np.isin(lab, np.unique(lab[(a < .1) & (m > 0)])) & (m > 0); a = np.minimum(a, np.clip((cv2.GaussianBlur(1 - bg.astype(np.float32), (0, 0), .8) - .35) / .5, 0, 1))
    a = np.clip((a - .06) / .88, 0, 1)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .35).astype(np.uint8))
    if n > 2: a = a * cv2.dilate((lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8), np.ones((5, 5), np.uint8))   # 只留最大的一塊（人）
    F = fi if mode == "花底" else np.clip((f - (1 - a[..., None]) * B) / np.maximum(a[..., None], .15), 0, 255)
    if mode == "綠底":                                                      # 邊緣去綠，深色衣服和頭髮的邊緣再去紫
        m2 = np.maximum(F[..., 0], F[..., 2]); F[..., 1] = np.minimum(F[..., 1], m2 + 6 * (m2 < 70))
        thin = cv2.dilate((a < .6).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; dark = thin & (m2 < 75)
        F = np.where(dark[..., None], np.minimum(F, (np.minimum(F.min(2), 40) + 14)[..., None]), F)
        lim = F[..., 0] + .62 * (F[..., 2] - F[..., 0]).clip(0); F[..., 1] = np.where(thin & (F[..., 2] > 130) & (F[..., 1] > lim), lim, F[..., 1])
    return np.dstack([F, a * 255]).round().astype(np.uint8), mode


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("clips", nargs="+"); ap.add_argument("--fps", type=int, default=24); a = ap.parse_args()
    need_ffmpeg(); net = model(); p = None; total = 0
    for spec in a.clips:
        c, *tail = spec.split("+"); Q = read(c)
        for t in tail: T = read(t); Q = Q[:-len(T)] + T
        h, w = Q[0].shape[:2]
        if p is None:
            size = (w, h); os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
            p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{w}x{h}", "-r", str(a.fps), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", a.out], stdin=subprocess.PIPE)
        if (w, h) != size: raise SystemExit(f"{c} 的尺寸和第一段不同")
        modes = Counter()
        for f, al in zip(Q, alphas(net, Q)): q, m = clean(f, al); modes[m] += 1; p.stdin.write(q.tobytes())
        print(f"{spec}: {total / a.fps:.2f}–{(total + len(Q)) / a.fps:.2f} 秒，{dict(modes)}", flush=True); total += len(Q)
    p.stdin.close()
    if p.wait(): raise SystemExit("ffmpeg 寫檔失敗")
    print("wrote", a.out)
