# 一鍵安裝（Windows）。在技能資料夾按右鍵「在終端機中開啟」，執行：
#   powershell -ExecutionPolicy Bypass -File setup_windows.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "安裝 uv ..."; winget install --id astral-sh.uv -e --accept-source-agreements --accept-package-agreements
}
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Host "安裝 ffmpeg（完整版，含字幕功能）..."; winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements
}
$env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) { Write-Host "uv 已安裝，但這個視窗還找不到它。請重開終端機，再執行一次本檔。"; exit 1 }
uv sync --frozen
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
uv run scripts/check_env.py
$code = $LASTEXITCODE
if ($code -ne 0) { Write-Host "`n若上面有「缺少」，請關掉這個視窗、重開終端機，再執行一次本檔。" }
exit $code
