"""Shared helpers: OS-aware fonts, ffmpeg filter path escaping, ffprobe duration."""
import os, sys, json, shutil, subprocess, platform
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

IS_WIN = platform.system() == "Windows"
IS_MAC = platform.system() == "Darwin"


def need_ffmpeg():
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"找不到 {tool}。請先安裝 ffmpeg（Windows: winget install Gyan.FFmpeg；macOS: brew install ffmpeg），再重開終端機。")


def default_font():
    if IS_WIN:
        return "Microsoft JhengHei"
    if IS_MAC:
        return "PingFang TC"
    return "Noto Sans CJK TC"


def default_fontsdir():
    if IS_WIN:
        return os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    if IS_MAC:
        return "/System/Library/Fonts"
    return "/usr/share/fonts"


def default_fontfile():
    """(粗體中文字型檔, 檔內編號)，給用 Pillow 畫字的腳本。"""
    import glob
    w = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    for f, i in [(os.path.join(w, "msjhbd.ttc"), 0), ("/System/Library/Fonts/STHeiti Medium.ttc", 0)]:
        if os.path.exists(f):
            return f, i
    for pat, i in [("NotoSansTC-Bold.*", 0), ("NotoSansCJKtc-Bold.*", 0), ("NotoSansCJK-Bold.ttc", 3), ("wqy-zenhei.ttc", 0)]:
        hit = [f for d in ("/usr/share/fonts", os.path.expanduser("~/.fonts"), os.path.expanduser("~/.local/share/fonts")) for f in glob.glob(f"{d}/**/{pat}", recursive=True)]
        if hit:
            return hit[0], i
    sys.exit("找不到中文粗體字型，請用 --font 指定字型檔")


def filter_path(p):
    """Quote a file path for use inside an ffmpeg filter option (handles D:\\, spaces, Chinese, quotes)."""
    s = str(Path(p).resolve()).replace("\\", "/")
    s = s.replace("'", r"'\''").replace(":", r"\:")
    return f"'{s}'"


def duration(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(video)],
                         capture_output=True, text=True, check=True).stdout
    return float(json.loads(out)["format"]["duration"])
