# Gvs-Skills

个人 Skill 收集仓库,存放可在 Claude Code / Codex 等 AI 编码工具中复用的 Skill(每
个 Skill 一个目录,包含 `SKILL.md` 及可选的 `agents/` 配置)。

## 目录结构

```
skills/
├── commit/                  # Git 提交助手:审查 diff、拆分逻辑提交、生成中文 emoji conventional commit
├── obsidian-vault-commit/   # Obsidian 仓库提交助手:分类文件、更新 .gitignore、按 vault backup 时间格式提交
└── web-typography/          # 网页字体、排版层级、长文阅读与双语混排设计
```

## 使用方式

### 方式一：作为 Plugin 安装（统一前缀）

Claude Code 与 Codex 使用同一套 `skills/` 文件，只通过各自的插件清单提供 `gvs-skills` 命名空间。

**Claude Code**（终端或者 Desktop 的本地 Code 会话）：

```bash
claude plugin marketplace add ShanZJ-gvs/Gvs-Skills
claude plugin install gvs-skills@gvs-skills
```

安装后可使用 `/gvs-skills:commit`、`/gvs-skills:obsidian-vault-commit` 和 `/gvs-skills:web-typography`。

**Codex**（支持插件的 CLI 或 ChatGPT 桌面端）：

```bash
codex plugin marketplace add ShanZJ-gvs/Gvs-Skills
```

然后在 Codex 的 `/plugins` 或 ChatGPT 桌面端 Plugins 中，从 `Gvs Skills` 来源安装 `gvs-skills`，重新开启会话后选择 `$gvs-skills:commit` 等 Skill。支持 `codex plugin add` 的 CLI 也可运行：

```bash
codex plugin add gvs-skills@gvs-skills
```

更新插件时先刷新对应 marketplace，再更新已安装的插件。不要同时启用同一个 Skill 的独立版和插件版，以免出现重复条目。

### 方式二：作为独立 Skill 安装（无前缀）

将 `skills/<name>` 软链或复制到对应工具的 skills 目录,例如:

```bash
ln -s "$(pwd)/skills/commit" ~/.claude/skills/commit
```

OpenCode 与 Google Antigravity 支持 Agent Skills 的共享目录 `~/.agents/skills/`，例如：

```bash
mkdir -p ~/.agents/skills
ln -s "$(pwd)/skills/commit" ~/.agents/skills/commit
```

也可以继续通过 CC Switch 从本仓库安装所需的独立 Skill。普通本地 Skill 使用其自身名称；OpenCode 可通过 Skill 工具加载 `commit`，Antigravity 可使用 `/commit`。上述 Claude Code 与 Codex 的 Plugin 命名空间不会自动移植到其他工具。

项目专用 Anthropic 翻译 Skill 已迁移至 [anthropic-zh](https://github.com/ShanZJ-gvs/anthropic-zh/tree/main/skills/anthropic-translate)。
