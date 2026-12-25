#!/usr/bin/env python3
"""Maintainer tool: rebuild scripts_all.md from the current files (for AIs that cannot read the folder)."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
LANG = {".py": "python", ".toml": "toml", ".md": "markdown"}
files = [ROOT / f for f in ("pyproject.toml", "ipa_standard.toml", "config_example.toml", "taste.md", "evals/questions.toml", "templates/brief.md", "templates/handoff.md")]
files += sorted((ROOT / "references").glob("*.md")) + sorted((ROOT / "characters").glob("*/character.toml"))
files += sorted(p for p in (ROOT / "scripts").glob("*.py") if p.name not in (Path(__file__).name, "build_skill.py"))
out = ["# 所有腳本原始碼（給讀不到技能資料夾的 AI）", "", "把下列每段存成同名檔案（連同資料夾）。檢查表功能另外需要 `VERSION`。", ""]
for f in files:
    out += [f"## {f.relative_to(ROOT).as_posix()}", "", f"````{LANG[f.suffix]}", f.read_text(encoding="utf-8").rstrip(), "````", ""]
(ROOT / "scripts_all.md").write_text("\n".join(out), encoding="utf-8", newline="\n")
print(f"scripts_all.md：{len(files)} 個檔案")
