# Everyday Git and GitHub requests

[English](examples.md) | [简体中文](zh-CN/examples.md)

After [installation](../README.md#install), keep using your coding assistant as usual. Project instructions override these defaults, including the target branch, PR language and draft status.

## From a request to a pull request

- **“Fix both issues.”** If either fix can ship and be reverted on its own, the assistant opens two independent PRs. Each includes its own tests. Sharing a file or a deadline does not create a dependency.
- **“The second fix needs the first one.”** The assistant starts the second branch from the first and targets the first branch in its PR. Reviewers see only the extra change. The assistant links the PRs and explains which goes first. After the first lands, it rechecks the second PR against the new base.
- **“Address the review feedback.”** A correction to the same fix stays in the original PR. After pushing, the assistant rereads the full diff, updates the title and description, preserves reviewer notes and verifies the result. Checks on an earlier version cannot establish that the new one passed.
- **“What is holding up this PR?”** The assistant checks the latest version on GitHub, failed checks and open review feedback. Passing tests and human approval are separate.

## Local Git requests

- **“Start tracking this folder with Git. Keep it local.”** The assistant checks whether this folder already belongs to a repository and what a first commit would include. It flags sensitive files and unclear scope.
- **“Save just this fix. Leave my other changes alone.”** The assistant checks the changes, including anything already selected for a commit. If two edits are mixed together, it clarifies what to keep.
- **“What would I lose if I switched branches?”** The assistant checks without switching. Ask to switch when you're ready.
- **“Undo the commit I shared yesterday.”** The assistant identifies that change and checks for later work. A new commit can reverse the change without rewriting shared history. It stays local until sent.

For work saved by an earlier Easy GitHub installation, keep the original folder and its `.handoff` history together. Ask the assistant to [find that saved version](../skills/easy-github/references/local.md).
