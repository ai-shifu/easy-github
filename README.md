# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**Let AI edit a copy. Keep the versions you like and go back whenever you want.** No project yet? Start with a bakery page and take home a website you can open offline.

## Try it for the first time

Open **Codex** or **Claude Code** on Mac or Linux and paste this message. You can start without a GitHub account or terminal commands.

```text
Install or update Easy GitHub 0.3.0 in this assistant from https://github.com/ai-shifu/easy-github.
I don't have a project. Follow the installation guide to open the editable bakery example and give me a preview link.
```

Open the link from your assistant. Once you see “Wheat Bakery”, a loaf of bread and the menu, you're ready to edit. Your draft will be there next time. [Need help installing?](docs/installation.md)

## Make the page your own

Return to the chat and send these messages one at a time.

1. “Change the big heading on the page to ‘Welcome’.”
2. “I like it. Save a version called ‘Welcome’.”
3. “Try ‘Fresh bread is ready’ as a draft.”
4. “Restore the Welcome version.”
5. “Export this version to a new folder and show me where it is.”

**Open the new preview link after each change.** Earlier links keep showing what you saw at the time. The assistant saves “Fresh bread is ready” before restoring. Switch versions in the preview to compare them.

## Take the result with you

Open the **export folder** from your assistant and double-click `index.html`. This page works offline. You can move the whole folder to another computer without installing Easy GitHub. Exporting keeps the site off the public web.

To continue in Codex, say `$easy-github Open my bakery example`. In Claude Code start with `/easy-github`. [Full walkthrough and recovery steps](docs/examples.md)

## Already have a project?

Save your files, open the project folder in your assistant and say “Try a new homepage heading in a copy. Leave the original alone and show me the result.” The copy uses files saved on your computer. It skips common key files, caches, logs and ignored files. Check the file selection before exporting. Preview supports static HTML and text. Test a running application separately.

Keep the original and its neighboring `.handoff` history folder in place. Previews and history may include private content. Share only a checked export folder.

<details>
<summary>Teamwork and development</summary>

This is a prototype, v0.3.0. Your coding tool makes the edits. Easy GitHub keeps versions, finds tasks and prepares handoffs. GitHub writes are limited to private `newgit-integration-*` test repositories. The Skill can create and update PRs and post AI review comments. It cannot merge, approve on someone's behalf or authenticate local participants.

[Skill instructions](skills/easy-github/SKILL.md) · [Coding tools and permissions](skills/easy-github/references/coders.md) · [Development and tests](CONTRIBUTING.md)

</details>

[MIT license](LICENSE)
