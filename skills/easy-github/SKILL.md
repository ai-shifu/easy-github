---
name: easy-github
license: MIT
description: Try edits in a copy of any local project folder, save versions, preview results and restore an earlier draft. Use for requests like 保留原件, 留一版, 看看上次的修改 or 恢复上一版, and for explicit team handoffs, reviews and test PRs. Business coding stays with the user's tool. GitHub writes support private test repositories only.
---

# Easy GitHub

English | [简体中文](references/zh-CN/skill.md)

Speak the user's language. Preserve machine identifiers, paths, commands and user content exactly. Use ordinary words for results. Keep technical details and IDs out of the way unless requested. English is the maintained source. Follow the linked translation when useful.

Resolve scripts from the **directory containing this SKILL.md** and call them by absolute path. Keep state, drafts and evidence outside the installation. Requirements are macOS or Linux, Python 3.11+, Git 2.31+ and a UTF-8 locale. Explain a missing prerequisite without silently installing other software.

## First conversation

- For a bare invocation, “try it” or “show me how”, run `python3 "<skill-directory>/scripts/try_it.py"`. Only report success on exit zero with `status=passed`. Explain the simulated edits in a temporary folder. The original stayed `Hello`, the saved version (`delivered`) restored to `Welcome` and the backup restored to `Draft`. No user project, GitHub account or extra AI was needed. The example cleaned up. Offer one next message such as “Try a new homepage heading in a copy.”
- For a concrete task, skip the demo. Use the current folder and coding tool. Read [local versions](references/local.md) and run `inspect`. Use an existing task when the user wants to continue. A new task starts from files on disk, including changes the user saved without committing. Never require Git setup in the original folder.
- For “save a version”, “show me” or “go back”, use local `save`, `preview` or `restore`. Give a clickable local preview. Before restoring, identify the exact saved version by name or position in this task. Report where the earlier draft was kept and verify the new draft. A personal save stays on this computer.
- Ask only for missing information. Reuse the task title, tool, latest attempt and paths the manager can find. Let the coding tool edit only the returned workspace. Do not make the user move files, open a terminal or repeat their request elsewhere.

## Explicit team handoffs

For team work, read the [team workflow](references/workflow.md) and run `newgit.py locate` first. Keep committed team baselines separate from personal copies. Never treat a local save as a request to send, approve or publish anything.

| User intent | Management action |
|---|---|
| “Start a team task” | `start`; hand the returned isolated directory to the chosen coding tool |
| “Deliver these changes for review” | Confirm external writers have stopped, then `submit` to freeze a delivery |
| “Show the changes and whether they work together” | `review`; present behavior changes, checks, and decisions needed |
| “Try these together before either is accepted” | `review --onto-delivery`; produce a combination preview only |
| “Handle this conflict” | `update`; give the new directory and conflict context to the external AI, then deliver and review the repair |
| “Send this version to GitHub for review” | Read the [GitHub integration](references/github.md); verify authorization, repository scope, and exact versions before publishing a PR or COMMENT |
| “Accept this version” | Establish the exact candidate and destination; local `accept` updates only the isolated state store, not the source project or remote |

If the user is already coding in a tool, hand over the directory returned by the manager; another model invocation is unnecessary. Only when an external CLI must be launched, read the [coding-tool integration](references/coders.md) and use the bundled `coders.py`. The core manager does not write business code; external coding tools perform repairs and tests.

## Keep handoffs trustworthy

- `owner`, `tool`, and `reviewer` are labels. `reviewer` identifies the intended recipient of review material, not proof that the person has reviewed it. Do not invent human approval by entering another name.
- `--handoff` declares that external tools have stopped writing; it does not stop them. Use returned work IDs, attempts, directories, and SHAs exactly as provided. A new attempt preserves the old directory; the old attempt cannot deliver as the new one.
- Run checks against the review's exact candidate SHA before recording `check`. An AI's description or a successful CLI exit cannot replace code and execution evidence.
- `ready` means a candidate is available for review. Local acceptance requires valid human confirmation of that specific review. A new revision, changed baseline, or started repair invalidates old confirmation. Do not ask again when existing authorization still matches.
- A `preview_only` review cannot be accepted. When a pending dependency changes, explicitly select its new version and repeat repair and review. Once the dependency is in team history, follow the local workflow to prepare a new candidate; an old preview never becomes approval.
- Never proactively merge `main`. This package offers no GitHub merge or APPROVE operation. “Send for review” does not mean “accept.” Use current session authorization for remote writes, not permission from a past experiment.
- Preserve failures honestly. When the user chooses another tool, retain the earlier attempt and delivery and record the replacement tool's actual execution. Do not use simulated output to report success.

## Report outcomes to people

Use clear states such as “in progress,” “delivered,” “needs changes,” “ready for review,” and “accepted at the specified destination,” translated into the user's language. Lead with behavior changes and decisions needed, then provide relevant diffs, check evidence, and PR links. Distinguish program facts, AI suggestions, and human decisions.

Read back `history` after local changes and `status` after team changes. A demo or a read-only lookup needs no further action. After remote operations, also read back the PR, head/base, and review records. Report PR creation, CI success, AI review, and human approval separately. If a conflict or tool failure stops progress, explain which work is preserved and what input is needed next.

This prototype supports personal copies of ordinary folders and team workflows based on local Git repositories. The GitHub adapter is limited to private `newgit-integration-*` test repositories on `github.com`. There is no automatic remote sync or production identity system. Existing state uses absolute paths and worktree associations. Keep it in place and out of the Skill bundle.
