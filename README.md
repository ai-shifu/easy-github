# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**Keep coding with Codex or Claude Code. Easy GitHub helps your assistant submit one reviewable change per pull request (PR).** A PR lets you see what changed, why and which checks passed before deciding whether to merge.

## Install

On Mac or Linux, send this message to your coding assistant.

```text
Install or update Easy GitHub from https://github.com/ai-shifu/easy-github and run its self-test.
```

## In your project

Describe what you want changed as usual. **Your project's instructions come first**, including the applicable `AGENTS.md`, `CLAUDE.md`, contribution guide and PR template. Where the project leaves the choice open, Easy GitHub follows these defaults.

- **One problem per PR.** Two independent fixes get separate branches and PRs. Each fix travels with its tests and documentation.
- **Stack only when needed.** If the second change requires the first, its PR shows only the additional change and links to the first PR.
- **Keep the PR accurate.** After each push, your assistant checks the full change, updates the title and description, and verifies the result on GitHub. It reports pending checks separately. You decide whether to merge.
- **One commit per merged PR.** When you authorize a merge, the assistant uses **Squash and merge** to combine the PR's commits into one on the target branch.

Try asking “How would you split these changes? Just show me the plan.” You can also ask to [save or undo a change locally](docs/examples.md).

Installation leaves your project alone. The Skill uses your assistant's authorized tools during the task. It starts no background service. The separate [test adapter](skills/easy-github/references/github.md) is restricted to designated private test repositories.

[Installation help](docs/installation.md) · [Examples](docs/examples.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
