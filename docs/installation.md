# Install or update Easy GitHub

[English](installation.md) | [简体中文](zh-CN/installation.md)

Open **Codex** or **Claude Code** on your Mac or Linux computer. Send one message. You can start without a project, a GitHub account or terminal commands.

```text
Install or update Easy GitHub 0.3.0 in this assistant from https://github.com/ai-shifu/easy-github.
I don't have a project. Follow the installation guide to open the editable bakery example and give me a preview link.
```

Open the link. On your first visit you should see **Wheat Bakery**. Your work stays on this computer. If you already have the example, you'll see your latest draft.

## Try an edit and take it with you

Return to the chat and send these messages one at a time.

1. “Change the bakery page heading to ‘Welcome’.”
2. “Save this version as ‘Welcome’.”
3. “Export the Welcome version to a new folder and show me where it is.”

**Open the newest preview link after each edit or restore.** An earlier preview stays as it was. To see your finished page on its own, open `index.html` in the exported folder. You can keep or move that whole folder. Your site stays offline. [Try more edits and restore an earlier version](examples.md).

To continue later, send `$easy-github Open my bakery example.` in Codex or `/easy-github Open my bakery example.` in Claude Code. If your assistant can't find it, refresh the Skills list or open a new chat. Keep the original `Bakery` and its history `Bakery.handoff` together in `~/Easy GitHub/`.

## Instructions for the assistant

1. Identify the app and existing installations. Check for macOS or Linux, Git 2.31+ and Python 3.11+. If `python3` is too old, use a suitable installed interpreter. Explain missing prerequisites in the user's language. No personal project, `gh`, sign-in or extra AI is needed.
2. Download [Easy GitHub](https://github.com/ai-shifu/easy-github) into a fresh temporary folder outside the user's projects. Check the version in `skills/easy-github/manifest.json`. Prefer `main` at 0.3.0 or later. If it is older, check `feat/bakery-to-export` and read the guide there. Stop and explain if neither contains the requested version or later.
3. Run **one command** from the checkout root for the current app. Use `--lang zh-CN` for Chinese. The `--bakery` option includes the temporary `--try-it` self-test and then opens the editable project. For installation and self-test alone, replace `--bakery --lang en` with `--try-it`.

   | App | Install or update and open the bakery |
   |---|---|
   | Codex | `python3 scripts/install_skill.py --target codex --bakery --lang en` |
   | Claude Code | `python3 scripts/install_skill.py --target claude --bakery --lang en` |

4. On success, check `status` (`installed`, `upgraded` or `unchanged`), `example.status=passed` and, when requested, `bakery.status` (`created` or `resumed`). Verify the file at `bakery.preview`. Give the user a clickable link and an edit to try. Keep the installed version and path available. Follow [local versions](../skills/easy-github/references/local.md) for edits, fresh previews and exports.
5. Check whether this session can use the Skill. `host_discovery=codex_cli_verified` confirms discovery by a newly launched Codex CLI only. Claude Code, custom destinations and inconclusive checks return `unverified`. If needed, offer the new-chat instruction above. Clean up only your temporary checkout.

If the home folder belongs to a Git project or the default location is occupied, preserve existing files. Use a user-selected location outside any project. Append `--library "<absolute-practice-folder>"` to the installer with `--bakery` or to `local.py bakery`. Its parent must exist. Remember this location for reopening. The original, history and default `Exports` folder all stay there.

## Manual installation

### From the repository

Use a UTF-8 terminal on macOS or Linux. Native Windows is unsupported. Safe export uses Python's built-in `ctypes` and a system library that provides `renameat2` on Linux or `renameatx_np` on macOS. Guided installation checks this before writing files. No additional Python packages are required.

In a new folder outside your projects, check the version on `main`.

```bash
git clone https://github.com/ai-shifu/easy-github.git
cd easy-github
python3 -c 'import json; print(json.load(open("skills/easy-github/manifest.json"))["version"])'
```

Only if the version is older than 0.3.0, run `git switch feat/bakery-to-export` in this checkout and check again. With 0.3.0 or later, run the command for your app from the table above.

- **Codex** defaults to `~/.codex/skills/easy-github/` or `$CODEX_HOME/skills/easy-github/`. Both guided options also check for a shared installation in `~/.agents/skills/easy-github/` and reuse it if present.
- **Claude Code** uses `~/.claude/skills/easy-github/`. See [Claude Code Skills](https://code.claude.com/docs/en/skills).
- **Another tool** needs its own verified Skill location. Specify the full destination, including `easy-github`.

```bash
python3 scripts/install_skill.py --dest /absolute/path/to/skills/easy-github --bakery --lang en
```

With `--bakery` or `--try-it`, the installer can reuse an identical installation or link. It verifies the official manifest and files before upgrading a recognized, unchanged 0.1.2, 0.1.3, 0.1.4 or 0.2.0 directory. It never upgrades through a Skill link. Without either option, it only installs or verifies files at the specified location.

### From an archive or an existing installation

[dist/easy-github.skill](../dist/easy-github.skill) is a ZIP archive. Rename a copy to `.zip` if needed. Extract the entire `easy-github/` folder into an unused Skill location. Keep projects, logs and credentials outside it.

To create or resume the bakery, run this from the installed `easy-github/` directory. For Claude Code, substitute `claude` for `codex`.

```bash
python3 scripts/local.py bakery --lang en --tool codex
```

Open the returned `preview` file. To run only the self-test, use `python3 scripts/try_it.py`. It simulates edits to a temporary file, checks the titles `Hello`, `Welcome` and `Draft`, then cleans up.

## If installation stops

- **Multiple installations, a broken link or different files** — Keep them in place. Check paths and differences before choosing which copy to keep.
- **Upgrade failed or unsupported** — Inspect the reported paths, including any `previous_path`, and check whether the old version was restored before retrying.
- **Bakery could not open** — Installation and the self-test can succeed independently. Check for unrelated files or links at the reported location. Keep them intact. Once the conflict is resolved, reopen the bakery with the command above.

## Uninstall

Remove only the installed `easy-github/` directory reported by the installer. For a symbolic link, remove just the link. Keep your original project, history, drafts and exports.
