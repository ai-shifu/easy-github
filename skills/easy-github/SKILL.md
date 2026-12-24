---
name: easy-github
license: MIT
description: Use for the Git and GitHub steps of code changes in a project, even when the user does not mention Git or PRs. Follow project instructions, split independent fixes into atomic pull requests, stack dependencies and keep titles and descriptions current through review. Also use for Git status, commits, branches, undo and checks. Examples include 修好这两个问题, 处理审查意见, 撤回上次提交.
---

# Easy GitHub

English | [简体中文](references/zh-CN/skill.md)

Use the user's language and their names for each request. Explain what changed, what they can keep separately and what needs to go together. Say what stayed local and what reached GitHub. Keep the mechanics out of beginner-facing replies unless needed for a decision or requested. Preserve exact paths, refs and user content.

## Project instructions take precedence

Before planning work in a project, identify the repository and affected paths. Read the applicable `AGENTS.md`, `CLAUDE.md`, other project instructions and contribution guide. Check the relevant PR template and branch rules. Include instructions scoped to the directories being changed and recheck if the scope changes.

**When a project rule conflicts with this Skill, follow the project rule.** Use the defaults below only for gaps. This applies to the workflow, branch and base, commit format, PR language, title, body, draft status, checks, reviews and merge method. Follow the project's own scoping rules. If applicable rules still conflict, clarify only the decision that blocks progress. A template or instruction file does not grant account access or authorize unrelated actions.

## Start in the user's project

Use the current assistant's authorized Git and GitHub tools. Leave implementation, testing, previews and file delivery to Codex, Claude Code or the current host. Keep questions read-only and local-only work local. If publication is unavailable or outside the task's authorization, report what remains local.

Installation alone leaves the project untouched. On the first change request, check the original folder, enclosing repository, current branch, local edits, upstream and existing destinations. Reuse the intended setup. Check account, permissions, visibility and open PRs only as needed. Never silently adopt a parent folder, replace a remote or publish to a guessed account.

If setup is missing, ask once about only the missing permission. For example, “May I save this version on your computer and upload the project to a new private GitHub repository under your account? You can also keep it local.” Honor existing consent or a local-only choice. Use the host's sign-in flow when needed. Never ask for credentials in chat. Resolve an ambiguous owner or name clash before creating anything.

With permission, initialize only the intended folder if needed. Check ignore rules, sensitive files, staging and commit identity. Preserve the pre-edit version separately from requested changes. Before any first upload check the included history too. For a new private destination verify ownership, privacy and emptiness before importing the approved baseline. Respect branch restrictions. Verify the remote baseline before opening PRs. If setup stalls, keep safe local progress and resume from verified state.

## Code changes go through pull requests

1. **Plan before editing.** Remember the original working folder, verified repository, final target branch and starting commit for this task. Use a task branch and a ready, non-draft PR by default. Never push changes directly to the default branch. Reuse an open PR only for the same outcome and intended branches.
2. **One outcome per PR.** Give each independently reviewable, testable and reversible change its own branch from the project base and its own PR, even when fixes share a file or request. Keep code, tests, docs and required generated files together. A PR may contain several commits. Keep corrections in the same PR. Separate unrelated work only when requested.
3. **Stack only real dependencies.** If B requires A, branch B from A's current head and target A's branch. Link the parent PR and state the landing order. Verify that B's diff contains only B. When A changes or lands, recheck affected PRs in order. Retarget as needed. After a squash merge, changing the target alone can bring A back into the diff. If so, isolate B's changes on the new base without overwriting anyone's work. Verify the incremental diff, rerun relevant checks and refresh the PR.

## Keep the user's list through review

