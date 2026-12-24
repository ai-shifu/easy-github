# Everyday Git and GitHub requests

[English](examples.md) | [简体中文](zh-CN/examples.md)

After [installation](installation.md), keep using your coding assistant as usual. You can ask for a Git operation without knowing the command.

- **“Start tracking this folder with Git. Keep it local.”** The assistant checks whether this folder already belongs to a repository and what a first commit would include. It flags sensitive files and unclear scope.
- **“Save just this fix. Leave my other changes alone.”** The assistant checks the changes, including anything already selected for a commit. If two edits are mixed together, it clarifies what to keep.
- **“What would I lose if I switched branches?”** The assistant checks without switching. Ask to switch when you're ready.
- **“Undo the commit I shared yesterday.”** The assistant identifies that change and checks for later work. A new commit can reverse the change without rewriting shared history. It stays local until sent.
- **“What is holding up this PR?”** The assistant checks the latest version on GitHub, failed checks and open review feedback. Passing tests and human approval are separate.

For work saved by an earlier Easy GitHub installation, keep the original folder and its `.handoff` history together. Ask the assistant to [find that saved version](../skills/easy-github/references/local.md).
