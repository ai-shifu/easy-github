# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**Use Git and GitHub in plain language from Codex or Claude Code.** Keep working in your project as usual. When you need version control, describe what you want to save, undo or check.

## Install

On Mac or Linux, send this message to your coding assistant.

```text
Install or update Easy GitHub from https://github.com/ai-shifu/easy-github and run its self-test.
```

## In your project

| Try saying | What the assistant does |
|---|---|
| “What changes haven't I saved in Git?” | Checks the current project and shows changes using your assistant's usual tools. |
| “Save just this fix in Git. Keep it on my computer.” | Checks what would be included and commits only the requested changes locally. |
| “Undo my last commit but keep today's edits.” | Checks which commit you mean and protects later work before undoing it. |
| “Has my GitHub pull request passed its checks?” | Checks the latest changes and reports test results and review status separately. |

You can use Git locally without a GitHub account. Installation leaves the project alone. Editing, previews and file delivery stay with your usual assistant. Easy GitHub does not save every edit automatically.

**Your project's instructions come first.** Easy GitHub follows the applicable `AGENTS.md`, `CLAUDE.md`, contribution guide and PR template. It uses your assistant's authorized GitHub tools. The separate [test adapter](skills/easy-github/references/github.md) remains restricted to designated private test repositories.

[Installation help](docs/installation.md) · [More Git requests](docs/examples.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
