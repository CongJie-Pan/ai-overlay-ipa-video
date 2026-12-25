#!/usr/bin/env python3
"""負責人用：把技能打包成 ai-overlay-ipa-video.skill（含角色素材），發給組員上傳到 Claude 帳號。
用法: python scripts/build_skill.py 輸出資料夾
儲存庫是公開的，沒有放角色素材（圖、聲音、動作片段）；打包前要先把素材放回 characters/，缺檔會停下來。
素材可以從上一版 .skill 解壓縮取得（.skill 就是 zip）。
"""
import subprocess, sys, tomllib, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if len(sys.argv) != 2: sys.exit(__doc__)
need = []
for t in sorted((ROOT / "characters").glob("*/character.toml")):
    C = tomllib.load(open(t, "rb"))
    need += [t.parent / f for f in ["base.png"] + ([C["voice_ref"]] if C.get("voice_ref") else []) + [f"clips/{x['id']}.mp4" for x in C.get("acts", [])]]
gone = [str(p.relative_to(ROOT)) for p in need if not p.exists()]
if gone: sys.exit("缺少角色素材，沒有打包：\n  " + "\n  ".join(gone))
subprocess.run([sys.executable, str(ROOT / "scripts" / "build_scripts_all.py")], check=True)
git = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, check=True).stdout.decode("utf-8")
files = sorted({ROOT / f for f in git.split("\0") if f} | set(need))
out = Path(sys.argv[1]) / "ai-overlay-ipa-video.skill"; out.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        if f.is_file(): z.write(f, f"ai-overlay-ipa-video/{f.relative_to(ROOT).as_posix()}")
print(f"{out}（{len(files)} 個檔案，{out.stat().st_size / 1e6:.1f} MB，{(ROOT / 'VERSION').read_text(encoding='utf-8').strip()}）")
