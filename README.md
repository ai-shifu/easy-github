# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**Let AI edit a copy of your project.** Compare the changes, keep the versions you like and go back whenever you want. Your original files stay where they are.

## Start with your project

Save your files and open the **project folder** in Codex or Claude Code on Mac or Linux. An ordinary folder works. You can get started without learning Git, signing in to GitHub or typing commands.

Send this message to your assistant.

```text
Install or update Easy GitHub 0.3.1 from https://github.com/ai-shifu/easy-github and run its self-test.
Check the project I have open. Tell me which files you would copy or skip. Leave everything as it is for now.
```

Check that the assistant found the right folder and included your latest work. If it can't tell which folder you mean, select the one you want. [Installation help](docs/installation.md)

## Try a change

Tell the assistant what you'd like to change in a copy. For a document, you might say “Shorten the opening paragraph in a copy. Keep the facts and show me both versions.”

**Open the latest preview link** to compare the original with the draft. Then ask for whatever you need.

- “Save this version as ‘Short’.”
- “Try a more conversational opening.”
- “Go back to ‘Short’.” The assistant backs up the current draft first.
- “Export ‘Short’ to a new folder and show me where it is.”

You can export any saved version without switching drafts. Exporting keeps the original in place and publishes nothing. [See the full workflow](docs/examples.md)

## Continue later

Open the same folder and say `$easy-github Pick up where I left off.` In Claude Code, start with `/easy-github`. Keep the original and its separate `.handoff` history folder in place.

A new copy uses files saved on your computer. It skips common credential files, caches, logs and ignored files. Check the export before sharing. Keep previews and history private. Each preview shows text and static HTML as they were when the link was created. Test running applications separately.

<details>
<summary>Teamwork and development</summary>

This is a prototype, v0.3.1. Your coding tool makes the edits. Easy GitHub keeps versions, finds tasks and prepares handoffs. GitHub writes are limited to private `newgit-integration-*` test repositories. The Skill can create and update PRs and post AI review comments. It cannot merge, approve on someone's behalf or authenticate local participants.

[Skill instructions](skills/easy-github/SKILL.md) · [Coding tools and permissions](skills/easy-github/references/coders.md) · [Development and tests](CONTRIBUTING.md)

</details>

[MIT license](LICENSE)
