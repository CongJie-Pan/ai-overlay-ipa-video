# 給 AI 的入口

這個資料夾是「AI overlay IPA 影片」技能（邱老師國科會計畫）。
不論你是哪一個 AI，請先完整讀 `SKILL.md`（很短），照它帶領使用者，一次只給一個下一步：
- 剛開始：從「第 0 步：開工檢查」做起，用 `uv run scripts/start.py` 找出缺什麼，逐項帶使用者補齊。沒有 uv 時，照 `references/setup.md` 安裝。技能已經在這裡，不用再下載一次。
- 接續進度：有 `handoff.md` 就先讀它，再用 `uv run scripts/run.py <config.toml> --status` 判斷進度。
- `references/` 只在需要那一步時才讀。
