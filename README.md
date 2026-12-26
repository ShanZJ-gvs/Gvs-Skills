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

将 `skills/<name>` 软链或复制到对应工具的 skills 目录,例如:

```bash
ln -s "$(pwd)/skills/commit" ~/.claude/skills/commit
```

项目专用 Anthropic 翻译 Skill 已迁移至 [anthropic-zh](https://github.com/ShanZJ-gvs/anthropic-zh/tree/main/skills/anthropic-translate)。
