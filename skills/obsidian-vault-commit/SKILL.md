---
name: obsidian-vault-commit
description: "Review, organize, stage, and commit changes in an Obsidian vault Git repository. Use when the user asks to提交、整理待提交修改、备份、清理插件或工作区文件，或处理 Obsidian 仓库的 Git 状态；默认沿用仓库历史的 `vault backup: YYYY-MM-DD HH:mm:ss` 提交格式。"
---

# Obsidian Vault Commit

## Workflow

1. Run `git -c core.quotepath=false status --short --untracked-files=all`.
2. Inspect staged and unstaged diffs before changing the index.
3. Classify files:
   - Keep notes, attachments, templates, and intentional Obsidian configuration.
   - Ignore device-specific workspace state such as `.obsidian/workspace.json` and `.obsidian/workspace-mobile.json`.
   - Ignore generated plugin files or plugin-local data only when they are runtime artifacts. Do not blanket-ignore `.obsidian/plugins/` because selected plugin configuration may be intentionally tracked.
   - Treat empty or ambiguously named notes such as `未命名.md` conservatively. Do not delete or ignore them without clear evidence.
4. Update `.gitignore` with the narrowest applicable rule. If an ignored file is already tracked, run `git rm --cached -- <path>` so the local file remains.
5. Stage only the intended files. Preserve unrelated user changes.
6. Verify with:

```bash
git diff --cached --check
git diff --cached --stat
git status --short
```

## Commit Message

For normal Obsidian vault commits, use the repository's historical format:

```text
vault backup: YYYY-MM-DD HH:mm:ss
```

Generate the timestamp from the current local time:

```bash
date '+vault backup: %Y-%m-%d %H:%M:%S'
```

Example:

```text
vault backup: 2026-06-15 21:08:32
```

Use this format even when the staged changes include `.gitignore` or Obsidian configuration. Use another message only when the user explicitly provides or requests a different convention.

## Repository Checks

- Do not run application build or test commands unless the vault actually contains a software project requiring them.
- If repository instructions require the general `commit` skill, follow its staging and verification workflow, but let this skill's timestamp message convention take precedence for the final commit message.
- After committing, report the commit hash and list remaining unstaged or untracked files.
