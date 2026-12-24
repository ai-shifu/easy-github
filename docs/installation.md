# Install or update Easy GitHub

[English](installation.md) | [简体中文](zh-CN/installation.md)

Save your files and open your **project folder** in Codex or Claude Code on Mac or Linux. An ordinary folder works. You can start without a GitHub account or terminal commands.

```text
Install or update Easy GitHub 0.3.1 from https://github.com/ai-shifu/easy-github and run its self-test.
Check the project I have open. Tell me which files you would copy or skip. Leave everything as it is for now.
```

The assistant should tell you whether installation and the self-test succeeded, name your folder and summarize what would be copied. The check creates no draft. If the assistant can't identify the project, select the folder you want.

## Start editing

Tell the assistant what you want to change. Ask it to work in a copy and show you a preview. Open the **latest link** after each edit. You can ask to save a version, restore it or export it to a new folder. [Follow the steps with your own files](examples.md).

If the Skill doesn't appear, refresh your Skills list or open a new chat with the same project. In Codex say `$easy-github Check my open project.` In Claude Code use `/easy-github Check my open project.`

## Instructions for the assistant

1. Identify the app and existing installations. Check for macOS or Linux, Git 2.31+ and Python 3.11+. Use a suitable installed interpreter if `python3` is too old. Explain missing prerequisites in the user's language. The local workflow requires no `gh`, GitHub login or additional AI.
2. Keep track of the user's selected project. Download [Easy GitHub](https://github.com/ai-shifu/easy-github) into a fresh temporary folder outside it. Check `skills/easy-github/manifest.json`. Prefer `main` at 0.3.1 or later. If it is older, check [PR #4](https://github.com/ai-shifu/easy-github/pull/4) using the manual steps below. Stop and explain if neither contains the requested version or later.
3. Run **one command** from the temporary checkout root for the current app. Add `--lang zh-CN` for a Chinese first message.

   | App | Install or update and run the self-test |
   |---|---|
   | Codex | `python3 scripts/install_skill.py --target codex --try-it` |
   | Claude Code | `python3 scripts/install_skill.py --target claude --try-it` |

4. Check the exit code, `status` (`installed`, `upgraded` or `unchanged`) and `example.status=passed`. The self-test uses temporary files and removes them. Report the installed version and whether the check passed. Verify discovery in this session separately. `host_discovery=codex_cli_verified` covers only a newly started Codex CLI. Claude Code, custom locations and inconclusive checks return `unverified`.
5. Clean up only your temporary checkout. For a requested project check, follow [local versions](../skills/easy-github/references/local.md). Run the installed `local.py --source "<user-project>" inspect` on the user's folder, never the installer checkout. If the target is unclear, ask which existing folder to use. Report included and skipped files. Wait for an edit request before starting a copy.

## Manual installation

### From the repository

Use a UTF-8 terminal on macOS or Linux. Native Windows is unsupported. Safe export uses Python's built-in `ctypes` and a system library that provides `renameat2` on Linux or `renameatx_np` on macOS. Guided installation checks this before writing files. No additional Python packages are required.

In a new folder outside your projects, check the version on `main`.

```bash
git clone https://github.com/ai-shifu/easy-github.git
cd easy-github
python3 -c 'import json; print(json.load(open("skills/easy-github/manifest.json"))["version"])'
```

If `main` is older than 0.3.1, run `git fetch origin refs/pull/4/head` and `git switch --detach FETCH_HEAD` in this fresh checkout. Recheck the version. With 0.3.1 or later, run the command for your app from the table above.

- **Codex** defaults to `~/.codex/skills/easy-github/` or `$CODEX_HOME/skills/easy-github/`. The installer with `--try-it` also checks for a shared installation in `~/.agents/skills/easy-github/` and reuses it if present.
- **Claude Code** uses `~/.claude/skills/easy-github/`. See [Claude Code Skills](https://code.claude.com/docs/en/skills).
- **Another tool** needs its own verified Skill location. Specify the full destination, including `easy-github`.

```bash
python3 scripts/install_skill.py --dest /absolute/path/to/skills/easy-github --try-it
```

With `--try-it`, the installer can reuse an identical installation or link. It verifies the official manifest and files before upgrading a recognized, unchanged 0.1.2, 0.1.3, 0.1.4, 0.2.0 or 0.3.0 directory. It never upgrades through a Skill link. Without `--try-it`, it only installs or verifies files at the specified location.

### From an archive or an existing installation

[dist/easy-github.skill](../dist/easy-github.skill) is a ZIP archive. Rename a copy to `.zip` if needed. Extract the entire `easy-github/` folder into an unused Skill location. Keep projects, logs and credentials outside it.

From the installed `easy-github/` directory, run `python3 scripts/try_it.py` for a temporary self-test. Look for `status=passed`. Return to your project folder to start working.

## If installation stops

- **Multiple installations, a broken link or different files** — Keep them in place. Check paths and differences before choosing which copy to keep.
- **Upgrade failed or unsupported** — Inspect the reported paths, including any `previous_path`, and check whether the old version was restored before retrying.
- **Self-test failed** — Check the installation path and error. A first installation may still be present. Correct the reported problem before rerunning the command.

## Uninstall

Remove only the installed `easy-github/` directory reported by the installer. For a symbolic link, remove just the link. Keep your original project, history, drafts and exports.
