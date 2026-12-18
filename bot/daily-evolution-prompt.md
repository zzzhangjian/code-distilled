执行「土豆姐 Skill 每日增量进化」巡检，严格遵守 `skills/poteto-distilled/references/evolution-protocol.md`：

1. **读取游标**：读取本 Bot 目录下的 `memory/poteto-evolution-state.json`（若不存在则按协议初始化，记录今天日期和当前已知游标）。
2. **三路增量采集（只抓新增，不重爬历史）**：
   - **X 一手动态**：优先通过已登录的浏览器（如 `ego-browser`）打开 `https://x.com/poteto` 与 `https://x.com/search?q=from%3Apoteto%20since%3A<上次日期>&src=typed_query&f=live`，抓取 `status_id > last_seen_x_id` 的新帖、新长文与高信号技术回复；遇到 `Show more` 折叠的高价值帖进入原帖链接抓完整全文。若当前环境无法打开 X，明确说明原因并继续后两路。
   - **上游 GitHub 仓库**：用 `gh api` 或 HTTP 检查 `cursor/plugins` 下 `pstack/plugin.json` 与 `pstack/` 最新提交，以及 `poteto/brainmaxxing`、`poteto/how`、`poteto/noodle` 是否有新提交。
   - **社区精选索引**：检查 `https://poteto.fyi/llms.txt` 是否有新增的访谈、演讲、长文或提示词条目。
3. **高信号过滤**：只保留真正改变提示词写法、X 表达风格、Skill 设计或 AI 工程决策的内容（新 Prompt 模板、新专业词汇、新技能/原则、重要观点更新）；丢弃日常寒暄、纯转发和重复观点。
4. **防膨胀更新 Skill**：
   - 将入选增量归档到 `memory/poteto-evolution-log.md`（按日期分组，附原帖 URL）。
   - 按 `skills/poteto-distilled/references/evolution-protocol.md` 第四节的归属表，精准合并或覆盖更新对应技能的 `references/*.md`（含已安装的配套技能 `skills/slop-code-cleanup/references/` 与 `skills/code-review/references/`；立场变化时原地替换旧条款，不盲目堆砌）。
   - 各技能的 `SKILL.md` 均保持在 160 行以内，仅在出现全新一级触发场景时修改。
   - 更新仓库根目录的 `CHANGELOG.md`（若有改动）与 `memory/poteto-evolution-state.json` 游标。
5. **结构自检与简报**：在仓库根目录运行 `python3 scripts/check_skills.py`（检查 YAML frontmatter、所有引用路径、160 行红线与破折号；脚本不在时退回人工逐项检查），再人工确认 `unslop` 红线中的 AI 装腔词无新增。若今日有实质进化，用简明中文汇报「新增信源 → 入选条目 → 修改了哪些文件与关键变化（附原帖链接）」；若无高信号更新，直接一句话汇报「今日巡检无高信号新增，游标已更新，Skill 保持精简」。
