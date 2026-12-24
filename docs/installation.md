# Install or update Easy GitHub

[English](installation.md) | [简体中文](zh-CN/installation.md)

Open Codex or Claude Code on Mac or Linux and send this message.

```text
Install or update Easy GitHub from https://github.com/ai-shifu/easy-github and run its self-test.
```

Installation leaves your project alone. Continue coding as usual. To preview the [PR workflow](examples.md), ask “Given the project rules, how would you split these changes into PRs? Just show me the plan.”

If the Skill doesn't appear, refresh the Skills list or open a new chat with the same project. Try `$easy-github Check Git status without changing anything.` in Codex or `/easy-github Check Git status without changing anything.` in Claude Code.

## Instructions for the assistant

1. Identify the app and existing installations. Check for macOS or Linux, Git 2.31+ and Python 3.11+. Use a suitable installed interpreter if `python3` is too old. Explain missing prerequisites in the user's language. The local workflow requires no `gh`, GitHub login or additional AI.
2. Download the default branch of the [official repository](https://github.com/ai-shifu/easy-github) into a fresh temporary folder outside the project. Only use another source or version when explicitly requested. Verify the manifest and destination, preserve customizations and handle version selection yourself.
3. Run one command from the temporary checkout root for the current app. Add `--lang zh-CN` for a Chinese first message.

   | App | Install or update and run the self-test |
   |---|---|
   | Codex | `python3 scripts/install_skill.py --target codex --try-it` |
   | Claude Code | `python3 scripts/install_skill.py --target claude --try-it` |

4. Check the exit code, `status` (`installed`, `upgraded` or `unchanged`) and `example.status=passed`. The self-test verifies a local Git commit, diff and restore in a temporary repository, then removes it. Verify discovery in this session separately. `host_discovery=codex_cli_verified` covers only a newly started Codex CLI. Claude Code, custom locations and inconclusive checks return `unverified`.
5. Briefly report installation and availability, and the next step if needed. Keep release numbers, internal paths and self-test data for troubleshooting or explicit questions. Installation alone never scans a project or starts a task. Return to the user's project for any accompanying work. Follow the [Skill instructions](../skills/easy-github/SKILL.md) only for Git or GitHub operations. Clean up only the temporary checkout you created.

## Manual installation

### From the repository

Use a UTF-8 terminal on macOS or Linux. Native Windows is unsupported. Automatic upgrades and file retrieval from older Easy GitHub history use Python's built-in `ctypes` and require `renameat2` on Linux or `renameatx_np` on macOS. No additional Python packages are required.

Download the repository outside your project and run the command for your app from the table above.

```bash
git clone https://github.com/ai-shifu/easy-github.git
cd easy-github
```

- **Codex** defaults to `~/.codex/skills/easy-github/` or `$CODEX_HOME/skills/easy-github/`. The installer with `--try-it` also checks for a shared installation in `~/.agents/skills/easy-github/` and reuses it if present.
- **Claude Code** uses `~/.claude/skills/easy-github/`. See [Claude Code Skills](https://code.claude.com/docs/en/skills).
- **Another tool** needs its own verified Skill location. Specify the full destination, including `easy-github`.

```bash
python3 scripts/install_skill.py --dest /absolute/path/to/skills/easy-github --try-it
```

With `--try-it`, the installer can reuse an identical installation or link. It verifies the official manifest and files before upgrading an unchanged installation of a recognized older release. It never upgrades through a Skill link. Without `--try-it`, it only installs or verifies files at the specified location.

### From an archive or an existing installation

[dist/easy-github.skill](../dist/easy-github.skill) is a ZIP archive. Rename a copy to `.zip` if needed. Extract the entire `easy-github/` folder into an unused Skill location. Keep projects, logs and credentials outside it.

From the installed `easy-github/` directory, run `python3 scripts/try_it.py` for a temporary self-test. Look for `status=passed`. Return to your project folder to start working.

## If installation stops

- **Multiple installations, a broken link or different files** — Keep them in place. Check paths and differences before choosing which copy to keep.
- **Upgrade failed or unsupported** — Inspect the reported paths, including any `previous_path`, and check whether the old version was restored before retrying.
- **Self-test failed** — Check the installation path and error. A first installation may still be present. Correct the reported problem before rerunning the command.

## Uninstall

Remove only the installed `easy-github/` directory reported by the installer. For a symbolic link, remove just the link. Keep your original project, history, drafts and exports.
