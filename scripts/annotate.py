#!/usr/bin/env python3
"""在背景影片畫標記：圈出講到的部位、標名稱、轉動方向、動力傳遞順序。免費，不改原片內容。
先畫在背景上，之後才疊角色和字幕，標記就不會蓋到人和字。
  看座標: annotate.py 背景.mp4 --grid 21.5,30,42 格線.jpg          在這幾秒的畫面上畫座標格線，用來量位置
  預覽:   annotate.py 背景.mp4 notes.json --preview 預覽.jpg       每個標記中間取一格（--at 21.5,30 可指定秒數）
  輸出:   annotate.py 背景.mp4 notes.json out/bg_notes.mp4

notes.json（座標是背景影片的像素；t 是 [開始, 結束] 秒）：
{"colors": {"輪": "#1E96FF", "軸": "#FF7D00", "鏈條": "#FFC800"},
 "shots": {"後輪特寫": [63.2, 68.9]},
 "notes": [
  {"type": "ring",   "t": [21.35, 22.4], "at": [1300, 545, 197, 197], "color": "輪", "text": "前輪", "label": [1296, 914], "small": true},
  {"type": "ring",   "t": [84.8, 87.3], "keys": [[84.7, 890, 450, 268], [88.0, 1381, 482, 222]], "color": "輪", "text": "前輪"},
  {"type": "path",   "t": [65.2, 68.9], "shot": "後輪特寫", "ref": 65.0, "points": [[1718, -10], [1712, 500], [1480, 1090]], "color": "輪", "flow": true},
  {"type": "rotate", "t": [64.0, 65.3], "shot": "後輪特寫", "ref": 65.0, "at": [850, 440, 250, 275], "color": "軸"},
  {"type": "dot",    "t": [31.9, 33.7], "at": [1000, 420], "color": "軸", "text": "同一個軸心", "label": [1000, 800]},
  {"type": "arrow",  "t": [85.6, 88.0], "points": [[640, 800], [970, 800]], "color": "輪", "text": "前進", "label": [800, 868]},
  {"type": "steps",  "t": [70.4, 82.1], "at": [215, 72], "title": "動力傳遞", "items": [[70.6, "踏板", "輪"], [73.4, "前齒輪", "軸"]]},
  {"type": "inset",  "t": [82.6, 84.8], "from": 16, "crop": [465, 35, 1525, 785], "at": [1284, 30], "width": 594, "ring": [1300, 545, 197, 197], "color": "輪", "text": "前輪"}]}
- ring：at 是 [中心x, 中心y, 半徑x, 半徑y]；會動的東西改用 keys [[秒, x, y, 半徑], …]，中間自動補。
- path：points 可以是一條線，或好幾條線的清單；flow 會有白點沿線流動，方向照點的順序。
- shot＋ref：鏡頭會平移或縮放時用。shot 是這個鏡頭的起訖秒數（中間不能換鏡頭），座標照 ref 那一秒的畫面量，其他時間由程式追蹤。
- steps：講到哪一步就亮哪一步。inset：講到的部位不在畫面裡時，放另一個時間的小圖指出來。
顏色要有意義而且整支一致（V067：輪藍、軸橘、鏈條黃）。"""
import argparse, json, subprocess
import cv2, numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont
from common import need_ffmpeg, default_fontfile

DEF = {"藍": "#1E96FF", "橘": "#FF7D00", "黃": "#FFC800", "綠": "#22B14C", "紅": "#E63232", "灰": "#7D7D7D"}
KINDS = {"ring", "path", "rotate", "dot", "arrow", "steps", "inset"}


class Track:
    """用光流追蹤一個鏡頭的平移、縮放、旋轉。"""
    def __init__(s, video, fps, shots):
        s.fps, s.M = fps, {}
        for k, (a, b) in shots.items():
            v = cv2.VideoCapture(video); i0 = round(a * fps); v.set(cv2.CAP_PROP_POS_FRAMES, i0); M = np.eye(3); p = None; D = {}
            for i in range(i0, round(b * fps) + 1):
                ok, f = v.read()
                if not ok: break
                z = f.shape[1] / 960; g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (960, round(f.shape[0] / z)))
                if p is not None:
                    q = cv2.goodFeaturesToTrack(p, 600, .01, 8)
                    if q is not None and len(q) > 8:
                        r, st, _ = cv2.calcOpticalFlowPyrLK(p, g, q, None, winSize=(25, 25), maxLevel=4); o = st[:, 0] > 0
                        A, _ = cv2.estimateAffinePartial2D(q[o], r[o], method=cv2.RANSAC, ransacReprojThreshold=1) if o.sum() > 8 else (None, 0)
                        if A is not None: M = np.vstack([A, [0, 0, 1]]) @ M
                p = g; m = M.copy(); m[:2, 2] *= z; D[i] = m
            s.M[k] = D

    def move(s, n, t, P):
        P = np.array(P, float)
        if not n.get("shot"): return P
        D = s.M[n["shot"]]; at = lambda x: D[min(max(round(x * s.fps), min(D)), max(D))]
        return (np.c_[P, np.ones(len(P))] @ (at(t) @ np.linalg.inv(at(n["ref"]))).T)[:, :2]


