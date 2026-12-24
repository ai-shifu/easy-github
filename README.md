# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**Keep a way back when AI edits your project.** Tell your coding assistant what you want to do. Easy GitHub uses Git to protect your work and helps you prepare changes for review.

## Install

In Codex or Claude Code on Mac or Linux, send this message.

```text
Install or update Easy GitHub from https://github.com/ai-shifu/easy-github and run its self-test.
```

[Installation help](docs/installation.md) · [Everyday requests](docs/examples.md)

## Work as usual

Save your files and open your project folder. An ordinary folder works. You can keep local versions without a GitHub account.

Ask your assistant to **use Easy GitHub** with your next request. If you already described the change, just say “Use Easy GitHub for that.” Your coding tool works in a copy. Before each round of edits through the Skill, the assistant makes sure the current files in scope can be restored. You don't have to name or save each version yourself.

| Say | What happens |
|---|---|
| “What changed?” | Compare the files with the previous version. |
| “Undo that last change.” | Back up the draft and restore the files from before that edit. |
| “Give me this version.” | Put the selected files in a new folder, leaving the original alone. |
| “Pick up where I left off.” | Reopen the original project to resume a draft, even in a new chat. |

Keep the original and its separate `.handoff` history folder in place. Only files saved to disk and included in the copy are protected. Edits outside the Skill are not monitored. Check exports for private files before sharing.

## Work with others

Ask to prepare a change for review, compare two people's changes or check what passed. Local saves never upload your files. GitHub writes require explicit authorization and currently support only [designated private test repositories](skills/easy-github/references/github.md). The Skill cannot approve on your behalf or merge changes.

[Skill instructions](skills/easy-github/SKILL.md) · [Coding tools and permissions](skills/easy-github/references/coders.md) · [Development and tests](CONTRIBUTING.md) · [MIT license](LICENSE)
