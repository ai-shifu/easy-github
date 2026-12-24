# Recover an existing Easy GitHub draft

English | [简体中文](zh-CN/local.md) · [Skill instructions](../SKILL.md)

Use this only for work already stored by Easy GitHub. For an ordinary project use the host's Git tools. Keep the original folder, drafts and history in place. Never initialize a replacement or run Git writes inside a managed draft.

## Find the version

Run the installed `scripts/local.py` by absolute path from the directory containing `SKILL.md`. Use the original folder or current draft. If a custom history location is known, add `--state "<state>"` before the subcommand. Preserve IDs from successful JSON responses.

```bash
python3 "<skill-directory>/scripts/local.py" --source "<folder>" inspect
python3 "<skill-directory>/scripts/local.py" --source "<folder>" history --work "<id>"
```

- Stop if no matching history exists. Find the task by `work_id` or title in `tasks`. Local tasks have `saved_versions`, including zero. For a team record use [team history](workflow.md).
- Check the workspace, `versions`, `draft_matches` and `excluded`. Use the host to explain differences. Ask about ambiguous versions by name or time. For the last protected edit use the exact `before_edit` ID. If already in `draft_matches`, nothing needs restoring. Never infer a target from list position.
- A lookup ends here. Before recovery, verify the intended scope and that external writers have stopped. Only then declare `--handoff`. This flag cannot stop writers. A managed draft covers the whole task. Never silently broaden a subfolder request.

## Restore or retrieve files on request

```bash
python3 "<skill-directory>/scripts/local.py" --source "<folder>" restore --work "<id>" --attempt <attempt> --version "<version-id>" --handoff
python3 "<skill-directory>/scripts/local.py" --source "<folder>" export --work "<id>" --version "<version-id>"
python3 "<skill-directory>/scripts/local.py" --source "<folder>" export --work "<id>" --version draft --attempt <attempt> --fingerprint "<fingerprint>" --handoff
```

Choose only the requested action. Restore saves a `backup` and opens a new `workspace`. Read back `history` from the original or new workspace and verify the target in `draft_matches` and the backup in `versions`. The backup can undo a restore. Keep the previous workspace, including excluded files. On interruption or `preview_error`, check history before any retry.

To retrieve files separately, use the selected saved ID, or the exact attempt and fingerprint of the chosen draft. Stop if it changed. Verify `status=exported`, `files` and `destination`. Share the local path and note significant exclusions. The copy has no version history. Never overwrite the original or upload private files.