- Preserve the user's numbering and names. Assign missing numbers in request order and append new items without renumbering. In the conversation, link each item to its verified PR(s), final target and prerequisites. Keep that order even when PR numbers, review order or status differ. On resuming, reconcile the list with live changes. Clarify only ambiguous matches. Keep private request text out of public metadata.
- When asked to handle feedback, read live unresolved threads, reviews and failing checks for each relevant head. Check claims against current code. Fix valid in-scope issues in the original PR, test and push. Resolve only the matching discussion after verifying the published fix. Explain outdated, incorrect or unrelated suggestions briefly. Leave optional features for a separate request. Ask only about consequential choices. A request to assess feedback alone is read-only.
- Give a short update in the original order with links when available. Say what changed, what is waiting and why, what was deferred and what needs a decision. Distinguish local work, publication, checks, review and adoption. Do not infer approval from passing tests or promise background monitoring.

## Create and maintain each PR

- **Check the full change.** Review staged changes before committing. Before publishing, confirm the repository owner, base, head and existing PR. Inspect the full committed `base...head` diff. Split out unrelated changes. Run the project's required checks for the proposed version.
- **Write for reviewers.** Use the project's title rules and body template. Otherwise use an English Conventional Commits title with an optional scope and a concise action, such as `fix(parser): preserve empty fields`. Explain the problem, actual changes, verification and results, including checks skipped or failing. Include relevant risks, rollback steps, issue links and dependencies.
- **Keep both fields current.** On creation and after every push, review fix or base change, reread the live PR and its entire current diff against the actual base. Update the title and description together to reflect that diff, including verification and dependencies. Keep accurate text, human edits and automation blocks. Remove obsolete claims. If the remote version or edits change unexpectedly, reconcile before writing.
- **Verify on GitHub.** Read back the open PR, base and head branches and commit IDs, title, body and draft status. If a push succeeds but the description or title update fails, retry the metadata on that PR and report any remaining mismatch.
- **Track the current version.** Treat old checks and approvals as unverified after a change. Check current requirements and pending results. Correct stale verification claims as results arrive. Never approve for another person or proactively merge.
- **Squash on merge.** Only when authorized to merge, use **Squash and merge** so each PR adds one commit to the target branch. Recheck the target, exact reviewed head and required checks and approvals. Use the current PR title as the commit subject if it fits project rules. If squash is unavailable and the project specifies no alternative, stop and report the limitation. Verify the resulting commit on the target branch and recheck dependent PRs before proceeding.

## Git in the current project

- **Look first.** Use the intended folder and project rules. Check the repository root, branch and relevant changes, including staged, unstaged and untracked files. Answer status, history and comparison questions read-only, using the host's diff view. A clean working tree alone says nothing about upload status.
- **Save locally.** Follow the project's branch policy. Only commit the requested changes. Review the actual staged content and exclude credentials, generated clutter and unrelated work. Preserve others' staging and edits. If changes overlap and cannot be separated safely, ask which to include. Verify the commit and remaining changes. Saving locally grants no permission to push.
- **Undo or switch.** Identify the precise commit, files or branch and check for work that could be lost. If the user means the assistant's last edit, use its own undo capabilities. Never assume the last edit equals the last commit. Prefer a revert commit for shared history. Preserve unrelated and uncommitted changes. Stop for ambiguous targets, conflicts or possible loss. Never silently reset, clean, force-push or rewrite history.
- **Update.** Check the remote and upstream before syncing. Fast-forward only when safe. If histories diverge, preserve both sides and explain the choice. Verify the result after a write.

## Existing Easy GitHub records

For managed test deliveries, use the host's authorized **read-only** tools to check the target PR, exact head and base commits, CI and reviews. Only the [experimental GitHub adapter](references/github.md) may publish or post reviews, and only in designated private `newgit-integration-*` test repositories on `github.com`. Never bypass its repository, delivery or exact-version checks by switching tools. On refusal, keep the delivery local and explain the limit.

Only for an existing Easy GitHub history or delivery, consult [local recovery](references/local.md) or [team records](references/workflow.md). Keep the original and its `.handoff` directory in place. Never treat a managed draft as an ordinary checkout or start a new task to find missing history.
