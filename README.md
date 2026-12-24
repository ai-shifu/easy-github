# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**Want to try an AI edit without changing your original project?** Easy GitHub gives your coding tool a separate copy. See the result, save a version to share, and keep editing your draft. The version you handed off stays the same.

## Try it for the first time

Open **Codex** or **Claude Code** and paste this message. You can try it without typing terminal commands, opening a project, or signing in to GitHub.

```text
Install Easy GitHub in this tool from https://github.com/ai-shifu/easy-github.
Follow the installation guide, run the included example and show me the result.
Keep any existing installation and leave my projects alone.
```

The example changes a homepage title. The original says `Hello`. You hand off `Welcome` and then change the draft to `Draft`. The first two versions stay intact. The example cleans up its temporary files when it finishes.

You need a Mac or Linux computer with Python 3.11 or later and Git 2.31 or later. The assistant checks these requirements first. See the [installation guide](docs/installation.md) for troubleshooting and manual installation.

## Try your own project

Open a Git project with at least one commit. In Codex, send the message below. In Claude Code, replace the opening word with `/easy-github`.

```text
$easy-github Try changing the homepage title to “Welcome”. Show me the result and keep the original.
```

Then ask in your own words:

- “Save this version for review. I want to keep editing.”
- “Where did we leave off with the homepage?”
- “Try Lin's and Zhou's changes together before we accept either one.”

Your coding tool writes the code. Easy GitHub keeps versions, finds your tasks, and summarizes changes. If two edits touch the same file, it keeps the original drafts and prepares a new copy for your coding tool to revise. [See more examples](docs/examples.md)

## Two things to know

- **Your original project stays separate.** The first copy includes only committed changes. Local acceptance updates the team version kept by Easy GitHub. It does not sync with the original or GitHub.
- **This is a prototype, v0.1.4.** GitHub writes are limited to private `newgit-integration-*` test repositories. The Skill can create and update PRs and post AI review comments. It cannot merge, approve on someone's behalf, or authenticate local participants.

[Skill instructions](skills/easy-github/SKILL.md) · [Coding tools and permissions](skills/easy-github/references/coders.md) · [Development and tests](CONTRIBUTING.md) · [MIT license](LICENSE)
