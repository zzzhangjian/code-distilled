#!/usr/bin/env python3
"""结构自检：每个 skills/<name>/ 的 frontmatter、引用路径、体积红线、破折号，以及根目录文档里的路径与链接。

用法：python3 scripts/check_skills.py [--strict]
退出码：0 全部通过；1 有失败项（--strict 下警告也算失败）；2 找不到 skills/ 目录。
只依赖标准库。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
MAX_LINES = 160  # SKILL.md 体积红线
MAX_DESCRIPTION = 1024  # Agent Skills 规范对 description 的上限
DASHES = re.compile("[\u2014\u2013]")  # em dash / en dash
FENCE = re.compile(r"```.*?```", re.S)
INLINE_CODE = re.compile(r"`[^`\n]*`")
REF_PATH = re.compile(r"references/([A-Za-z0-9_.-]+\.md)")
REPO_PATH = re.compile(r"`((?:skills|scripts)/[A-Za-z0-9_./-]+/?)`")
MD_LINK = re.compile(r"\]\((\./[^)#\s]+)\)")


def prose(text: str) -> str:
    """去掉围栏代码块、行内代码与引用块，只留正文。"""
    text = INLINE_CODE.sub("", FENCE.sub("", text))
    return "\n".join(line for line in text.split("\n") if not line.lstrip().startswith(">"))


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """够用的 YAML frontmatter 解析：标量与 > / | 折叠块，不处理嵌套结构。"""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fm: dict[str, str] = {}
    lines = m.group(1).split("\n")
    i = 0
    while i < len(lines):
        km = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", lines[i])
        if not km:
            i += 1
            continue
        key, rest = km.group(1), km.group(2).strip()
        if rest in (">-", ">", "|", "|-", "|+"):
            block = []
            i += 1
            while i < len(lines) and (lines[i].startswith((" ", "\t")) or lines[i] == ""):
                block.append(lines[i].strip())
                i += 1
            fm[key] = " ".join(p for p in block if p)
            continue
        fm[key] = rest.strip("'\"")
        i += 1
    return fm


def dash_warning(path: Path) -> str | None:
    hits = len(DASHES.findall(prose(path.read_text(encoding="utf-8"))))
    return f"{path.relative_to(ROOT)}: 正文含 {hits} 个破折号（— / –）" if hits else None


def check_skill(skill_dir: Path) -> tuple[list[str], list[str]]:
    fails: list[str] = []
    warns: list[str] = []
    rel = skill_dir.relative_to(ROOT)
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"{rel}/: 缺少 SKILL.md"], []
    text = skill_md.read_text(encoding="utf-8")

    fm = parse_frontmatter(text)
    if fm is None:
        fails.append(f"{rel}/SKILL.md: 缺少或未闭合的 YAML frontmatter")
    else:
        if fm.get("name") != skill_dir.name:
            fails.append(f"{rel}/SKILL.md: frontmatter name={fm.get('name')!r} 与目录名 {skill_dir.name!r} 不一致")
        desc = fm.get("description", "")
        if not desc:
            fails.append(f"{rel}/SKILL.md: description 为空")
        elif len(desc) > MAX_DESCRIPTION:
            fails.append(f"{rel}/SKILL.md: description {len(desc)} 字，超过 {MAX_DESCRIPTION}")

    lines, size = len(text.splitlines()), len(text.encode("utf-8"))
    refs_dir = skill_dir / "references"
    ref_files = sorted(refs_dir.glob("*.md")) if refs_dir.is_dir() else []
    print(f"{rel}: SKILL.md {lines} 行 / {size} 字节，references {len(ref_files)} 份")
    if lines > MAX_LINES:
        fails.append(f"{rel}/SKILL.md: {lines} 行，超过红线 {MAX_LINES}")

    referenced = set(REF_PATH.findall(text))
    for name in sorted(referenced):
        if not (refs_dir / name).is_file():
            fails.append(f"{rel}/SKILL.md: 引用的 references/{name} 不存在")
    for name in sorted({p.name for p in ref_files} - referenced):
        warns.append(f"{rel}: references/{name} 存在但 SKILL.md 未引用")

    for path in [skill_md, *ref_files]:
        warning = dash_warning(path)
        if warning:
            warns.append(warning)
    return fails, warns


def check_docs() -> tuple[list[str], list[str]]:
    """根目录 Markdown 里用反引号标出的仓库路径与相对链接必须存在。"""
    fails: list[str] = []
    warns: list[str] = []
    for md in sorted(ROOT.glob("*.md")):
        text = md.read_text(encoding="utf-8")
        for path in REPO_PATH.findall(text):
            if not (ROOT / path).exists():
                fails.append(f"{md.name}: 引用的 {path} 不存在")
        for link in MD_LINK.findall(text):
            if not (ROOT / link).exists():
                fails.append(f"{md.name}: 链接 {link} 不存在")
        warning = dash_warning(md)
        if warning:
            warns.append(warning)
    return fails, warns


def main() -> int:
    strict = "--strict" in sys.argv[1:]
    if not SKILLS_DIR.is_dir():
        print("找不到 skills/ 目录", file=sys.stderr)
        return 2
    fails: list[str] = []
    warns: list[str] = []
    for skill_dir in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir()):
        f, w = check_skill(skill_dir)
        fails += f
        warns += w
    f, w = check_docs()
    fails += f
    warns += w
    for w in warns:
        print(f"WARN  {w}")
    for f in fails:
        print(f"FAIL  {f}")
    if fails or (strict and warns):
        print(f"\n未通过：{len(fails)} 失败，{len(warns)} 警告")
        return 1
    print(f"\n通过：{len(fails)} 失败，{len(warns)} 警告")
    return 0


if __name__ == "__main__":
    sys.exit(main())
