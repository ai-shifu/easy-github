# Local copies, saved versions and recovery

English | [简体中文](zh-CN/local.md) · [Skill instructions](../SKILL.md)

Use this path for personal work in ordinary folders and Git projects, including those with uncommitted changes or no commits. Run the bundled commands yourself. Replace placeholders with exact values from successful JSON results. Resolve the Skill directory from `SKILL.md`. Keep paths and IDs out of conversational instructions.

## Choose the right files

Use the open project folder unless the user named another. An original subfolder is a selection in its own right. A managed draft has one history for the entire draft. On `draft_subfolder`, explain this scope and offer to open the full draft or start from the corresponding original subfolder. Never broaden the selection silently. Ask for the project folder only if it is missing or ambiguous. Only files already saved to disk can be copied.

```bash
python3 "<skill-directory>/scripts/local.py" --source "<folder>" inspect
```

- This reads the selection without initializing it. Stop here for a file-list request. Check `files`, `bytes` and `excluded`. Flag unexpected scope or important omissions. Give a detailed list only on request. Verify any content the user specifically mentioned. Pause for an unexpected scope, sensitive contents or a missing required file.
- Selection includes new and modified files as they exist on disk. Deleted files stay deleted. It retains regular `.gitignore` rule files and applies rules within the selection. Common credential names, logs, tool state, caches, links, Git metadata, nested repositories and special files are skipped. Name checks cannot detect every secret. Never upload a preview or a history directory.
- To resume, inspect the original folder or current draft. Use the open draft's `work_id` or find the matching title in `tasks` and use its `id`. Local tasks have `saved_versions`, even when zero. For a clear match use `history` below, even in a new session. Offer a choice of titles only when needed. Team deliveries use the [team workflow](workflow.md). Never initialize to answer a question about missing work.
- For a new task, the default history location is beside the selected folder, outside an enclosing Git project. Keep the returned `state` and source in place. For a known custom location, pass `--state "<state>"` before each subcommand. Keep it outside the source, its repository and the installation. If the host needs permission to write to this new folder, explain why. Never switch to editing the original.

## Start or resume

```bash
python3 "<skill-directory>/scripts/local.py" --source "<folder>" begin --fingerprint "<fingerprint>" --title "<task-title>" --tool "<current-tool>"
python3 "<skill-directory>/scripts/local.py" --source "<folder>" history --work "<id>"
```

For a new edit through the Skill, use `begin` from the original folder. Do not require a separate request to create the copy. Pass the `fingerprint` from `inspect`. The `begin` command records the starting files as version 1 and returns the `id` for `--work`. On `folder_changed`, inspect again and reassess the selection. A new task uses the current files. An existing draft stays independent of later source edits.

## Protect the starting point of each edit

Only for an actual edit, once per round of user-directed changes, including the first. Confirm external writers have stopped. Read `history` for this task and check its workspace, scope and omissions. Use its current `attempt` and `fingerprint`.

```bash
python3 "<skill-directory>/scripts/local.py" --source "<folder>" before-edit --work "<id>" --attempt <attempt> --fingerprint "<fingerprint>" --handoff
```

- The command verifies a matching stored version or records the current selected files in Git as a `checkpoint`. It remembers the exact starting version for this round. No name or user action is required.
- Require `status=protected` and a matching version fingerprint before handing the returned `workspace` to the coding tool. Pass the user's existing request through. Keep all edits and tests there. On `draft_changed`, recheck the draft and resolve unexpected changes first. If protection fails, do not start editing.
- Do not run this step for a lookup, save, restore or export. It records a new edit boundary. It cannot protect excluded files or monitor other editors.

## Finish each edit with a preview

```bash
python3 "<skill-directory>/scripts/local.py" --source "<folder>" edited --work "<id>" --attempt <attempt> --lang en
```

Once the coding tool stops writing, run this as the last step of every edit, even when the user did not ask to see it. Each call reads the current draft and creates a new private snapshot. This is assistant-driven. Changes in an unrelated editor are not watched. Save and restore already return a new `preview`. Link that file as a static file comparison. For the actual result rely on the coding tool’s checks. Retain the result's `fingerprint` and `attempt` for export. On `preview_error` the action already succeeded. Retry only the preview.

## Save, compare and restore

```bash
python3 "<skill-directory>/scripts/local.py" --source "<folder>" save --work "<id>" --attempt <attempt> --label "<short-title>" --handoff
python3 "<skill-directory>/scripts/local.py" --source "<folder>" preview --work "<id>" --lang en
python3 "<skill-directory>/scripts/local.py" --source "<folder>" restore --work "<id>" --attempt <attempt> --version "<version-id>" --handoff
```

- To undo the last edit, read `history` again and use the exact `before_edit` ID from this task. If it is already in `draft_matches`, the selected files match the starting point. If missing or ambiguous, compare available versions and clarify only if necessary. A successful restore clears this pointer. To undo the restore, use its `backup`.
- Use the user's label or a short description of the change. Before saving or restoring, verify writers have stopped, check the current attempt and relevant omissions. Only then declare `--handoff`. The flag does not stop writers. Saving stays local.
- Present `versions` in returned order, starting with 1. Use labels, time, results and `draft_matches` to distinguish the starting copy, named saves, automatic checkpoints, backups and working draft. The last item, `draft`, is live. Its number can change. Use the exact ID of a stored version in this task for restoration. Clarify ambiguous matches without asking for internal IDs.
- Link the returned `preview` file. Pass `--lang zh-CN` to edited, save, restore and preview for Chinese. Optionally select a saved version via `--version "<version-id>"`. The private page compares snapshots at generation time. It shows UTF-8 text and static HTML with scripts and external resources disabled. At most 500 files per version are listed. Content has a 256 KiB per-file and shared 4 MiB budget. Binary and oversized files can appear by name only. Generate another preview after edits.
- Restore first saves a `backup`, then opens a new `workspace`. Keep the old directory intact, including excluded files. Continue only in the new draft. Reread `history` from the original folder or new workspace after each change. Verify the target appears in `draft_matches` and the backup is listed. If interrupted, check history before retrying. Report which files are safe and how to recover the backup. Never replace or publish the original in this workflow.

## Take the result with you

```bash
python3 "<skill-directory>/scripts/local.py" --source "<folder>" export --work "<id>" --version "<saved-version-id>"
python3 "<skill-directory>/scripts/local.py" --source "<folder>" export --work "<id>" --version draft --attempt <attempt> --fingerprint "<fingerprint>" --handoff
```

Choose the exact version in this task. A saved version, original or backup exports directly without restoring it. For the current draft, stop writers and use the attempt and fingerprint from the preview the user chose. If the intended version is unclear or the draft has changed, show a new preview and settle the choice first. Never silently substitute a newer draft. Check file scope, including private data and exclusions. Export includes all selected files, even those too large to display.

The default is a new folder under `~/Easy GitHub/Exports`, adding a number if needed. For a requested location append `--dest "<absolute-path-to-new-folder>"`. Never overwrite, publish, or include history. Verify `status=exported`, `files` and `destination`. Link the folder and `entrypoint` if present. Explain how to use the exported files. To resume with history, reopen the original project. An export is independent. Some projects need dependencies or a server.
