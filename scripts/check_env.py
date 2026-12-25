#!/usr/bin/env python3
"""Check that this computer can run the workflow. Run first:  uv run scripts/check_env.py"""
import sys, os, glob, shutil, subprocess, importlib
from common import IS_WIN, IS_MAC, default_font, default_fontsdir

ok = True
def item(good, msg, fix=""):
    global ok; ok &= good
    print(("[OK]   " if good else "[缺少] ") + msg + ("" if good or not fix else f"\n       → {fix}"))

item(sys.version_info >= (3, 11), f"Python {sys.version.split()[0]}", "需要 3.11 以上；uv 會自動處理：uv python install 3.12")
for mod, pkg in [("faster_whisper", "faster-whisper"), ("librosa", "librosa"), ("soundfile", "soundfile"), ("cv2", "opencv-python-headless"),
                 ("scipy", "scipy"), ("numpy", "numpy"), ("opencc", "opencc-python-reimplemented"), ("pyloudnorm", "pyloudnorm"), ("parselmouth", "praat-parselmouth"),
                 ("PIL", "pillow"), ("onnxruntime", "onnxruntime")]:
    try: importlib.import_module(mod); item(True, f"套件 {pkg}")
    except Exception: item(False, f"套件 {pkg}", "在技能資料夾執行 uv sync")

fix_ff = "Windows: winget install Gyan.FFmpeg ／ macOS: brew install ffmpeg ／ Linux: sudo apt install ffmpeg；裝完重開終端機"
has_ff = bool(shutil.which("ffmpeg")) and bool(shutil.which("ffprobe"))
item(has_ff, "ffmpeg / ffprobe", fix_ff)
if has_ff:
    flt = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    item(" subtitles " in flt, "ffmpeg 字幕濾鏡（libass）", "這個 ffmpeg 沒有 libass，請改裝完整版（Windows 用 Gyan.FFmpeg 的 full build）")
    enc = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    item("libx264" in enc and "qtrle" in enc, "ffmpeg 編碼器 libx264、qtrle", "請改裝完整版 ffmpeg")

font = default_font(); fd = default_fontsdir()
if IS_WIN:
    found = bool(glob.glob(os.path.join(fd, "msjh*.tt*")))
elif shutil.which("fc-list"):
    found = font.lower() in subprocess.run(["fc-list"], capture_output=True, text=True).stdout.lower()
else:
    found = os.path.isdir(fd)
item(found, f"字幕字型 {font}（{fd}）", "Linux／雲端：apt-get update 後裝 fonts-noto-cjk；其他系統安裝 Noto Sans CJK TC，或用 make_subs.py --font 指定已安裝的中文字型")
print("\n全部通過，可以開始。" if ok else "\n請先補齊上面標「缺少」的項目。")
sys.exit(0 if ok else 1)
