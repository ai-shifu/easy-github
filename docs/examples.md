# Everyday requests

[English](examples.md) | [简体中文](zh-CN/examples.md)

After [installation](installation.md), save your files and open the project folder in your assistant. Tell it what you want to change. You can add **“Use Easy GitHub to work in a copy and keep my original.”** Your coding tool makes the changes. Easy GitHub uses Git to keep local versions.

## Work on your project

| What you can say | What happens |
|---|---|
| “What would go into the copy?” | The assistant checks the folder and reports what it would include and skip. Nothing is copied yet. |
| “Try that change. Show me what changed.” | The tool works in a separate folder. A new copy starts from the files saved on your computer. |
| “Keep this one. Let’s try another change.” | The assistant saves a version locally. You can give it a name if you like. |
| “Undo the last change.” | The assistant identifies the earlier version, backs up the current draft and restores the version you chose in a fresh copy. |
| “Give me a folder with this version.” | The assistant exports a separate folder without the private version history. You can export a saved version directly and keep working on your draft. |
| “Pick up where I left off.” | Reopen the original folder, even in a new chat. If several tasks match, choose by name. |

Before the next edit through Easy GitHub, the assistant keeps a way back to the current draft. It does not monitor other editors. Use the latest comparison link to check file changes. Ask your coding tool to run any checks the project needs.

**To keep working**, leave the original and its separate `.handoff` history folder in place. **To take a copy**, use the export link. Each export gets a new folder under `~/Easy GitHub/Exports` by default. Common credential files, logs, caches and ignored files are skipped. Check for private content before sharing. Exporting publishes nothing.

## Work with others

Team tasks start from a version already recorded in Git. The assistant flags changes that have yet to be recorded. Personal saves stay local.

- **“Work on these tasks separately.”** Each task gets its own workspace.
- **“Prepare this for review.”** Once editing stops, the assistant records the exact files for review. Later edits leave that delivery intact.
- **“Check whether these changes work together.”** The assistant compares the deliveries without accepting either. If changes conflict, your coding tool can resolve them in a new workspace while keeping both originals. Check the revised version again.

A person must confirm the exact reviewed version and destination after checks pass. Acceptance updates only the local team version. The source project and GitHub stay unchanged.

## Send a change to GitHub for review

“Send this delivery to the test repository I specified for review. Give me the link and tell me which checks passed.”

GitHub writes require your permission. Easy GitHub currently supports only private test repositories on `github.com` with names starting with `newgit-integration-`. The assistant verifies the destination and exact starting version before creating or updating a pull request (PR). It reports automated checks, AI comments and human approval separately. It never approves on your behalf or merges changes.

[Local versions](../skills/easy-github/references/local.md) · [Team workflow](../skills/easy-github/references/workflow.md) · [GitHub limits](../skills/easy-github/references/github.md)
