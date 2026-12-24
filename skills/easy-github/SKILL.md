---
name: easy-github
license: MIT
description: Use Git and GitHub in plain language for an existing project. Protect work before edits, compare or undo changes, resume a draft, export files, check PRs or prepare a review. Use for requests like 用 Easy GitHub, 保留原件, 刚才改了什么, 撤回这次修改, 继续上次的修改 or 看看审查进度. The user's coding tool edits the project. GitHub writes are limited to private test repositories.
---

# Easy GitHub

English | [简体中文](references/zh-CN/skill.md)

Speak the user's language. Preserve machine identifiers, paths, commands and user content exactly. Use ordinary words for results. Keep technical details and IDs out of the way unless requested. English is the maintained source. Follow the linked translation when useful.

Resolve scripts from the **directory containing this SKILL.md** and call them by absolute path. Keep state, drafts and evidence outside the installation. Requirements are macOS or Linux, Python 3.11+, Git 2.31+ and a UTF-8 locale. Explain a missing prerequisite without silently installing other software.

## Follow the user's intent

The user decides what to build. Their coding tool does the work. Handle Git and GitHub mechanics, preserve recoverable versions and explain the outcome. Use the request already in the conversation. Never invent requirements, choose product behavior, propose a sample task, or require a tutorial. Ask only when a missing decision affects the target, scope, conflicting changes or authorization.

- **Install only.** Do not scan or copy the project. If the installer did not run its self-test, run `python3 "<skill-directory>/scripts/try_it.py"` and require exit zero and `status=passed`. Report readiness briefly. Keep version numbers, paths and fixture data for diagnostics. Continue an accompanying work request without asking the user to repeat it.
- **Check only.** Use the open project or the folder the user named, never the installer checkout. If unclear, ask which existing project to use. For personal copies, read [local versions](references/local.md) and run `inspect` or `history`. For an existing Git repository or PR, use read-only Git or GitHub tools to check the requested changes, checks or reviews. A lookup needs no new copy, commit, push or comment. Surface relevant omissions or risks. List every file only on request.
- **Edit with protection.** Follow [local versions](references/local.md). For a new task, `begin` in the original folder creates a copy of files on disk, including uncommitted edits. For continuing work find the matching draft. Before **each** assisted edit, verify writers have stopped, read `history` and run `before-edit`. Proceed only on `status=protected`. Hand the returned `workspace` and unchanged user request to the coding tool. On failure leave the files alone and explain why.
- **Compare or undo.** After editing, run `edited`. Explain what changed and link the new file comparison. This static view cannot verify a running application. For “undo that edit”, resolve `history.before_edit` in the same task and restore that exact version. Never guess based on list position. A restore keeps the current draft as a backup. Use the fresh comparison returned by `save` or `restore`.
- **Take the files.** Use `export` for the chosen version or verified draft, without requiring a named save. Link the new folder and entry file if present. Mention relevant exclusions, private content and where to resume. A local copy, save, restore or export grants no permission to publish anything.

Handle paths, IDs, branch names and commands yourself. Keep local saves separate from GitHub. For a request outside the supported write scope, explain the limit and preserve the local work.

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

Read back `history` after local changes and `status` after team changes. A self-test or a read-only lookup needs no further action. After remote operations, also read back the PR, head/base, and review records. Report PR creation, CI success, AI review, and human approval separately. If a conflict or tool failure stops progress, explain which work is preserved and what input is needed next.

This prototype supports personal copies of ordinary folders and team workflows based on local Git repositories. The GitHub adapter is limited to private `newgit-integration-*` test repositories on `github.com`. There is no automatic remote sync or production identity system. Existing state uses absolute paths and worktree associations. Keep it in place and out of the Skill bundle.
