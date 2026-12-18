# 垃圾代码目录与改法（slop-code-cleanup 参考）

每一条给：怎么认、为什么删、默认级别、改成什么样、要交什么证据。示例以 TS / Python 为主，其它语言同理。
贯穿的判据：删完后调用方没有变得更难读，才算删对了；删完后调用方要写更多，就回到 T2 让用户选。

## 1. 注释掉的旧代码（T0）

- 认：被 `//`、`#`、`/* */` 包起来的可执行语句，不是说明文字。
- 删：git 记着历史，注释掉的代码没有读者，只会腐烂。
- 证据：`ruff --select ERA` 或 `rg -n '^\s*//\s*(const|let|function|return|if)\b'` 的清单。

## 2. 复述代码的注释（T1）

- 认：`// 遍历用户` 写在 `for user in users` 上面；`// Helper function to validate email`；JSDoc 只重复参数名和类型；「这里处理边界情况」而不说是什么边界。
- 删：注释只配留在它说了代码说不出的东西时：为什么这样做、绕过了哪个 bug、哪个不变量必须成立、某个看起来多余的行其实防了什么。
- 改：直接删；若注释里藏着一条真正的 why，压成一行写在最该写的地方。
- 证据：diff + 注释行数变化。注释不影响行为，但批次末尾仍跑一次快速回路。

```ts
// before
// 检查用户是否已登录
if (user.isLoggedIn) {
  return dashboard(user)
}

// after
if (user.isLoggedIn) {
  return dashboard(user)
}
```

```python
# before
# 把所有价格乘以税率
total = sum(p * tax for p in prices)

# after
total = sum(p * tax for p in prices)  # 价格不含税，税率按下单时的国家取
```

第二例保留一行，是因为它说了代码说不出的「为什么」。

## 3. 死代码、未引用导出、不可达分支（T0；像入口的 T3）

- 认：全仓零引用的函数 / 文件 / 类型；`throw` / `return` 之后的语句；永远进不去的 `else`。
- 删：没人调的代码没有价值，只有维护成本。
- 改：整段删。同文件其它导出还在用，只删这一个。
- 证据：工具输出 + `references/inventory-toolbox.md` 第三节的引用搜索为 0 + 验证回路。

```ts
// before: 定义在 utils/format.ts，全仓零引用
export function formatDuration(ms: number) {
  return `${Math.floor(ms / 1000)}s`
}

// after: 删除
```

```ts
// before
if (!token) {
  throw new AuthError('no token')
  logger.warn('no token') // 永远跑不到
}

// after
if (!token) {
  throw new AuthError('no token')
}
```

## 4. 防御式兜底（T1；改对外行为的 T3）

- 认：类型已是 `string` 还 `?? ''`；恒真 / 恒假条件；对已判过空的值再判一次；`catch (e) {}` 吞错；`?? {}` 把不该出现的空值掩盖成空对象。
- 判据：T1 只做语言语义或类型系统能证明是「空操作」的改动。去掉一个吞错的 `catch` 会让错误冒出来，这是行为变化，进 T3。
- 证据：`no-unnecessary-condition` 等 lint 输出，或类型定义截图 + 相关测试。

```ts
// before: user 是 User 类型，id 是 string
const id = user?.id ?? ''

// after
const id = user.id
```

```ts
// before
try {
  await sync()
} catch (e) {
  // 忽略错误
}

// after: 不在清理里改。列 T3：「这里吞了 sync 的错误，建议要么让它冒出来，要么至少记录」
```

边界处的校验（用户输入、网络响应、文件内容）不算兜底，别删。

## 5. 冗余写法（T1）

- 认：`x ? true : false`；`if (c) return true else return false`；`const r = await f(); return r`；多余的 `await`；多余的类型断言；只为改名的中间变量；能用查表替代的长 `if-else` 链。
- 改：就地简化，签名不变。查表用 `Map` 或 `Object.hasOwn` 取值，别写 `表[key] ?? 默认`：`'constructor'` 这类原型键会命中继承属性，返回的不是默认值。
- 证据：类型检查 + 相关测试。长条件链只有在每个分支都有测试覆盖时才改查表，否则降到 T2。

```ts
// before
const isValid = items.length > 0 ? true : false
const result = await getData()
return result

// after
const isValid = items.length > 0
return getData()
```

```ts
// before
function label(status: string) {
  if (status === 'draft') return '草稿'
  else if (status === 'review') return '审核中'
  else if (status === 'live') return '已上线'
  return '未知'
}

// after
const LABELS = new Map([['draft', '草稿'], ['review', '审核中'], ['live', '已上线']])
const label = (status: string) => LABELS.get(status) ?? '未知'
```

