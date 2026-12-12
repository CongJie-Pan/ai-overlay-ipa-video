#!/usr/bin/env python3
"""把原片教具畫面（平板、白板等）貼回 AI 生成的鏡頭，保留角色擋在前面的手。

AI 重畫整個畫面時，教具上的照片或文字可能被改掉（V008 小梅老師：門把在中間的門被畫成門把在旁邊）。
做法：對每個「教具畫面不變的時段」，用原片多格取中位數做出乾淨底圖（去掉主持人的手），
再貼到 AI 鏡頭同一位置；角色的手用膚色＋與 AI 底圖的差異偵測，留在前面。

用法：
  uv run scripts/paste_prop.py 鏡頭2_角色.mp4 鏡頭2_原片720.mp4 鏡頭2_教具貼回.mp4 \
      --box 815,350,1075,700 --phase 16:341:60:341 --swipe 16:8 --screen 43,39,211,45,189,275,34,274

  --box    教具（含外框）範圍 x0,y0,x1,y1，兩支影片的教具位置要差不多（先截圖比對）。
  --phase  輸出起格:終格:原片底圖起格:原片底圖終格。底圖時段內教具畫面要固定不變，
           手可以出現（取中位數會去掉），但不能一直擋住同一處。
           起格請用「原片」教具畫面切換的那一格，不要用 AI 版切換的時間。
  --fade   每段開頭淡入的格數（預設 12，約 0.5 秒）。設 1 就是直接切換。
  --swipe  照原片做「滑入換照片」：起格:格數，例 16:8 表示第 16 格起 8 格內，
           下一段的照片從右邊推進來（前一段照片用 AI 版該段開頭的畫面）。
  --screen 螢幕四角（box 內座標）x,y,x,y,x,y,x,y，--swipe 需要。

角色的手：膚色區塊而且「從教具外面伸進來」才算手（避免把 AI 畫出的米色牆、銅門把當成手），
並排除和 AI 版底圖（含左右平移後）一樣的像素。
兩支影片要同鏡頭、同長度、同為 24 fps。
"""
import argparse, cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("ai"); ap.add_argument("orig"); ap.add_argument("out")
ap.add_argument("--box", required=True)
ap.add_argument("--phase", action="append", required=True)
ap.add_argument("--fade", type=int, default=12)
ap.add_argument("--swipe"); ap.add_argument("--screen")
a = ap.parse_args()
x0, y0, x1, y1 = map(int, a.box.split(","))

def load(p):
    c = cv2.VideoCapture(p); F = []
    while True:
        ok, f = c.read()
        if not ok: break
        F.append(f)
    return F, c.get(cv2.CAP_PROP_FPS)

A, fps = load(a.ai); O, _ = load(a.orig)
n = min(len(A), len(O))

def plate(F, s, e):
    return np.median(np.stack([f[y0:y1, x0:x1] for f in F[s:e:3]]), 0).astype(np.uint8)

def hull(p):
    g = cv2.cvtColor(p, cv2.COLOR_BGR2GRAY); d = (g < 70).astype(np.uint8)
    k_, l, st, _ = cv2.connectedComponentsWithStats(d)
    if k_ < 2: return np.ones(g.shape, np.uint8)
    k = max(range(1, k_), key=lambda k: st[k][4])
    h = cv2.convexHull(cv2.findNonZero((l == k).astype(np.uint8)))
    m = np.zeros(g.shape, np.uint8); cv2.fillConvexPoly(m, h, 1); return m

out = [f.copy() for f in A[:n]]
PAD = 220
X0 = max(0, x0 - PAD); pl = x0 - X0
wide = lambda F, s, e: np.median(np.stack([f[y0:y1, X0:x1] for f in F[s:e:3]]), 0).astype(np.uint8)

