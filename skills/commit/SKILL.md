---
name: commit
description: "用于 Git 提交：审查 diff、判断并拆分逻辑提交、暂存改动、生成中文 emoji conventional commit 提交信息。Use when the user asks to commit, stage changes, review diffs, split commits, or write a Chinese conventional commit message with emoji."
---

# Commit

帮助用户把当前改动整理成规范、可审查的 Git 提交。适用于「提交」「commit」「帮我写提交信息」「看看怎么拆 commit」等请求。

## 硬性规则

- **先看 diff，再决定暂存什么**：绝不在没看内容前执行 `git add -A` / `git add .`。
- **不提交敏感信息**：`.env*`、私钥、凭据、token、`*.pem` 等。看到疑似敏感文件先停下来问用户。
- **尊重用户已暂存的内容**：已有 staged 内容时只提交它们，不偷偷追加或撤销；不要用 `git reset --hard`、`git checkout --` 丢弃改动。
- **不改写历史、不推送**：除非用户明确要求，否则不 `commit --amend`、不 rebase、不 force push、不 push。
- **hook 失败不绕过**：不要默认 `--no-verify`；只有用户明确要求时才用 `git commit --no-verify`。
- **仓库约定优先**：仓库的 `AGENTS.md` / `CLAUDE.md` / `CONTRIBUTING.md`、commitlint 配置或历史提交格式优先（type/scope 枚举、是否带 emoji、语言、长度）。有 commitlint 时不要硬加 emoji 前缀。
- 只提交与本次任务相关的改动；不确定是否该包含的文件先问用户。

## 工作流

### 1. 了解现状

```bash
git -c core.quotepath=false status --short --untracked-files=all
git diff --staged --stat
git diff --stat
git log -5 --oneline
```

既看 staged 也看 unstaged：`git diff --staged` 看已暂存内容，`git diff` 看未暂存内容；用 `git log` 了解仓库的提交风格。

### 2. 读项目约定

先读仓库的 `AGENTS.md` / `CLAUDE.md` / `CONTRIBUTING.md` 以及 commitlint / husky 配置；有既有格式或 type 枚举时以仓库为准，本文的默认约定仅作兜底。

### 3. 审查改动，判断是否拆分

读完整 diff，按「关注点不同 / 改动类型不同 / 逻辑可独立 / 改动过大」判断是否应拆成多个 commit。

需要拆分时，**先给出拆分方案**（每个 commit 包含哪些文件 + 建议 message），等用户确认后再逐个提交；不要擅自拆分或合并。

### 4. 按需执行项目校验

- 不要写死脚本名，也不要假定是 npm。先看 `package.json`（或其他语言的构建文件）里**实际存在**哪些脚本，再决定跑什么。
- 包管理器按 lockfile 判断：`pnpm-lock.yaml` → pnpm、`yarn.lock` → yarn、`bun.lockb` / `bun.lock` → bun、`package-lock.json` → npm；没有 lockfile 就看 `packageManager` 字段，仍不确定再用 npm。
- 只跑真实存在的验证命令：有 `lint` 就跑 lint，有 `build` 就跑 build，有相关 `test` 就跑测试。没有 package.json 或对应脚本时直接跳过，不算失败。
- 仓库 `AGENTS.md` 里写明的验证命令优先于上面的推断。
- 校验失败时报告原因，问用户「先修复还是跳过继续」，不要擅自用 `--no-verify`。
- 校验在 stage **之前**执行——build / generate 可能产生新文件，别混进本次提交。

### 5. 暂存

- 用户已有 staged 内容：只提交它们，不再追加。
- 没有 staged 内容：先 `git status` 列出涉及的文件，逐个判断后 `git add <明确路径>`；**不要** `git add -A` 或 `git add .`。
- 排除敏感文件、凭据、`.DS_Store`、构建产物等；拿不准就先不加、问用户。
- 不能用交互式 `git add -p`；部分暂存可按文件 `git add <file>`，或用 `git apply --cached` 应用 patch。

### 6. 生成提交信息

默认格式：

```text
<emoji> <type>(<scope>): <中文描述>
```

- `type` 必须来自下方白名单；`scope` 可选，用简短的英文单词表示影响范围，如 `feat(auth): 添加登录日志`。
- 描述用中文祈使语气（「添加」而不是「添加了」）。
- 第一行约 25 个汉字（约 50 个显示宽度）以内；仓库有 lint 规则时以仓库为准。
- 需要说明「为什么改」「有什么影响」时写正文；破坏性变更写 footer：`BREAKING CHANGE: ...`。
- emoji 放在 type 前只是默认样式；若仓库有 commitlint 或会影响解析，遵循仓库既有格式（可省略 emoji）。

多行提交信息用 heredoc 传递：

```bash
git commit -F - <<'EOF'
✨ feat(auth): 添加登录日志

记录登录来源与失败原因，便于排查异常登录。
BREAKING CHANGE: 旧的登录日志字段已移除。
EOF
```

#### type 白名单

| type | 含义 | 常用 emoji |
| --- | --- | --- |
| `feat` | 新功能 | ✨ |
| `fix` | 修复 bug | 🐛 |
| `docs` | 文档 | 📝 |
| `style` | 格式 / 样式 | 💄 |
| `refactor` | 重构 | ♻️ |
| `perf` | 性能 | ⚡️ |
| `test` | 测试 | ✅ |
| `chore` | 杂项 / 工具 / 依赖 | 🔧 |
| `ci` | CI / CD | 🚀 |
| `revert` | 回滚 | 🗑️ |

#### 细分 emoji 参考

以下 emoji 只是同一 type 下的细分选择，type 仍必须落在上面的白名单内：

- `fix`：🚨 lint 警告 · 🔒️ 安全问题 · 🩹 非关键小修 · 🔥 删除代码/文件 · 🚑️ 关键 hotfix · ✏️ 拼写 · 🔇 移除日志 · 💚 CI 构建
- `feat`：🌐 国际化 · 👔 业务逻辑 · 📱 响应式 · 🚸 用户体验 · 🏷️ 类型定义 · 🧵 并发/线程 · 🦺 校验 · 💫 动画/过渡 · 🗃️ 数据库变更（如 `feat(db): ...`） · 📈 埋点 · 💥 破坏性变更 · 🚩 功能开关
- `style`：🎨 结构调整 / 格式
- `refactor`：🏗️ 架构调整 · 🚚 移动/重命名 · ⚰️ 删除死代码
- `test`：🧪 失败测试 · 🤡 mock · 📸 快照
- `chore`：🧑‍💻 开发者体验 · 📦️ 构建产物/包 · ➕ 添加依赖 · ➖ 移除依赖 · 🙈 .gitignore · 📄 许可证 · 🔖 发布标签 · 👥 贡献者 · 🍱 资源文件 · ⚗️ 实验性改动 · 🚧 临时进度
- `docs`：💡 源码注释
- `ci`：👷 CI 配置

### 7. 校验与汇报

提交前检查暂存内容：

```bash
git diff --cached --check
git diff --cached --stat
```

`--check` 会报告空白错误和冲突标记，有问题先修复再提交；并确认暂存内容与提交信息一致。

提交后确认并汇报：

```bash
git show --stat --oneline HEAD
git status --short
```

向用户报告 commit hash、提交信息和涉及的文件；如果还有未提交 / 未跟踪的文件，列出来提醒用户。
