# 盘点工具箱与「未引用」复核方法（slop-code-cleanup 参考）

原则：能用工具找出来的不靠通读；工具报出来的不直接信，先过第三、四节的复核再定级。

## 一、体量指标（基线与交付对照表用）

| 指标 | 有专用工具时 | 零依赖兜底 |
|---|---|---|
| 文件数 / 代码行数 | `cloc . --exclude-dir=node_modules,dist` 或 `tokei` | `git ls-files -z -- '*.ts' '*.tsx' \| xargs -0 cat \| wc -l` |
| 注释行数 | 同上（cloc 的 comment 列） | `git ls-files -z -- '*.ts' \| xargs -0 grep -hE '^\s*(//\|/\*\|\*)' \| wc -l` |
| 规则文件字节 | `wc -c AGENTS.md CLAUDE.md .cursorrules 2>/dev/null` | 同左 |
| 测试数量 | 测试运行器汇总行（如 `132 passed`） | 同左 |
| lint 警告数 | `eslint . -f json \| jq '[.[].messages \| length] \| add'` | 读汇总行 |
| 构建产物体积 | 构建后 `du -sh dist` | 同左 |
| 最后修改时间 | `git log -1 --format=%cs -- <path>` | 同左 |

只记能从命令输出直接复制的数字，不估算。

交付报告按这个模板写，没有的项写「无」，不要省略：

```text
清理范围：<路径 / 文件>（review 模式 / 已落盘）    验证回路：<build / typecheck / lint / test 命令>
基线 → 结果：文件数 a→b · 代码行数 a→b · 注释行数 a→b · lint 警告 a→b · 测试数 a→a · 规则文件字节 a→b · 构建产物 a→b

已删除（T0）：N 处，按类别计数，附引用搜索为 0 的证据
已简化（T1）：N 处，附类型检查 / 测试输出摘要
已重构（T2）：N 处，附调用方迁移说明
待拍板（T3）：逐条「对象 · 为什么像死代码 · 怎么确认 · 建议动作」
已固化：新增的 lint / codemod 规则及对应案例
有意保留：看起来像 slop 但有理由保留的项，一句话说明
```

## 二、按语言选工具

| 语言 | 未用导出 / 文件 / 依赖 | 死代码与不可达 | 冗余写法 lint | 重复块 |
|---|---|---|---|---|
| JS / TS | `npx knip`（exports、files、dependencies、types 一次出）；`npx ts-prune` 只看导出 | 覆盖率报告里 0% 的文件（`c8` / istanbul） | `eslint` 的 `no-unused-vars`、`no-dead-store`、`@typescript-eslint/no-unused-vars`、`@typescript-eslint/no-unnecessary-condition`（恒真条件直接对应 T1） | `npx jscpd --min-lines 8 --min-tokens 60` |
| Python | `vulture .`（未用函数 / 类 / 方法 / 变量的置信度只有 60%，加 `--min-confidence 80` 会把它们整类滤掉；降噪用 `--ignore-names` 或 whitelist）；依赖用 `deptry` | `coverage report --show-missing` 里 0% 的文件 | `ruff check --select F401,F841,F811,ERA,ARG`（ERA 抓注释掉的代码，ARG 抓没用的参数） | `pylint --disable=all --enable=duplicate-code`；`jscpd` |
| Go | `go mod tidy` 后看 diff 判依赖；`deadcode -test ./...` 找不可达函数 | `deadcode`、`go vet` | `staticcheck`（`U1000` 未用代码） | `dupl` |
| Rust | `cargo machete` 查未用依赖（`cargo udeps` 需 nightly） | `cargo build` 自带 `dead_code` / `unused_imports` 警告 | `cargo clippy` | `jscpd` |
| Java / Kotlin | IDE 的「Unused declaration」检查；依赖用 Gradle `dependency-analysis` 插件 | 同左 + `./gradlew lint` | `detekt` / `ktlint` 的 `UnusedPrivateMember`、ErrorProne | PMD CPD |

