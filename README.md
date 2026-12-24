# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**Let AI edit a copy. Keep the versions you like and go back whenever you want.** Open a folder and tell your assistant what to try. Your originals stay in place. You can do all of this locally without a GitHub account.

## Try it for the first time

Open **Codex** or **Claude Code** and send this message.

```text
Install or update Easy GitHub 0.2.0 in this assistant from https://github.com/ai-shifu/easy-github.
If the home page still shows an older version, use feat/beginner-onboarding.
Follow the installation guide, run the example and check that it works.
Keep my customizations and leave my projects alone.
```

The assistant will use a temporary file. The original says `Hello`, the saved version says `Welcome`, and a later draft says `Draft`. Even after restoring `Welcome`, you can still get `Draft` back. If your assistant cannot see the skill yet, follow its instructions to open a new chat.

Works on Mac and Linux. Your assistant checks for Python 3.11+ and Git 2.31+. See the [installation guide](docs/installation.md) for help.

## Try your own files

Save your files in the editor, then open the **ordinary project folder** in your assistant. For a bakery website, send the following message in Codex. In Claude Code, replace the first word with `/easy-github`.

```text
$easy-github Change the homepage heading to “Welcome” in a copy. Show me a preview and keep the original.
```

Open the preview and click **Original** and **Draft** to compare. Then try these messages one at a time.

1. “I like this. Save a version called ‘Welcome’.”
2. “Try ‘Fresh bread is ready’ as a draft.”
3. “Show my saved versions and my current draft.”
4. “Restore the Welcome version.”

The assistant saves “Fresh bread is ready” before restoring. Even in a new chat, reopen the original folder and ask “Where did we leave off with the homepage?” [Follow the bakery walkthrough](docs/examples.md)

## Where are my files?

- Each new copy starts with the files **saved on your computer**. The assistant reports omissions such as common key files, logs, caches and ignored files. Preview supports static HTML and text. Test a running website separately.
- Versions live alongside the original. For example, keep both `Bakery` and its new neighbor `Bakery.handoff`. The latter holds copies, history and previews. Keep these private. Restoring opens a fresh draft while leaving your original files and live website alone.

<details>
<summary>Teamwork and development</summary>

This is a prototype, v0.2.0. Your coding tool makes the edits. Easy GitHub keeps versions, finds tasks and prepares handoffs. GitHub writes are limited to private `newgit-integration-*` test repositories. The Skill can create and update PRs and post AI review comments. It cannot merge, approve on someone's behalf or authenticate local participants.

[Skill instructions](skills/easy-github/SKILL.md) · [Coding tools and permissions](skills/easy-github/references/coders.md) · [Development and tests](CONTRIBUTING.md)

</details>

[MIT license](LICENSE)
