#!/usr/bin/env python3
"""做法 F：角色站在教具後面。每個鏡頭疊三層：沒有真人的背景 → 角色 → 去背的教具，教具會自然擋在角色前面。
  找換鏡頭的格: compose_behind.py 原片.mp4 --cuts
  預覽:         compose_behind.py 原片.mp4 shots.json --preview 預覽.jpg      每個鏡頭的第一格、中間、最後一格
  輸出:         compose_behind.py 原片.mp4 shots.json out/shots.mp4           無聲、沒有字幕，長度和原片一樣

shots.json（照順序寫，格數從 0 開始；每個鏡頭從上一個 to 接著開始，to 這一格不含在內）：
{"shots": [
  {"to": 472, "bg": "遠景背景.png", "char": "out/overlay.mov", "scale": 1.38, "at": [478, 22], "fg": "遠景教具.png", "keep": [[1610, 0, 1920, 1080]]},
  {"to": 583, "bg": "近景背景.png", "char": "out/overlay.mov", "scale": 2.0, "at": [-101, -671], "fg": "近景教具.mov"},
  {"to": 1034}]}
- bg、fg：圖片（整個鏡頭不動），或和鏡頭一樣長的影片。fg 要有透明度：PNG，或 ProRes 4444、qtrle 的 mov。
- char：matte_clips.py 的輸出；預設和整支影片同一條時間軸，另外從某一格開始就寫 "from"。
- at：角色畫面左上角放在哪裡，可以是負的；scale：放大倍率。角色畫面的底部要超出畫面，才不會看到身體被切平。
- keep：直接用原片的範圍 [x0, y0, x1, y1]，給側邊標籤這類會動的圖示用；裡面不能有真人或角色的手。
- 沒有寫 char 的鏡頭（題目卡、教具照片）直接用原片。"""
import argparse, json, subprocess
import cv2, numpy as np
from common import need_ffmpeg


def probe(p):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets", "-of", "json", p], capture_output=True, text=True, check=True).stdout)["streams"][0]
    return s["width"], s["height"], s["r_frame_rate"], int(s["nb_read_packets"])


def frames(p, start=0, alpha=False):
    w, h, *_ = probe(p); c = 4 if alpha else 3; k = w * h * c
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-vf", f"select=gte(n\\,{start})", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgra" if alpha else "bgr24", "-"], stdout=subprocess.PIPE)
    try:
        while len(b := q.stdout.read(k)) == k: yield np.frombuffer(b, np.uint8).reshape(h, w, c)
    finally: q.kill(); q.stdout.close(); q.wait()


def layer(p, alpha, size):
    """圖片一直重複同一張，影片逐格讀。"""
    if not p.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        if (z := probe(p))[:2] != size: raise SystemExit(f"{p} 是 {z[:2]}，要和原片一樣是 {size}")
        yield from frames(p, 0, alpha); return
    f = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_UNCHANGED if alpha else cv2.IMREAD_COLOR)
    if f is None or f.shape[1::-1] != size or (alpha and f.shape[2] != 4): raise SystemExit(f"{p} 要是 {size}" + ("，而且有透明度" if alpha else ""))
    while True: yield f


def over(d, src, a):
    a = a[..., None].astype(np.uint16); return ((d * (255 - a) + src.astype(np.uint16) * a + 127) // 255).astype(np.uint8)


def place(f, s, W, H):
    k = s.get("scale", 1); x, y = s.get("at", [0, 0]); f = f.copy(); f[..., :3] = f[..., :3].astype(np.uint16) * f[..., 3:] // 255
    return cv2.warpAffine(f, np.float32([[k, 0, x], [0, k, y]]), (W, H), flags=cv2.INTER_AREA if k < .6 else cv2.INTER_CUBIC)


def cuts(p):
    old, hit = None, []
    for n, f in enumerate(frames(p)):
        g = cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA).astype(np.int16)
        if old is not None and np.abs(g - old).mean() > 12:
            if hit and n - hit[-1][1] == 1: hit[-1][1] = n
            else: hit.append([n, n])
        old = g
    for x, y in hit: print(f"第 {x} 格換鏡頭" if x == y else f"第 {x}–{y} 格連續變動（轉場動畫或快速移動）")
    print(f"共 {n + 1} 格。溶接、淡入不會列出來，要自己看；每個換鏡頭的前後各 2 格也要看圖確認。")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("shots", nargs="?"); ap.add_argument("out", nargs="?"); ap.add_argument("--cuts", action="store_true"); ap.add_argument("--preview"); ap.add_argument("--crf", default="14"); a = ap.parse_args(); need_ffmpeg()
    if a.cuts: return cuts(a.src)
    if not a.shots or not (a.out or a.preview): ap.error("要有 shots.json 和輸出檔（或 --preview）")
    W, H, fps, N = probe(a.src); S = json.load(open(a.shots, encoding="utf-8-sig"))["shots"]; b = 0
    for i, s in enumerate(S):
        s["a"] = b
        if s["to"] <= b: raise SystemExit(f"第 {i + 1} 個鏡頭的 to 要大於 {b}")
        if "char" in s and "bg" not in s: raise SystemExit(f"第 {i + 1} 個鏡頭有 char 就要有 bg，否則真人會留在畫面裡")
        b = s["to"]
    if b != N: raise SystemExit(f"最後一個 to 是 {b}，原片有 {N} 格，要一樣")
    enc = None if a.preview else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", fps, "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", a.crf, "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
    src = frames(a.src); shown = []
    for i, s in enumerate(S):
        n = s["to"] - s["a"]; want = {0, n // 2, n - 1}; R = {}
        if "char" in s:
            R = dict(bg=layer(s["bg"], False, (W, H)), char=frames(s["char"], s.get("from", s["a"]), True))
            if "fg" in s: R["fg"] = layer(s["fg"], True, (W, H))
        K = np.zeros((H, W), np.uint8)
        for x0, y0, x1, y1 in s.get("keep", []): K[y0:y1, x0:x1] = 255
        K = np.minimum(K, cv2.blur(K, (31, 31), borderType=cv2.BORDER_REPLICATE)) if K.any() else None
        for j in range(n):
            f = next(src); L = {k: next(v, None) for k, v in R.items()}
            for k, v in L.items():
                if v is None: raise SystemExit(f"第 {i + 1} 個鏡頭的 {k} 太短，只到第 {j} 格，這個鏡頭要 {n} 格")
            if enc is None and j not in want: continue
            d = f
            if L:
                c = place(L["char"], s, W, H); d = cv2.add((L["bg"].astype(np.uint16) * (255 - c[..., 3:]) // 255).astype(np.uint8), c[..., :3])
                if "fg" in L: d = over(d, L["fg"][..., :3], L["fg"][..., 3])
                if K is not None: d = over(d, f, K)
            if enc: enc.stdin.write(d.tobytes())
            else: t = cv2.resize(d, (640, round(640 * H / W)), interpolation=cv2.INTER_AREA); cv2.putText(t, str(s["a"] + j), (10, 28), 0, .9, (0, 0, 255), 2); shown.append(t)
        for v in R.values(): v.close()
    if enc:
        enc.stdin.close()
        if enc.wait(): raise SystemExit("ffmpeg 寫檔失敗")
        print(f"wrote {a.out}（{N} 格）")
    else:
        while len(shown) % 3: shown.append(np.zeros_like(shown[0]))
        cv2.imencode(".jpg", np.vstack([np.hstack(shown[k:k + 3]) for k in range(0, len(shown), 3)]))[1].tofile(a.preview); print("wrote", a.preview)


if __name__ == "__main__": main()
