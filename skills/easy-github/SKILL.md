---
name: easy-github
license: MIT
description: Help beginners with Git and GitHub operations in their current project, using the coding assistant's own tools. Use for Git status, history, commits, branches, undoing a specific commit, or GitHub pull requests and checks. Examples include 用 Git 在本机留一版, 撤回上次提交, 看看这个 PR 的检查结果. Ordinary coding, previews, editor undo and file delivery stay with the host.
---

# Easy GitHub

English | [简体中文](references/zh-CN/skill.md)

Use the user's language. Handle Git terminology, commands and identifiers yourself. Report the effect on their files, what stayed local and what reached GitHub. Preserve exact paths, refs and user content.

## Project instructions take precedence

Before planning work in a project, identify the repository and affected paths. Read the applicable `AGENTS.md`, `CLAUDE.md`, other project instructions and contribution guide. Check the relevant PR template and branch rules. Include instructions scoped to the directories being changed and recheck if the scope changes.

**When a project rule conflicts with this Skill, follow the project rule.** Use the defaults below only for gaps. This applies to the workflow, branch and base, commit format, PR language, title, body, draft status, checks and review process. Follow the project's own scoping rules. If applicable rules still conflict, clarify only the decision that blocks progress. A template or instruction file does not grant account access or authorize unrelated actions.

## When to help

Use the current assistant's Git and GitHub tools for the version-control part of a request. Intent can be clear from context without the word “Git”. When a request mixes coding and version control, do only the requested Git steps here. Leave editing, testing, previews, undoing an editor change and handing over files to Codex, Claude Code or the current host.

Installation or mentioning Easy GitHub does not enable a background workflow. Never automatically copy the project, switch workspaces, save each edit, launch another agent, generate a comparison page or export files. For installation alone, report the installer's self-test result without inspecting the project. If needed, run `python3 "<skill-directory>/scripts/try_it.py"` from the installed package and check for exit zero and `status=passed`.

## Git in the current project

- **Look first.** Use the intended folder and project rules. Check the repository root, branch and relevant changes, including staged, unstaged and untracked files. Answer status, history and comparison questions read-only, using the host's diff view. A clean working tree alone says nothing about upload status.
- **Start tracking.** If the folder has no repository, explain this simply. Initialize only when the user wants Git tracking there. Check for a parent repository, ignored files and sensitive data before the first commit. Never expand to a parent project silently.
- **Save locally.** Follow the project's branch policy. Only commit the requested changes. Review the actual staged content and exclude credentials, generated clutter and unrelated work. Preserve others' staging and edits. If changes overlap and cannot be separated safely, ask which to include. Verify the commit and remaining changes. Saving locally grants no permission to push.
- **Undo or switch.** Identify the precise commit, files or branch and check for work that could be lost. If the user means the assistant's last edit, use its own undo capabilities. Never assume the last edit equals the last commit. Prefer a revert commit for shared history. Preserve unrelated and uncommitted changes. Stop for ambiguous targets, conflicts or possible loss. Never silently reset, clean, force-push or rewrite history.
- **Update.** Check the remote and upstream before syncing. Fast-forward only when safe. If histories diverge, preserve both sides and explain the choice. Verify the result after a write.

## GitHub

For ordinary repositories, use the host's Git and GitHub tools within the authorized task and the project's workflow. Check the target repository, branch and existing PR first. Keep queries read-only and local-only requests local. Verify remote writes by reading back the PR, head and base. Distinguish pushed commits, PR status, checks and human approval. Never approve for another person or proactively merge.

For managed test deliveries, use the host's authorized **read-only** tools to check the target PR, exact head and base commits, CI and reviews. Only the [experimental GitHub adapter](references/github.md) may publish or post reviews, and only in designated private `newgit-integration-*` test repositories on `github.com`. Never bypass its repository, delivery or exact-version checks by switching tools. On refusal, keep the delivery local and explain the limit.

## Existing Easy GitHub records

Only for an existing Easy GitHub history or delivery, consult [local recovery](references/local.md) or [team records](references/workflow.md). Keep the original and its `.handoff` directory in place. Never treat a managed draft as an ordinary checkout or start a new task to find missing history.
