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

`anthropic-translate` 是 `anthropic-zh` 的项目级 Skill，需要 Python 3.10+ 和 curl。两个仓库在同一父目录时，首次安装请在 `anthropic-zh` 根目录执行以下命令。

```bash
mkdir -p .agents/skills
ln -s ../../../Gvs-Skills/skills/anthropic-translate .agents/skills/
```

翻译前，在译库的 `.codex/agents/anthropic-translator.toml` 中为 `anthropic-translator` 配置 `model` 和 `model_reasoning_effort`。词库随 [Skill](skills/anthropic-translate/SKILL.md) 维护，草稿和译文分别保存在译库的 `.translation-work/` 和 `engineering/`。
