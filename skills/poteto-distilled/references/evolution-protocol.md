# 每日增量抓取与 Skill 进化协议（Evolution Protocol）

本协议把 Lauren Tan 自己在 `brainmaxxing`（`/reflect` + `/meditate`）与 `pstack`（`/no-prose`）里的抗膨胀纪律，直接用于「持续增量进化 `poteto-distilled` 技能本身」。

---

## 一、增量状态账本（`evolution-state.json`）

每次运行必须先读取状态文件（默认位于知识库 `state/evolution-state.json` 或 Bot 目录 `memory/poteto-evolution-state.json`），记录游标防止重复抓取：

```json
{
  "last_run_at": "2026-12-17T11:25:00+08:00",
  "last_seen_x_id": "2133112995723292804",
  "last_seen_x_datetime": "2026-12-16T08:12:24.000Z",
  "last_seen_pstack_version": "0.15.51",
  "last_seen_pstack_sha": "",
  "last_seen_poteto_fyi_count": 57,
  "evolution_runs": 1,
  "seen_x_ids": []
}
```

---

## 二、每日三路增量巡检（只抓增量，不重爬历史）

1. **X 一手增量（最高优先级）**
   - 访问 `https://x.com/poteto`（主时间线）及 `https://x.com/search?q=from%3Apoteto%20since%3A<上次日期>&src=typed_query&f=live`。
   - 仅收集 `status_id > last_seen_x_id` 且不在 `seen_x_ids` 的新帖、新长文与高信号技术回复。
   - 若某新帖带 `Show more` 折叠且内容涉及提示词、Skill、Agent 工程或观点长评，必须点进 canonical 链接抓取完整全文与本人续帖。
   - 若当前环境无法访问 X（未登录/无浏览器），明确记录「X 跳过及原因」，继续执行第 2、3 路，绝不编造新动态。
2. **上游 GitHub 仓库增量**
   - 检查 `cursor/plugins` 的 `pstack/plugin.json` 版本号与 `pstack/` 最近提交；仅当版本号或 `sha` 变化时拉取新增/修改的技能与原则。
   - 顺手扫描 `poteto/brainmaxxing`、`poteto/how`、`poteto/noodle`、`poteto/verification-skill-example` 是否有新提交。
3. **社区精选索引增量**
   - 检查 `https://poteto.fyi/llms.txt` 是否有新增的访谈/演讲纪要、长文或提示词条目。

---

## 三、高信号入库门槛（拒绝垃圾堆积）

只有满足以下至少一条，才允许进入 Skill 进化流程：
- **新提示词技法 / 原文模板**：可直接复用的新 Prompt 结构或纠偏句式。
- **新专业词汇**：能显著提升需求表达精度的新术语（附白话释义与用法）。
- **新技能 / 新原则 / 观点反转**：例如 `pstack` 新增或废弃某个技能，或 Lauren 推翻了过去某条做法（如对对抗式 review 的反思）。
- **新语言风格实证**：出现显著的新推文原型、高频新比喻或表达习惯变化。

**直接丢弃**：日常寒暄、纯转发无评论、与已有条目语义重复的复述、无一手出处验证的第三方传言。

---

## 四、防膨胀进化动作（Merge / Supersede，不盲目 Append）

1. **先归档原始增量**：把当天抓到的高信号新条目追加进本地知识库增量日志（按日期分组，保留原帖 URL 与时间戳）。
2. **精准写入对应文件**：
   - 新提示词/术语/踩坑 → 更新 `references/prompt-patterns.md`
   - 新 X 风格特征/范例 → 更新 `references/x-voice-playbook.md`
   - 新写作/去味规则 → 更新 `references/unslop-and-writing-rules.md`
   - 新 `pstack` 技能/Harness/管理法 → 更新 `references/harness-and-management.md`
   - 新 slop 模式 / 清理经验 → 若已安装 `slop-code-cleanup`，更新其 `references/`（`slop-catalog.md`、`inventory-toolbox.md`、`no-prose-rules-audit.md`）；未安装则只记入增量日志
   - 新评审经验 / 误判案例 → 若已安装 `code-review`，更新其 `references/review-checklist.md`；未安装则只记入增量日志
3. **覆盖而非堆积**：若 Lauren 改变了旧立场，**原地修订旧条款并标注日期**，不要把新旧两套矛盾规则并排留着。
4. **死守 `SKILL.md` 体积红线**：主文件 `SKILL.md` 严格控制在 **160 行以内**；除非出现全新一级触发场景或模式，否则不改 `SKILL.md`。
5. **记录变更日志**：每次真实改动 Skill 后，在 `CHANGELOG.md` 写 1–3 行日期摘要（含原帖链接）；并更新 `evolution-state.json` 游标。

---

## 五、进化后验证与汇报

- **结构自检**：在仓库根目录运行 `python3 scripts/check_skills.py`（YAML frontmatter、`references/*.md` 路径、160 行红线、破折号；脚本不在时退回人工逐项检查），再人工确认无新增 `unslop` 禁用词。
- **简明汇报**：
  - 若有实质进化：输出「今日新增信源数 → 入选高信号条数 → 修改了哪些文件与具体改动（附原帖链接）」。
  - 若无高信号增量：一句「今日巡检完成，无值得改动 Skill 的高信号新增，已更新游标」即可，绝不为了交差硬改文件。
