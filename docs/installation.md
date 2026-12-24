# Install or update Easy GitHub

[English](installation.md) | [简体中文](zh-CN/installation.md)

Open **Codex** or **Claude Code** on your computer and send this one message. You can try it without opening a project, signing in to GitHub or typing commands.

```text
Install or update Easy GitHub 0.2.0 in this assistant from https://github.com/ai-shifu/easy-github.
If the homepage still shows an older version, use feat/beginner-onboarding.
Follow the installation guide, run the example and check that this assistant recognizes Easy GitHub.
Keep my edits and leave my projects alone.
```

The assistant checks your Mac or Linux computer and reports what it installed, whether the example passed and whether the app recognizes Easy GitHub.

The example starts with a temporary folder. The original title stays `Hello`. The example saves `Welcome`, changes the draft to `Draft`, checks the local preview and restores both versions in turn. It cleans up afterwards. These edits are simulated locally. The example never calls an AI model or contacts GitHub.

**If the app hasn't picked it up yet**, refresh the Skills list or open a new chat. In Codex, send `$easy-github Show me the example.` In Claude Code, send `/easy-github Show me the example.`

## Try your own folder

Save your files in the editor first. Open just the folder you want to try. An ordinary folder works, even if you've never used Git.

> Show me which files you'll copy and which you'll skip. Try changing the homepage heading in a copy. Keep the original and show me a local preview.

Easy GitHub starts from the files saved on disk. Check the list before copying. Common secrets, ignored files, caches and links are skipped, but other private files may still be included. The preview lets you compare text and static pages. Ask in the chat to save a version or restore one while keeping your draft.

Keep the original folder and the history folder where they are. For a standalone `Bakery` folder, look for `Bakery.handoff` beside it. Open the original again to continue in a new chat. Mention any custom history location. [Walk through the bakery example](examples.md).

## Instructions for the assistant

1. Identify the current app and check for existing installations. Check macOS or Linux, Git 2.31+ and Python 3.11+. Use a suitable installed interpreter if `python3` is older. If something is missing, explain the next step in the user's language and ask before changing system software. The example needs no other coding CLI, `gh`, sign-in or access to the user's project.
2. Use a fresh temporary checkout of [the public repository](https://github.com/ai-shifu/easy-github) outside the user's projects. Prefer `main` if `skills/easy-github/manifest.json` shows 0.2.0 or later. While the change awaits merge, use `feat/beginner-onboarding` only if `main` is older. Verify the selected version and follow its installation guide. If neither has 0.2.0 or later, stop and report that.
3. From the checkout root, run **only the command for the current app**.

   | App | Install or update and run the example |
   |---|---|
   | Codex | `python3 scripts/install_skill.py --target codex --try-it` |
   | Claude Code | `python3 scripts/install_skill.py --target claude --try-it` |

4. Report three results separately, in the user's language.

   | Check | What counts as success |
   |---|---|
   | Files | `installed`, `upgraded` or `unchanged`. Give the version and path. |
   | Local example | `example.status=passed`. Show the original, saved version (`delivered`) and draft. Nothing was sent to anyone. |
   | Current app | Check the Skills available in this session or verify an actual invocation. If you can't confirm discovery, say so and offer the refresh or new-chat step with the matching prompt above. |

   `host_discovery=codex_cli_verified` only confirms that a newly launched Codex CLI found the Skill. Check the current session separately. The installer reports `unverified` for Claude Code, a custom `--dest`, a missing Codex CLI or an inconclusive check.

5. Clean up only the temporary checkout you created. Leave existing links, custom files and any paths reported for inspection alone.

## Manual installation

### Requirements

Local versions need macOS or Linux, Python 3.11+ and Git 2.31+. The program uses `fcntl` for locking. Native Windows is unsupported. No additional Python packages are required. Use a UTF-8 terminal and locale.

Team handoffs start from a Git project with a commit. The optional external runner needs a working Codex, Claude Code or Copilot CLI. The separate GitHub integration needs an authenticated `gh` CLI and a permitted test repository.

### From the repository

In a new directory outside your projects, check the version on `main`.

```bash
git clone https://github.com/ai-shifu/easy-github.git
cd easy-github
python3 -c 'import json; print(json.load(open("skills/easy-github/manifest.json"))["version"])'
```

Only if it's older than 0.2.0, run `git switch feat/beginner-onboarding` in this new checkout and check the version again. With 0.2.0 or later, run the command for your app in the table above.

- **Codex** defaults to `~/.codex/skills/easy-github/`, or `$CODEX_HOME/skills/easy-github/` when configured. With `--try-it` it also checks for an existing shared installation at `~/.agents/skills/easy-github/` and uses it if present.
- **Claude Code** uses `~/.claude/skills/easy-github/`. See [Claude Code Skills](https://code.claude.com/docs/en/skills).
- **Another tool** needs its own verified Skill location and invocation syntax. Pass the absolute path to the final folder, including `easy-github`.

```bash
python3 scripts/install_skill.py --dest /absolute/path/to/skills/easy-github --try-it
```

With `--try-it`, the installer reuses an exact match, including a link to an identical folder. It can upgrade an unmodified, recognized 0.1.2, 0.1.3 or 0.1.4 directory after verifying the official manifest and all files. It never upgrades through a Skill link. Omitting `--try-it` only installs or verifies files at the requested destination. It skips shared-location detection, upgrades and the example.

### From an archive

[dist/easy-github.skill](../dist/easy-github.skill) is a ZIP archive. Rename a copy to `.zip` if needed. Extract the entire `easy-github/` folder into an unused Skill location. Check for `SKILL.md`, `scripts/`, `references/`, `manifest.json` and `LICENSE`. Keep project history, logs and credentials outside it.

To check any installation, run this from the installed `easy-github/` folder.

```bash
python3 scripts/try_it.py
```

Look for `"status": "passed"`, `Hello`, `Welcome` and `Draft`. Check app recognition separately as described above.

## If installation stops

- **Multiple copies, a broken link or different files** — Keep them in place. Ask the assistant to show the paths and differences before deciding what to keep. Avoid installing a second copy.
- **Automatic upgrade unavailable** — The system or filesystem may not support a safe directory exchange. Keep the existing installation until you've inspected it and chosen how to proceed.
- **Example failed or installation interrupted** — Read the reported paths. A new installation may still be present. After a failed upgrade, check whether the installer restored the previous version. If it lists two paths or a `previous_path`, inspect both before deleting anything. Fix the reported issue and retry the same command.

## Uninstall

Remove only the installed `easy-github/` directory reported by the installer. For a symbolic link, remove just the link. Keep the original project, history and drafts. [More on the local workflow](../skills/easy-github/references/local.md).
