#!/usr/bin/env bash
# 一鍵安裝（macOS / Linux）。在技能資料夾執行：bash setup_mac_linux.sh
set -e
cd "$(dirname "$0")"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
if ! command -v ffmpeg >/dev/null; then
  if command -v brew >/dev/null; then brew install ffmpeg; else sudo apt-get install -y ffmpeg fonts-noto-cjk; fi
fi
uv sync --frozen
uv run scripts/check_env.py
