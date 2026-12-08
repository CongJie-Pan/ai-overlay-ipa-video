#!/usr/bin/env python3
"""Look up one Video_ID in the project video list (Google Sheet, read live; falls back to a local xlsx).
Usage: lookup_video.py V038 [--xlsx 來源與篩選.xlsx] [--json]
Prints title, URL, platform, length, IPA form, decision, and the shared link of the
subtitle-free background (column 去字幕背景) when the sheet has it.
"""
import sys, csv, io, json, argparse, tomllib, urllib.request
from pathlib import Path
import common  # utf-8 console on Windows

STD = tomllib.load(open(Path(__file__).resolve().parent.parent / "ipa_standard.toml", "rb"))["sources"]


def from_sheet():
    url = f'https://docs.google.com/spreadsheets/d/{STD["sheet_id"]}/export?format=csv&gid={STD["sheet_gid"]}'
    with urllib.request.urlopen(url, timeout=20) as r:
        if "text/csv" not in r.headers.get("Content-Type", ""):
            raise RuntimeError("試算表沒有開放「知道連結的任何人都可檢視」")
        return list(csv.DictReader(io.StringIO(r.read().decode("utf-8"))))


def from_xlsx(path):
    import openpyxl
    rows, header = [], None
    for row in openpyxl.load_workbook(path, data_only=True).active.iter_rows(values_only=True):
        if header is None and row and row[0] == "Video_ID": header = [str(c or "") for c in row]; continue
        if header and row and row[0]: rows.append({h: ("" if v is None else str(v)) for h, v in zip(header, row)})
    return rows


def lookup(vid, xlsx=None):
    src = "Google 試算表"
    try:
        rows = from_sheet()
    except Exception as e:
        if not xlsx: raise SystemExit(f"讀不到線上試算表（{e}）。可加 --xlsx 指定本機的 來源與篩選.xlsx。")
        rows, src = from_xlsx(xlsx), f"本機 {xlsx}"
    hit = [r for r in rows if r.get("Video_ID", "").strip().upper() == vid.upper()]
    return (hit[0] if hit else None), src


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("video_id"); ap.add_argument("--xlsx"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    row, src = lookup(a.video_id, a.xlsx)
    if not row: sys.exit(f"{src} 裡找不到 {a.video_id}")
    if a.json: print(json.dumps(row, ensure_ascii=False, indent=1)); sys.exit()
    print(f"來源：{src}")
    for k, v in row.items():
        if v: print(f"  {k}：{v}")
    bc = STD.get("background_column")
    if bc not in row: print(f"  （試算表還沒有「{bc}」欄）")
    elif not row[bc]: print(f"  {bc}：尚未產生 → 請找負責人去字幕")
