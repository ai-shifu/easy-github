# Local copies, saved versions and recovery

English | [简体中文](zh-CN/local.md) · [Skill instructions](../SKILL.md)

Use this path for personal work, including ordinary folders, Git projects with unsaved history and folders with no commits. Run the bundled commands yourself. Replace placeholders with exact values from successful JSON results. Resolve the Skill directory from `SKILL.md`. Keep paths and IDs out of conversational instructions.

## Choose the right files

Use the open project folder unless the user named another. An original subfolder is a selection in its own right. A managed draft has one history for the entire draft. On `draft_subfolder`, explain this scope and offer to open the full draft or start from the corresponding original subfolder. Never broaden the selection silently. Ask for the project folder only if it is missing or ambiguous. Only files already saved to disk can be copied.

```bash
python3 "<skill-directory>/scripts/local.py" --source "<folder>" inspect
```

- This reads the selection without initializing it. Stop here for a file-list request. Check `files`, `bytes` and `excluded`. Summarize the scope and relevant omissions in everyday language. Check any user-specified content such as opening hours. Pause for an unexpected scope, sensitive contents or a missing required file.
- Selection includes new and modified files as they exist on disk. Deleted files stay deleted. It retains regular `.gitignore` rule files and applies rules within the selection. Common credential names, logs, tool state, caches, links, Git metadata, nested repositories and special files are skipped. Name checks cannot detect every secret. Never upload a preview or a history directory.
- Reopen the original folder or current draft to resume. Match `work_id` or a task title in `tasks`. Local tasks have `saved_versions`, even when zero. For a clear match use `history` below, even in a new session. Offer a choice of titles only when needed. Team deliveries use the [team workflow](workflow.md). Never initialize to answer a question about missing work.
- For a new task, the default history location is beside the selected folder, outside an enclosing Git project. Keep the returned `state` and source in place. For a known custom location, pass `--state "<state>"` before each subcommand. Keep it outside the source, its repository and the installation. If the host needs permission to write to this new folder, explain why. Never switch to editing the original.

## Start or resume

```bash
python3 "<skill-directory>/scripts/local.py" --source "<folder>" begin --fingerprint "<fingerprint>" --title "<task-title>" --tool "<current-tool>"
python3 "<skill-directory>/scripts/local.py" --source "<folder>" history --work "<id>"
```

Use `begin` only for a requested new copy, from the original folder. It records the starting files as version 1. On `folder_changed`, inspect again and reassess the selection. A new task uses the current files. An existing draft stays independent of later source edits.

Read back `history` before editing. Give the **current** `workspace` and the user's instructions to the current coding tool. Keep all edits and tests there. The manager never writes business code. Verify the actual result. Return a preview link for “show me”. For a running app, test it separately in the copy.

## Save, compare and restore

```bash
python3 "<skill-directory>/scripts/local.py" --source "<folder>" save --work "<id>" --attempt <attempt> --label "<short-title>" --handoff
python3 "<skill-directory>/scripts/local.py" --source "<folder>" preview --work "<id>" --lang en
python3 "<skill-directory>/scripts/local.py" --source "<folder>" restore --work "<id>" --attempt <attempt> --version "<version-id>" --handoff
```

- Use the user's label or a short description of the change. Before saving or restoring, verify writers have stopped, check the current attempt and relevant omissions. Only then declare `--handoff`. The flag does not stop writers. Saving stays local.
- Present `versions` in returned order, starting with 1. Use labels, time, results and `draft_matches` to distinguish the starting copy, saved versions, backups and working draft. The last item, `draft`, is live. Its number can change. Use the exact ID of a stored version in this task for restoration. Clarify ambiguous matches without asking for internal IDs.
- Link the returned `preview` file. Use `--lang zh-CN` for Chinese. Optionally select a saved version via `--version "<version-id>"`. The private page compares snapshots at generation time. It shows UTF-8 text and static HTML with scripts and external resources disabled. At most 500 files per version are listed. Content has a 256 KiB per-file and shared 4 MiB budget. Binary and oversized files can appear by name only. Generate another preview after edits.
- Restore first saves a `backup`, then opens a new `workspace`. Keep the old directory intact, including excluded files. Continue only in the new draft. Reread `history` from the original folder or new workspace after each change. Verify the target appears in `draft_matches` and the backup is listed. If interrupted, check history before retrying. Report which files are safe and how to recover the backup. Never replace or publish the original in this workflow.