def handmask(f, tab, aiplate):
    zw = f[y0:y1, X0:x1]; hsv = cv2.cvtColor(zw, cv2.COLOR_BGR2HSV)
    skin = ((hsv[..., 0] >= 4) & (hsv[..., 0] <= 22) & (hsv[..., 1] >= 35) & (hsv[..., 1] <= 170) & (hsv[..., 2] >= 150)).astype(np.uint8)
    best = None
    for dx in range(0, 200, 3):  # AI 版照片可能正在滑動
        sh = np.roll(aiplate, dx, axis=1)
        e = np.abs(zw[:, pl:].astype(int) - sh[:, pl:].astype(int)).mean()
        if best is None or e < best[0]: best = (e, dx)
    for sh in (aiplate, np.roll(aiplate, best[1], axis=1)):
        skin &= (np.abs(zw.astype(int) - sh.astype(int)).max(2) > 30).astype(np.uint8)
    skin = cv2.morphologyEx(skin, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    tw = np.zeros(skin.shape, np.uint8); tw[:, pl:] = tab
    k_, l, st, _ = cv2.connectedComponentsWithStats(skin); keep = np.zeros_like(skin)
    for q in range(1, k_):
        c = l == q
        if st[q][4] >= 80 and (c & (tw == 0)).sum() > 40: keep[c] = 1
    keep = cv2.dilate(keep[:, pl:], np.ones((5, 5), np.uint8), iterations=2)
    return cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.5)

phases = [tuple(map(int, ph.split(":"))) for ph in a.phase]
plates = [plate(O, ps, min(pe, n)) for _, _, ps, pe in phases]
sw = tuple(map(int, a.swipe.split(":"))) if a.swipe else None
scr = None
if a.screen:
    q = np.array(list(map(int, a.screen.split(","))), np.int32).reshape(4, 2)
    scr = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillConvexPoly(scr, q, 1)
for pi, (s, e, ps, pe) in enumerate(phases):
    e = min(e, n); po = plates[pi]
    s_ai = s if not sw else min(s, sw[0])
    pa = plate(A, max(s_ai, 0), e); paw = wide(A, max(s, 0), e)
    region = cv2.dilate(np.maximum(hull(po), hull(pa)), np.ones((5, 5), np.uint8), iterations=2)
    soft = cv2.GaussianBlur(region.astype(np.float32), (0, 0), 2)
    prev = None
    if sw and scr is not None:
        prev = np.median(np.stack([A[i][y0:y1, x0:x1] for i in range(max(0, sw[0] - 8), sw[0])]), 0).astype(np.uint8)
    for i in range(s, e):
        z = A[i][y0:y1, x0:x1]; tgt = po.copy()
        if prev is not None and sw[0] <= i < sw[0] + sw[1]:
            t = (i - sw[0]) / sw[1]; t = t * t * (3 - 2 * t)
            bx, by, bw, bh = cv2.boundingRect(scr); off = int(round(bw * t))
            sc = np.zeros((bh, bw, 3), np.uint8)
            if off < bw: sc[:, :bw - off] = prev[by:by + bh, bx + off:bx + bw]
            if off > 0: sc[:, bw - off:] = po[by:by + bh, bx:bx + off]
            m = scr[by:by + bh, bx:bx + bw][..., None]
            tgt[by:by + bh, bx:bx + bw] = np.where(m == 1, sc, tgt[by:by + bh, bx:bx + bw])
        hand = handmask(A[i], region, paw)
        ramp = 1.0 if sw else min(1.0, (i - s + 1) / max(1, a.fade))
        al = (soft * (1 - hand) * ramp)[..., None]
        out[i][y0:y1, x0:x1] = (z * (1 - al) + tgt * al).astype(np.uint8)

w = cv2.VideoWriter(a.out, cv2.VideoWriter_fourcc(*"mp4v"), fps or 24, (out[0].shape[1], out[0].shape[0]))
for f in out: w.write(f)
w.release()
print(f"wrote {a.out} ({n} frames); check the phase starts frame by frame")