工具没装时用 `npx <tool>` / `uvx <tool>` 临时跑，不往项目里加依赖。工具跑不起来就在报告里写「手工盘点」，并说明替代方法。

## 三、证明「零引用」的搜索模板

搜不到不等于没有。对每个候选符号至少跑这几类搜索（`rg` 为例：加 `--hidden` 才会搜 `.github/`、`.husky/` 和点文件，用 `--glob '!.git'` 排除 `.git`，同时排除 `node_modules`、`dist`、`vendor` 和生成目录）：

1. **代码引用**：`rg -n '\bNAME\b' --hidden --glob '!.git' --glob '!node_modules' --glob '!dist'`，逐处看是定义、调用还是只是字符串。
2. **字符串与配置引用**：`rg -n --hidden --glob '!.git' "['\"]NAME['\"]"`，覆盖路由表、依赖注入容器、`getattr(obj, "name")`、动态 `import(name)`、反射 `Class.forName`、命令行注册表。
3. **非代码文件**：`rg -n --hidden --glob '!.git' 'NAME' --glob '*.{yml,yaml,toml,json,xml,ini,env,md,html}'`，覆盖 CI、IaC、模板和文档（文档里的用法示例算不算引用，由用户定）。
4. **接口隐式实现**（Go / TS 结构类型）：方法名搜不到调用，但可能满足某个 interface。把接口方法列出来比对：`rg -n 'interface \{' -A 20 <dir>`。拿不准就降到 T3。
5. **入口与注册表**：`main`、`init`、`TestXxx`、`__main__`、`[project.scripts]`、`setup.py` 的 `entry_points`、`package.json` 的 `bin` / `exports` / lifecycle scripts。出现在这些地方的名字一律 T3。

## 四、工具会撒谎的地方（误报热点）

| 场景 | 为什么工具报未用 | 处理 |
|---|---|---|
| 框架约定文件：Next.js `page.tsx` / `route.ts` / `layout.tsx` 的具名导出，Nuxt、SvelteKit、Remix 同理 | 框架按文件名和导出名反射调用 | 视为已引用，不删 |
| 装饰器驱动的代码：NestJS 的 `@Injectable` / `@Controller`、Angular、Spring Bean、pytest `@fixture` | 注册即使用 | 视为已引用 |
| Django / Rails 的 `admin.py`、`apps.py`、`signals.py`、callbacks | 运行时自动加载 | 视为已引用 |
| 库的公共导出 | 外部消费者不可见 | 一律 T3，除非 `package.json` 标了 `private: true` |
| 插件 / 钩子 / 事件监听 | 通过字符串或注册表挂载 | 搜注册表 |
| `@types/*`、`eslint-config-*`、PostCSS / Tailwind 插件、`husky`、`lint-staged`、babel 插件 | 按名字被配置文件引用 | 删依赖前先搜配置 |
| 仅被测试使用的导出 | 工具把测试当独立入口 | 测试只读：函数和它的测试一起列 T3，由用户决定；别只删 `export` 关键字，测试里的 import 会直接报错 |
| 副作用导入 `import './polyfill'` | 看起来没人用 | 查模块顶层副作用 |

## 五、依赖清理

1. 先用工具出清单，再逐条搜配置与隐式引用（见第四节）。
2. 删除后必须跑：安装（锁文件由包管理器更新）、build、test、lint，四项都过才算。
3. 一个依赖一批提交，方便 `git revert`。
4. 「用 stdlib 函数替换依赖」属于加法，不在清理范围；只列进 T3 建议。

## 六、大仓库策略

- 按包 / 目录分片，一片一回路，不整仓通读。
- 优先扫高风险目录：`utils/`、`helpers/`、`common/`、`shared/`、`legacy/`、`compat/`、`v1/`、`misc/`，以及只做转发的 `index.ts` barrel。
- 用覆盖率报告找 0% 文件，用 `git log --format=%cs` 找长期没人碰的文件，两者交集优先。
- 子代理可用时，按目录分给子代理各出一份「位置 → 类别 → 级别 → 复核方式」清单，主线程只做合并与复核。
