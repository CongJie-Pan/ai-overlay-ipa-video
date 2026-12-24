#!/usr/bin/env python3
"""做法 F：做「去背的教具」。教具的像素全部來自原片，這支只決定哪裡要留。
  取乾淨畫面: prop_layer.py --median 原片.mp4 10 60 教具原圖.png     把第 10–60 格取中位數。選整台教具都不動、手擋得最少的一段；真人還在圖裡，不能當背景
  放大看座標: prop_layer.py --grid 教具原圖.png 1080 540 1420 820 格線.png   左上、右下兩個角；格線每 50 像素一條
  做去背圖:   prop_layer.py 教具原圖.png parts.json 教具.png --check 檢查.jpg   檢查圖左紅底、右深色底，要放大看

parts.json（座標都用原片像素，沿著零件邊緣內側點；沒列到的地方都是透明；下面的數字只是示意，要自己量）：
{"poly": [[[1155, 729], [1240, 765], [1395, 850], [1145, 790]]],           實心零件：車架、桿子
 "line": [{"pts": [[1145, 616], [1407, 690]], "width": 11}],               細長零件：鏈條、鋼線
 "ring": [{"center": [1484, 917], "axes": [325, 325], "inner": [246, 256], "angle": 0}],   輪胎加輪圈；inner 省略就是實心圓
 "hole": [[[941, 650], [1003, 640], [1002, 688]]],                         挖空：零件上看得到背景的洞
 "white_key": [{"area": [[1300, 700], [1740, 700], [1740, 1080], [1300, 1080]], "below": 228}]}   背景是純白的區域：比 below 暗的都算教具，輻條、細線用這個；範圍裡不能有真人"""
import argparse, json, os, subprocess
import cv2, numpy as np
from common import need_ffmpeg


def read(p):
    f = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR) if os.path.isfile(p) and os.path.getsize(p) else None
    if f is None: raise SystemExit(f"讀不到圖片：{p}")
    return f


def write(p, f):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    if not p.lower().endswith((".png", ".jpg", ".jpeg")): raise SystemExit(f"輸出要是 png 或 jpg：{p}")
    cv2.imencode("." + p.rsplit(".", 1)[-1], f)[1].tofile(p)


KEYS = {"line": {"pts", "width"}, "ring": {"center", "axes", "inner", "angle"}, "white_key": {"area", "below"}}; NEED = {"line": {"pts", "width"}, "ring": {"center", "axes"}, "white_key": {"area"}}
def load(p):
    """讀 parts.json 並檢查格式，寫錯就用一行中文說清楚。"""
    if not os.path.isfile(p): raise SystemExit(f"找不到檔案：{p}")
    try: P = json.load(open(p, encoding="utf-8-sig"))      # utf-8-sig：Windows 存的檔案開頭可能有 BOM
    except ValueError as e: raise SystemExit(f"{p} 格式有錯（常見是多一個或少一個逗號、括號）：{e}")
    if not isinstance(P, dict): raise SystemExit("parts.json 最外層要是大括號 { }")
    if bad := set(P) - {"poly", "line", "ring", "hole", "white_key"}: raise SystemExit(f"parts.json 有不認得的欄位：{'、'.join(sorted(bad))}")
    pts = lambda q: isinstance(q, list) and len(q) > 1 and all(isinstance(v, list) and len(v) == 2 and all(isinstance(t, (int, float)) for t in v) for v in q)
    for k, L in P.items():
        for i, q in enumerate(L if isinstance(L, list) else [None], 1):
            at = f"parts.json 的 {k} 第 {i} 個"
            if k in KEYS:
                if not isinstance(q, dict): raise SystemExit(f"{at}要寫成大括號 {{ }}")
                if bad := set(q) - KEYS[k]: raise SystemExit(f"{at}有不認得的欄位：{'、'.join(sorted(bad))}")
                if miss := NEED[k] - set(q): raise SystemExit(f"{at}少了欄位：{'、'.join(sorted(miss))}")
            if k != "ring" and not pts(q if k in ("poly", "hole") else q["pts" if k == "line" else "area"]): raise SystemExit(f"{at}座標格式不對，要像 [[10, 20], [30, 40], [50, 60]]；poly 和 hole 外面還要再包一層括號")
    return P


