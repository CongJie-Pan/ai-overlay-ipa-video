#!/usr/bin/env bash
# 一鍵安裝（macOS / Linux）。在技能資料夾執行：bash setup_mac_linux.sh
set -e
cd "$(dirname "$0")"
command -v uv >/dev/null || { curl -LsSf https://astral.sh/uv/install.sh | sh; }
export PATH="$HOME/.local/bin:$PATH"
# 雲端環境可能擋住 astral.sh，改從 PyPI 安裝
command -v uv >/dev/null || python3 -m pip install --user uv || python3 -m pip install --user --break-system-packages uv
if ! command -v ffmpeg >/dev/null; then
  if command -v brew >/dev/null; then brew install ffmpeg; else
    SUDO=""; [ "$(id -u)" = 0 ] || SUDO=sudo
    $SUDO apt-get update || true
    $SUDO apt-get install -y ffmpeg fonts-noto-cjk
  fi
elif command -v apt-get >/dev/null && ! fc-list :lang=zh-tw 2>/dev/null | grep -q .; then
  SUDO=""; [ "$(id -u)" = 0 ] || SUDO=sudo
  $SUDO apt-get update || true
  $SUDO apt-get install -y fontconfig fonts-noto-cjk
fi
uv sync --frozen
uv run scripts/check_env.py
