# Install Easy GitHub

[English](installation.md) | [简体中文](zh-CN/installation.md)

## Let your coding assistant install it

Copy the [first message in the README](../README.md#try-it-for-the-first-time) into Codex or Claude Code on your computer. An example is enough to get started. You can try it before you have a project or a GitHub account.

If the Skill is already installed, try `$easy-github Show me the example` in Codex or `/easy-github Show me the example` in Claude Code.

### Steps for the assistant

1. Identify the current app. Check for macOS or Linux, Git 2.31 or later, and Python 3.11 or later. If a requirement is missing, explain the one next step in the user's language. Ask before changing system software. No extra coding CLI, `gh`, sign-in or access to the user's project is needed.
2. Use a fresh temporary checkout of [the public repository](https://github.com/ai-shifu/easy-github) outside the user's projects. Check for an existing Skill first. Preserve custom installations and links. Never install a second copy to get around a mismatch.
3. In that checkout, run **one** command for the current app. Use a suitable Python interpreter if `python3` is too old.

   | App | Install and run the example |
   |---|---|
   | Codex | `python3 scripts/install_skill.py --target codex --try-it` |
   | Claude Code | `python3 scripts/install_skill.py --target claude --try-it` |

4. Report the actual outcome in plain language. `installed` or `unchanged` verifies the files. Only `example.status=passed` verifies the local example. Show the original, delivered and draft titles. This is a local simulation. If the app does not list the Skill yet, ask the user to open a new session and give the corresponding example prompt above. Clean up only the temporary checkout you created.

For Codex, `--try-it` also checks `~/.agents/skills/easy-github`. It can reuse an identical shared installation, including a link to an identical folder. It stops if there are competing copies, a broken link, or different files. Keep the existing files until the user chooses how to proceed.

## Manual installation

### Requirements

| Usage | Requirements |
|---|---|
| Local code management | macOS/Linux, Python 3.11 or newer, Git 2.31 or newer, and a local Git project with at least one commit |
| Using the Skill in an AI tool | A tool that supports local Skills, such as Codex or Claude Code |
| Optional external CLI runner | The Codex, Claude Code, or Copilot CLI you want to invoke, already installed and working |
| GitHub test-repository integration | An authenticated `gh` CLI and a target test repository that meets the adapter's restrictions |

The program uses `fcntl` for state locking and does not support native Windows. No additional Python runtime dependencies are required. CI tests Python 3.11 and 3.13. Use a UTF-8 terminal and locale so non-ASCII paths and arguments are passed correctly.

### Install from the repository

Clone the default `main` branch:

```bash
git clone https://github.com/ai-shifu/easy-github.git
cd easy-github
```

### Codex

```bash
python3 scripts/install_skill.py --target codex
```

The default destination is `~/.codex/skills/easy-github/`. If `CODEX_HOME` is set, the installer uses its `skills/easy-github/` directory instead. The installer reports the actual destination.

Invoke `$easy-github` in Codex:

```text
Use $easy-github to check this project's code collaboration state. Do not change application code yet.
```

### Claude Code

```bash
python3 scripts/install_skill.py --target claude
```

The destination is `~/.claude/skills/easy-github/`. In Claude Code, use:

```text
/easy-github Help me prepare an isolated workspace for this change.
```

See the [official Claude Code documentation](https://code.claude.com/docs/en/skills) for its Skill location and invocation syntax. The Skill can manage work directly inside Claude Code. Authentication and availability of the optional runner still depend on your local environment.

### Custom directory

`--dest` specifies the final Skill directory, not its parent:

```bash
python3 scripts/install_skill.py --dest /absolute/path/to/skills/easy-github
```

For another tool that supports Skills, first check its installation directory and invocation syntax. Support for launching a coding CLI through the runner does not mean its native Skill has been installed.

The installer validates the packaged files. If the destination already contains an identical installation, it makes no changes. If the contents differ, it stops to avoid overwriting your edits. Before upgrading, back up or move the old installation, then install the new version. Keep project state and workspaces outside the installation directory; do not overwrite or relocate them with the Skill.

### Install the archive manually

The repository provides [dist/easy-github.skill](../dist/easy-github.skill). It is a ZIP archive with a single top-level `easy-github/` folder.

1. Download and extract the archive. If your archive tool does not recognize the extension, rename a copy to `.zip` first.
2. Copy the entire `easy-github/` folder into your tool's Skills directory.
3. Confirm that it contains `SKILL.md`, `scripts/`, `references/`, `manifest.json`, and `LICENSE`.

Do not copy only `SKILL.md`, or place an existing project's state repository, logs, or credentials inside the Skill directory.

## Verify the installation

From the installed Skill directory, run the example with no project open:

```bash
python3 scripts/try_it.py
```

A successful result shows `"status": "passed"`, `Hello`, `Welcome` and `Draft`. The script creates a temporary local Git project, simulates edits, verifies the saved version and removes its temporary files. It does not run a model or contact GitHub.

Open your own project when ready. The Skill can find the standard project folder and existing task directories. If you used a custom state directory, mention it when reopening the source project. See the [local workflow](../skills/easy-github/references/workflow.md) for details.

## Uninstall

Once you no longer need the installation, delete the `easy-github/` folder reported by the installer. Do not delete project state directories or their workspaces. Uninstalling the Skill does not mean those changes have been accepted or backed up.