def median(src, a, b, out):
    if not (a.isdigit() and b.isdigit()): raise SystemExit("開始和結束要填格數（整數，從 0 開始），不是秒數")
    if not os.path.isfile(src): raise SystemExit(f"找不到影片：{src}")
    a, b = int(a), int(b); need_ffmpeg()
    if b < a: raise SystemExit("結束的格數要大於開始的格數")
    v = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", src], capture_output=True, text=True, check=True).stdout)["streams"][0]
    w, h, step = v["width"], v["height"], max(1, (b - a + 1) // 25 + ((b - a + 1) % 25 > 0))      # 最多取 25 格，避免記憶體不夠
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"select=between(n\\,{a}\\,{b})*not(mod(n-{a}\\,{step}))", "-fps_mode", "passthrough", "-frames:v", str((b - a) // step + 1), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    F = np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)
    if not len(F): raise SystemExit("這個範圍沒有畫面，格數從 0 開始算")
    if len(F) < (b - a) // step + 1: print("注意：結束的格數超過片尾，只用到最後一格")
    write(out, np.concatenate([np.median(F[:, y:y + 90], 0) for y in range(0, h, 90)]).astype(np.uint8)); print(f"wrote {out}（{len(F)} 格的中位數）。先打開看細的零件還在不在，再描邊")


def grid(src, x0, y0, x1, y1, out):
    x0, y0, x1, y1 = map(int, (x0, y0, x1, y1)); p = read(src); H, W = p.shape[:2]
    if not (0 <= x0 < x1 <= W and 0 <= y0 < y1 <= H): raise SystemExit(f"座標要先左上、再右下，而且在畫面裡（{W}×{H}）")
    p = p[y0:y1, x0:x1]; k = max(2, min(5, 1500 // max(p.shape[:2])))
    p = cv2.resize(cv2.convertScaleAbs(p, alpha=1.4, beta=15), None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST)      # 調亮，深色零件的邊才看得清楚
    for x in range(-(-x0 // 50) * 50, x1, 50): cv2.line(p, ((x - x0) * k, 0), ((x - x0) * k, p.shape[0]), (0, 200, 0), 1); cv2.putText(p, str(x), ((x - x0) * k + 3, 14), 0, .5, (0, 0, 255), 1)
    for y in range(-(-y0 // 50) * 50, y1, 50): cv2.line(p, (0, (y - y0) * k), (p.shape[1], (y - y0) * k), (0, 200, 0), 1); cv2.putText(p, str(y), (3, (y - y0) * k - 3), 0, .5, (0, 0, 255), 1)
    write(out, p); print(f"wrote {out}（放大 {k} 倍）")


def mask(f, P):
    H, W = f.shape[:2]; new = lambda: np.zeros((H, W), np.uint8); fix = lambda q: [np.round(np.array(q, float) * 16).astype(np.int32)]; a = new()
    poly = lambda q: cv2.fillPoly(new(), fix(q), 255, cv2.LINE_AA, 4)
    for q in P.get("poly", []): a = np.maximum(a, poly(q))
    for q in P.get("line", []): a = np.maximum(a, cv2.polylines(new(), fix(q["pts"]), False, 255, int(q["width"]), cv2.LINE_AA, 4))
    for q in P.get("ring", []):
        el = lambda r: cv2.ellipse(new(), tuple(round(v * 16) for v in q["center"]), tuple(round(v * 16) for v in r), q.get("angle", 0), 0, 360, 255, -1, cv2.LINE_AA, 4)
        m = el(q["axes"]); a = np.maximum(a, np.minimum(m, 255 - el(q["inner"])) if "inner" in q else m)
    for q in P.get("hole", []): a = np.minimum(a, 255 - poly(q))
    for q in P.get("white_key", []):
        k = np.clip((q.get("below", 228) - f.min(-1).astype(np.int16)) * 7, 0, 255).astype(np.uint8); a = np.maximum(a, np.where(poly(q["area"]) > 0, k, 0).astype(np.uint8))
    return cv2.GaussianBlur(a, (3, 3), 0)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("img", nargs="?"); ap.add_argument("parts", nargs="?"); ap.add_argument("out", nargs="?"); ap.add_argument("--check")
    ap.add_argument("--median", nargs=4, metavar=("影片", "開始格", "結束格", "輸出")); ap.add_argument("--grid", nargs=6, metavar=("圖", "x0", "y0", "x1", "y1", "輸出")); a = ap.parse_args()
    if a.median: return median(*a.median)
    if a.grid: return grid(*a.grid)
    if not a.out: ap.error("要有 教具原圖.png、parts.json 和輸出檔")
    if not a.out.lower().endswith(".png"): raise SystemExit("去背的教具要存成 .png，jpg 沒有透明度")
    f = read(a.img); m = mask(f, load(a.parts))
    if not m.any(): raise SystemExit("沒有任何教具被留下來，檢查 parts.json 的座標")
    write(a.out, np.dstack([f, m])); print("wrote", a.out)
    if a.check:
        A = m[..., None] / 255; y, x = np.where(m > 0)
        s = np.s_[max(0, y.min() - 20):y.max() + 20, max(0, x.min() - 20):x.max() + 20]
        write(a.check, np.hstack([(np.array(c) * (1 - A) + f * A).astype(np.uint8)[s] for c in ((60, 60, 230), (44, 40, 40))])); print("wrote", a.check)


if __name__ == "__main__": main()
