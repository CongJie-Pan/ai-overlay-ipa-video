# 給 AI 的入口

這個資料夾是「AI overlay IPA 影片」技能（邱老師國科會計畫）。
不論你是哪一個 AI，請先完整讀 `SKILL.md`，照其中「引導模式」帶領使用者，一次只給一個下一步：
- 剛下載：先檢查環境（`uv run scripts/check_env.py`）；沒有 uv 或有缺少，照 `README.md`「給 AI」第 3 步安裝，再從開場兩個問題開始。技能已經在這裡，不用再下載一次。
- 接續進度：有 `handoff.md` 就先讀它；做法 A、B 再用 `uv run scripts/run.py <config.toml> --status` 判斷進度。
