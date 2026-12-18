# Changelog

## v1.1.1 · 2026-12-19

- Review fixes (P1/P2). Install commands and the one-click bot prompt now point at `zzzhangjian/code-distilled` and install all three skills, so the bot SOUL's fourth duty is backed by what actually gets installed. The daily evolution prompt follows the protocol's write routing (companion skills included when installed) and runs `scripts/check_skills.py` instead of a manual structural check. Cross-skill hand-offs state their "if installed" precondition and a fallback; README no longer calls the companion skills fully independent and documents how to run the self-check.
- `slop-code-cleanup`: `vulture` no longer run with `--min-confidence 80` (it hid unused functions and classes), zero-reference `rg` templates gain `--hidden` so `.github/` and dotfiles are searched, "drop only the `export` keyword" removed (it breaks test imports), the T1 row no longer lists masking `??` defaults (moved to T3), and the lookup-table example uses a `Map` so prototype keys cannot leak.
- `code-review`: the priority list now maps 1:1 to the checklist's 11 sections (style is no longer a separate tier, it folds into P2); slop findings are tiered P0-P3 before merging, so P0/P1 stay individually reported; the test-strength probe no longer contradicts the read-only guardrail.
- Count fix: term sub-heading 28 to 27.

## v1.1.0 · 2026-12-19

- Added two standalone companion skills under `skills/`: `slop-code-cleanup` (risk-tiered T0-T3 AI slop cleanup with baseline metrics, per-batch verification and evidence-backed before/after reports) and `code-review` (PR review workflow: intent-first diff reading, P0-P3 severities, findings as defect/location/impact/evidence).
- Added `scripts/check_skills.py`, a structural self-check for all skills (frontmatter, reference paths, 160-line cap, stray dashes, doc links).
- Fixes: daily-evolution-prompt CHANGELOG path, SOUL headcount (now four duties), duplicated `coyote time` term (40 to 39), hardcoded SKILL.md line count and miscounted unslop rules (33 to 27) in README; evolution protocol and bot SOUL now cover the new skills.

## v1.0.0 · 2026-12-17

- Initial release of `poteto-distilled` (4 modes: Prompt Architect, X Voice & Unslop, Harness & Agent Management, Daily Incremental Evolution).
- Synthesized from `poteto.fyi` (39 X prompt tutorials, 8 X Articles, 10 talks/interviews), official `cursor/plugins/pstack` v0.15.51 (60 skills, 24 principles), `poteto/brainmaxxing`, `poteto/how`, `awesome-100x-prompts` (112 prompts), and 260 direct X posts/replies from `@poteto` (including 2026-12-06 to 2026-12-16 incremental techniques such as Speedpainting Max-Entropy prompting, Rageprompting + 28 game/UX craft terms, and the 7-layer deterministic engineering stack).
- Empirical X voice fingerprint derived from N=250 non-empty `@poteto` posts with English-to-Chinese voice transfer rules.
- Added Orca Bot setup blueprint (`bot/SOUL.md`, `bot/daily-evolution-prompt.md`, `bot/setup-prompt.md`).
