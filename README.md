# Gvs-Skills

个人 Skill 收集仓库,存放可在 Claude Code / Codex 等 AI 编码工具中复用的 Skill(每
个 Skill 一个目录,包含 `SKILL.md` 及可选的 `agents/` 配置)。

## 目录结构

```
skills/
├── anthropic-translate/     # 翻译 Anthropic 工程文章，生成纯中文和逐段中英对照 Markdown
├── commit/                  # Git 提交助手:审查 diff、拆分逻辑提交、生成中文 emoji conventional commit
└── obsidian-vault-commit/   # Obsidian 仓库提交助手:分类文件、更新 .gitignore、按 vault backup 时间格式提交
```

## 使用方式

将 `skills/<name>` 软链或复制到对应工具的 skills 目录,例如:

```bash
ln -s "$(pwd)/skills/commit" ~/.claude/skills/commit
```

### Anthropic 工程文章翻译

`anthropic-translate` 支持全局安装，需要 Python 3.10+ 和 curl。已通过 CC Switch 安装时可直接使用。手动安装到 Codex 时，在本仓库根目录执行以下命令。

```bash
skills_dir="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills_dir"
ln -s "$PWD/skills/anthropic-translate" "$skills_dir/"
```

在 `anthropic-zh` 译库根目录调用 [Skill](skills/anthropic-translate/SKILL.md)。脚本通过 `README.md` 首行的 `# anthropic-zh` 识别译库。词库随 Skill 安装，草稿和译文分别保存在译库的 `.translation-work/` 和 `engineering/`。

正文翻译使用译库的 `.codex/agents/anthropic-translator.toml` 中配置的 `model` 和 `model_reasoning_effort`。译者按主任务传入的 `SKILL.md` 绝对路径读取「译者操作」。