```python
# before
def is_valid(items):
    if len(items) > 0:
        return True
    else:
        return False

# after
def is_valid(items):
    return len(items) > 0
```

## 6. 过度抽象（T2）

- 认：只有一个实现的接口；只有一个调用方的包装层 / 工厂；为「以后可能」留的配置项但从没人传过；只有一个调用方的泛型工具函数。
- 删：每一层抽象都是读者要记住的东西，没有第二个实现或调用方就没有回报。
- 改：先列「删了之后调用方要改哪里」给用户看，点头再内联。
- 证据：调用方迁移 diff + 完整验证。重复出现三次再抽象；单实现接口只有在「测试需要替身」或「马上有第二实现」时留，且要用户确认。

```ts
// before: 全仓一个实现、一个调用方
interface Greeter {
  greet(): string
}
class EnglishGreeter implements Greeter {
  greet() { return 'hello' }
}
class GreeterFactory {
  create(): Greeter { return new EnglishGreeter() }
}

// after
export function greet() {
  return 'hello'
}
```

```ts
// before: 没人传过第二个参数
export function parse(input: string, opts: { strict?: boolean; locale?: string; onWarn?: (w: string) => void } = {}) {}

// after: 只留实际用到的参数，其它删掉；要用时从 git 找回来
export function parse(input: string) {}
```

## 7. 重复实现（T2）

- 认：两个目录各有一个 `formatDate`；复制粘贴后改两个字的函数块；新旧两套并行、调用方混用。
- 删：同一件事两份代码，修一处漏一处。
- 改：只有在测试能证明两者行为一致时才合并；否则列 T3。保留有测试覆盖的那份，迁移调用方，删另一份。
- 证据：`jscpd` / pylint duplicate-code 输出 + 调用方 diff + 测试。

## 8. 过期兼容层（T2 / T3）

- 认：没人调的 `@deprecated` shim；`v1Compat` 适配器；给已不支持的运行时留的 polyfill；对已 EOL 版本的判断；一直开着或一直关着的特性开关。
- 删：兼容层的成本是每个读者都要在脑子里多维护一个版本的世界。
- 改：零调用方的 shim 直接走 T2。特性开关要去生产环境确认状态，进 T3。
- 证据：零调用方搜索 + 运行时支持范围（`browserslist`、`tsconfig` target、`python_requires`）或开关状态。

## 9. 调试残留（T0；在测试里的 T3）

- 认：`console.log` / `print` / `dbg!` / `breakpoint()` / `debugger`；「提交前删掉」的 `TODO`；测试里的 `.only` / `.skip`。
- 删：调试代码会泄露数据、拖慢热路径、把 `.only` 带进主干让 CI 只跑一个用例。
- 改：源码里的直接删。测试里的只列清单，测试只读。
- 证据：`rg -n 'console\.log|print\(|debugger|breakpoint\(\)|\.only\(|\.skip\('` 的前后清单。

## 10. AI 味命名与杂物目录（认出来，但清理时不动）

- 认：`handleX`、`processData`、`XManager`、`XHelper`、`DataUtil`；`utils/misc.ts` 里塞了 40 个互不相关的函数；`index.ts` 只做转发。
- 默认动作：改名、搬文件会把 blame 和 diff 搅乱，属于重构不是清理，不在清理提交里做。只做两件事：barrel 里零引用的 re-export 删掉（T0 / T2），杂物目录在报告里列「建议拆分」留给用户。

## 11. 未使用依赖（T2）

流程与误报见 `references/inventory-toolbox.md` 第四、五节。删一个依赖一批提交，安装、build、test、lint 四项都过才算。

## 12. 过度日志（T3）

- 认：热路径里每次调用都打入参和出参；循环里逐条打印；同一事件在三层各打一次。
- 默认动作：只列清单。日志可能是有意的可观测性需求，删不删由用户定。

## 不算 slop 的东西（别误删）

- 边界处的输入校验与统一错误兜底（HTTP handler 的 recover、CLI 入口的 try/except）。
- 有真实恢复逻辑的错误处理，哪怕看起来啰嗦。
- 解释「为什么」的注释：绕过的 bug 编号、必须成立的不变量、看起来多余的空行或等待其实防了什么。
- 有两个以上实现、或测试需要替身的抽象。
- 特性开关背后仍在使用的旧路径。
- 看起来重复但精度 / 性能 / 时区处理不同的两个函数（先用测试证明一样再说重复）。
- 生成代码、迁移脚本、框架约定文件。