class Pen:
    def __init__(s, W, H, colors, font):
        s.W, s.H, s.k = W, H, W / 1920; s.font = font; s.cache = {}; s.colors = {**DEF, **colors}

    def col(s, c):
        try: return ImageColor.getrgb(s.colors.get(c, c))[::-1]
        except ValueError: raise SystemExit(f"不認識的顏色「{c}」，請寫進 colors")

    def label(s, txt, c, size=52, pad=(22, 9)):
        key = (txt, c, size)
        if key not in s.cache:
            u = s.k; f = ImageFont.truetype(s.font[0], round(size * 2 * u), index=s.font[1]); b = f.getbbox(txt); w = round(b[2] - b[0] + (4 * pad[0] + 12) * u); h = round((size * 2.24 + 4 * pad[1] + 12) * u); e = round(8 * u)
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(255,) * 4); d.rounded_rectangle((e, e, w - 1 - e, h - 1 - e), h // 2 - e, fill=c[::-1] + (255,))
            light = .114 * c[0] + .587 * c[1] + .299 * c[2] > 175                 # 黃色這類亮底用黑字
            d.text((w / 2, h / 2), txt, font=f, anchor="mm", fill=(20, 20, 20, 255) if light else (255,) * 4); s.cache[key] = np.array(im.resize((w // 2, h // 2), Image.LANCZOS))
        return s.cache[key]

    def paste(s, g, im, cx, cy):
        h, w = im.shape[:2]; x, y = round(cx - w / 2), round(cy - h / 2); H, W = g.shape[:2]; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
        if x1 <= x0 or y1 <= y0: return
        p = im[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32); a = p[..., 3:] / 255; g[y0:y1, x0:x1] = (g[y0:y1, x0:x1] * (1 - a) + p[..., 2::-1] * a).astype(np.uint8)

    def line(s, g, p, c, th):
        q = np.round(np.array(p) * 16).astype(np.int32).reshape(-1, 1, 2)
        for cc, w in (((255,) * 3, th + 7), (c, th)): cv2.polylines(g, [q], False, cc, max(1, round(w * s.k)), cv2.LINE_AA, 4)

    def arrow(s, g, p, c, th, head):
        head *= s.k; s.line(g, p, c, th); e = p[-1]; v = e - p[-4]; v = v / max(np.hypot(*v), 1e-6); n = np.array([-v[1], v[0]])
        q = np.round(np.array([e + v * head, e + n * head * .72, e - n * head * .72]) * 16).astype(np.int32); cv2.polylines(g, [q], True, (255,) * 3, max(1, round(8 * s.k)), cv2.LINE_AA, 4); cv2.fillPoly(g, [q], c, cv2.LINE_AA, 4)

    def dot(s, g, x, y, r, c): cv2.circle(g, (round(x), round(y)), max(1, round(r * s.k)), c, -1, cv2.LINE_AA)


def along(p):
    p = np.array(p, float); return p, np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]


def cut(p, k):                                       # 只畫前 k 成，做出「畫出來」的動畫
    p, d = along(p); x = np.linspace(0, d[-1] * k, max(4, int(60 * k))); return np.c_[np.interp(x, d, p[:, 0]), np.interp(x, d, p[:, 1])]


def smooth(p):                                       # 把量到的幾個點連成順的曲線
    p = np.array(p, float)
    if len(p) < 3: return p
    P = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for u in np.linspace(0, 1, 12, endpoint=False): o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o + [P[-2]])


def ellipse(cx, cy, rx, ry, a0, a1, n=90):
    a = np.radians(np.linspace(a0, a1, n)); return np.c_[cx + rx * np.cos(a), cy + ry * np.sin(a)]


def check(C):
    for i, n in enumerate(C["notes"], 1):
        w = f"第 {i} 個標記（{n.get('text') or n.get('type')}）"; need = {"ring": ["color"], "path": ["points", "color"], "rotate": ["at", "color"], "dot": ["at", "color"], "arrow": ["points", "color"], "steps": ["at", "items"], "inset": ["from", "crop", "at", "width", "color"]}
        if n.get("type") not in KINDS: raise SystemExit(f"{w}：type 要是 {'、'.join(sorted(KINDS))}")
        miss = [k for k in ["t", *need[n["type"]]] if k not in n] + ([] if n["type"] != "ring" or "at" in n or "keys" in n else ["at 或 keys"])
        if n["type"] in ("path", "rotate", "arrow", "dot") and n.get("text") and "label" not in n: miss.append("label")
        if n.get("shot") and "ref" not in n: miss.append("ref")
        if miss: raise SystemExit(f"{w} 缺少：{'、'.join(miss)}")
        if n["t"][1] <= n["t"][0]: raise SystemExit(f"{w} 的結束時間早於開始")
        if n.get("shot"):
            if n["shot"] not in C.get("shots", {}): raise SystemExit(f"{w}：shots 裡沒有「{n['shot']}」")
            a, b = C["shots"][n["shot"]]
            if not (a <= n["t"][0] and n["t"][1] <= b and a <= n["ref"] <= b): raise SystemExit(f"{w} 的時間超出鏡頭「{n['shot']}」的範圍 {a}–{b}")


class Notes:
    def __init__(s, video, C, W, H, fps, font):
        check(C); s.C, s.video, s.fps = C, video, fps; s.pen = Pen(W, H, C.get("colors", {}), font); used = {n["shot"] for n in C["notes"] if n.get("shot")}
        s.tr = Track(video, fps, {k: v for k, v in C.get("shots", {}).items() if k in used}); s.small = {}

    def draw(s, f, t):
        for i, n in enumerate(s.C["notes"]):
            a, b = n["t"]
            if not a <= t < b: continue
            k = 1 - (1 - min(1, (t - a) / .35)) ** 2; al = max(0, min(1, (t - a) / .12 + .2, (b - t) / .2)); g = f.copy(); lp = getattr(s, n["type"])(g, n, t, k, i)
            if n.get("text") and n["type"] != "inset":
                if "label" in n: lp = s.tr.move(n, t, [n["label"]])[0]
                s.pen.paste(g, s.pen.label(n["text"], s.pen.col(n["color"]), *((40, (18, 3)) if n.get("small") else (52, (22, 9)))), *lp)
            cv2.addWeighted(g, al, f, 1 - al, 0, f)
        return f

    def ring(s, g, n, t, k, i):
        if "keys" in n: K = np.array(n["keys"], float); cx, cy, rx = (np.interp(t, K[:, 0], K[:, j]) for j in (1, 2, 3)); ry = rx
        else: cx, cy = s.tr.move(n, t, [n["at"][:2]])[0]; rx, ry = n["at"][2:]
        s.pen.line(g, ellipse(cx, cy, rx, ry, -90, -90 + 360 * k), s.pen.col(n["color"]), 9 if rx > 80 * s.pen.k else 7); return cx, cy - ry - 55 * s.pen.k

    def rotate(s, g, n, t, k, i):
        (cx, cy), = s.tr.move(n, t, [n["at"][:2]]); b = -150 + (t - n["t"][0]) * 110 * (-1 if n.get("ccw") else 1); d = -110 if n.get("ccw") else 110
        for o in (0, 180): s.pen.arrow(g, ellipse(cx, cy, *n["at"][2:], b + o, b + o + d * max(k, .1), 40), s.pen.col(n["color"]), 11, 36)

    def path(s, g, n, t, k, i):
        P = n["points"]; P = P if isinstance(P[0][0], (list, tuple)) else [P]
        for p in P:
            q = s.tr.move(n, t, smooth(p)); s.pen.line(g, cut(q, max(k, .05)), s.pen.col(n["color"]), n.get("width", 14 if n.get("flow") else 12))
            if n.get("flow") and k >= 1:
                q, d = along(q); sp = 90 * s.pen.k
                for x in np.arange((t * 2.9 * sp) % sp, d[-1], sp): s.pen.dot(g, np.interp(x, d, q[:, 0]), np.interp(x, d, q[:, 1]), 6, (255,) * 3)

    def dot(s, g, n, t, k, i):
        c = s.pen.col(n["color"]); p = s.tr.move(n, t, [n["at"]] + ([n["label"]] if "label" in n else [])); r = 26 + 6 * np.sin(t * 7)
        if len(p) > 1: s.pen.line(g, cut(p, max(k, .05)), c, 6)
        s.pen.dot(g, *p[0], r + 5, (255,) * 3); s.pen.dot(g, *p[0], r, c); return p[0][0], p[0][1] - 80 * s.pen.k

    def arrow(s, g, n, t, k, i): s.pen.arrow(g, cut(s.tr.move(n, t, smooth(n["points"])), max(k, .1)), s.pen.col(n["color"]), 18, 52)

    def steps(s, g, n, t, k, i):
        x, y = n["at"]; u = s.pen.k
        if n.get("title"): im = s.pen.label(n["title"], (60, 60, 60), 50); s.pen.paste(g, im, x + im.shape[1] / 2, y); x += im.shape[1] + 34 * u
        for j, (ts, txt, c) in enumerate(n["items"]):
            c = s.pen.col(c if t >= ts else "灰")
            if j: s.pen.arrow(g, np.linspace((x, y), (x + 34 * u, y), 8), c, 9, 24); x += 78 * u
            im = s.pen.label(txt, c, 46); s.pen.paste(g, im, x + im.shape[1] / 2, y); x += im.shape[1] + 18 * u

    def inset(s, g, n, t, k, i):
        if i not in s.small:
            v = cv2.VideoCapture(s.video); v.set(cv2.CAP_PROP_POS_FRAMES, round(n["from"] * s.fps)); ok, f = v.read()
            if not ok: raise SystemExit(f"小圖讀不到第 {n['from']} 秒")
            c = s.pen.col(n["color"]); x0, y0, x1, y1 = n["crop"]; e = round(6 * s.pen.k)
            if "ring" in n: s.pen.line(f, ellipse(*n["ring"], -90, 270), c, 14)
            z = n["width"] / (x1 - x0); im = cv2.copyMakeBorder(cv2.resize(f[y0:y1, x0:x1], (n["width"], round((y1 - y0) * z)), interpolation=cv2.INTER_AREA), e, e, e, e, cv2.BORDER_CONSTANT, value=c)
            if n.get("text"):
                q = (n["ring"][0] - x0) * z if "ring" in n else im.shape[1] / 2; s.pen.paste(im, s.pen.label(n["text"], c, 42), q, (n["ring"][1] - y0) * z if "ring" in n else 40)
            s.small[i] = im
        im = s.small[i]; x, y = n["at"]; q = g[y:y + im.shape[0], x:x + im.shape[1]]; q[:] = im[:q.shape[0], :q.shape[1]]


def sheet(T, out):
    cols = min(3, len(T)); T = [cv2.resize(x, (960, round(960 * x.shape[0] / x.shape[1])), interpolation=cv2.INTER_AREA) for x in T]
    while len(T) % cols: T.append(T[0] * 0)
    ok, b = cv2.imencode(".jpg", np.vstack([np.hstack(T[i:i + cols]) for i in range(0, len(T), cols)])); b.tofile(out); print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("notes", nargs="?"); ap.add_argument("out", nargs="?"); ap.add_argument("--grid", nargs=2, metavar=("秒,秒", "輸出.jpg")); ap.add_argument("--preview"); ap.add_argument("--at"); ap.add_argument("--font")
    a = ap.parse_args(); v = cv2.VideoCapture(a.video); fps = v.get(cv2.CAP_PROP_FPS); W, H = int(v.get(3)), int(v.get(4))
    if not W: raise SystemExit(f"讀不到影片：{a.video}")
    def frame(t):
        v.set(cv2.CAP_PROP_POS_FRAMES, round(t * fps)); ok, f = v.read()
        if not ok: raise SystemExit(f"影片沒有第 {t} 秒")
        return f
    def stamp(f, t): cv2.putText(f, f"{t:g}s", (20, H - 20), 0, W / 1000, (255, 0, 255), max(2, W // 480)); return f
    if a.grid:
        T = []
        for t in map(float, a.grid[0].split(",")):
            f = stamp(frame(t), t)
            for x in range(0, W, 100): cv2.line(f, (x, 0), (x, H), (0, 255, 255) if x % 500 == 0 else (200, 200, 200), 2 if x % 500 == 0 else 1); cv2.putText(f, str(x), (x + 4, 24), 0, .7, (0, 0, 255), 2)
            for y in range(0, H, 100): cv2.line(f, (0, y), (W, y), (0, 255, 255) if y % 500 == 0 else (200, 200, 200), 2 if y % 500 == 0 else 1); cv2.putText(f, str(y), (4, y + 24), 0, .7, (0, 0, 255), 2)
            T.append(f)
        sheet(T, a.grid[1])
    elif not a.notes or not (a.preview or a.out): ap.error("要有 notes.json，加上 --preview 或輸出檔名")
    else:
        C = json.load(open(a.notes, encoding="utf-8-sig")); N = Notes(a.video, C, W, H, fps, (a.font, 0) if a.font else default_fontfile())
        if a.preview:
            T = sorted({round((n["t"][0] + n["t"][1]) / 2, 2) for n in C["notes"]}) if not a.at else [float(x) for x in a.at.split(",")]
            sheet([stamp(N.draw(frame(t), t), t) for t in T], a.preview)
        else:
            need_ffmpeg(); v = cv2.VideoCapture(a.video); i = 0
            p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
            while (r := v.read())[0]: p.stdin.write(N.draw(r[1], i / fps).tobytes()); i += 1
            p.stdin.close()
            if p.wait(): raise SystemExit("ffmpeg 寫檔失敗")
            print("wrote", a.out, i, "格")
