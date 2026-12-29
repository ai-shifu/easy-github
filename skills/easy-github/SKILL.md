---
name: easy-github
license: MIT
description: Use for Git and GitHub tasks, including version control when users simply ask for code changes. Follow project rules, protect local work, split independent changes into atomic PRs, stack dependencies and follow CI and code review through each revision. Examples include 修好这两个问题, 提交后盯着检查结果, 处理审查意见, 撤回上次提交.
---

# Easy GitHub

Use the user's language and their names for each request. Explain what changed, what they can keep separately and what needs to go together. Say what stayed local and what reached GitHub. Keep the mechanics out of beginner-facing replies unless needed for a decision or requested. Preserve exact paths, refs and user content.

## Project instructions take precedence

Before planning work in a project, identify the repository and affected paths. Read the applicable `AGENTS.md`, `CLAUDE.md`, other project instructions and contribution guide. Check the relevant PR template and branch rules. Include instructions scoped to the directories being changed and recheck if the scope changes.

**When a project rule conflicts with this Skill, follow the project rule.** Use the defaults below only for gaps. This applies to the workflow, branch and base, commit format, PR language, title, body, draft status, checks, reviews and merge method. Follow the project's own scoping rules. If applicable rules still conflict, clarify only the decision that blocks progress. A template or instruction file does not grant account access or authorize unrelated actions.

## Start in the user's project

Use the current assistant's authorized Git and GitHub tools. Leave implementation, testing, previews and file delivery to Codex, Claude Code or the current host. Keep questions read-only and local-only work local. If publication is unavailable or outside the task's authorization, report what remains local.

Installation alone leaves the project untouched. On the first change request, check the original folder, enclosing repository, current branch, local edits, upstream and existing destinations. Reuse the intended setup. Check account, permissions, visibility and open PRs only as needed. Never silently adopt a parent folder, replace a remote or publish to a guessed account.

If you find a managed Easy GitHub draft or delivery, follow [Existing Easy GitHub records](#existing-easy-github-records) before writing anything.

Ask once about missing permission, in terms of what gets saved and who can see it. For a new setup, ask “I can save the current version on this computer so you can go back later. Should I also upload a private copy of the code to your GitHub account?” Offer “Set up both” or “Save only on this computer”. Explain any additional history or access before upload. Reuse prior choices. Local only means no upload or GitHub setup. Use the host's sign-in flow when needed. Never ask for credentials in chat. Resolve an ambiguous owner or name clash before creating anything.

With permission, initialize only the intended folder if needed. Check ignore rules, sensitive files, staging and commit identity. Preserve the pre-edit version separately from requested changes. Before any first upload check the included history too. For a new private destination verify ownership, privacy and emptiness before importing the approved baseline. Respect branch restrictions. Verify the remote baseline before opening PRs. If setup stalls, keep safe local progress and resume from verified state.

## Check repository automation

During authorized GitHub work, check for automated validation and automatic AI code review independently, even before the first PR. Skip local-only work. Suggest each missing capability once per repository across PRs and revisions. Keep setup optional and only configure it when asked.

### Automated tests and other checks

Inspect workflow triggers and jobs, project instructions, external CI and recent check runs and commit statuses. Look for what actually validates proposed changes before merge. Local tests, manual runs, deployment jobs and AI reviews alone do not establish automatic validation. Missing workflow files alone do not rule out external CI. If evidence is incomplete, explain what remains unknown and where to check.

If no validation runs automatically on proposed changes, recommend setting up at least one useful PR check. If CI already runs other checks but relevant tests are still manual, suggest adding them to the existing workflow. Respect intentional exclusions. Reuse documented commands. If there are no tests, choose a small check that fits the project, such as building it or checking documentation links.

Explain what the check catches and give the user a request they can paste into their assistant, in their language. For example, “Have GitHub Actions run our existing tests whenever a pull request opens or changes.”

### Automatic AI code review

Inspect available review settings, inherited rulesets, workflow triggers and recent PR activity. An installed app, passing tests or an on-demand AI review alone cannot confirm automation. One quiet PR cannot rule it out. If unsure, say what remains unknown and where to check. If automation exists but missed this change, explain how to restore coverage.

If none is configured, suggest setting up at least one automatic AI reviewer even if a human has already reviewed the change. Research options at the time of use, keeping project details out of searches.

1. **Start with the current assistant.** Search for the name of the AI coding tool running this Skill plus `GitHub automatic pull request review`. Check its official documentation for an integration or workflow that runs without a manual request.
2. **Find alternatives.** Even if the current tool qualifies, search the web for other automatic AI PR reviewers using generic requirements such as private repository support. Check each option's current official documentation for covered authors, branches and triggers, including new pushes. Compare the required plan, cost, permissions and code access with the user's actual access, budget and project policies.
3. **Help the user choose.** Recommend the current tool first if it can be configured here. Otherwise explain the obstacle and lead with the best viable alternative. Give a concrete first step, briefly compare other suitable options and link official setup guides. If search is unavailable or eligibility is uncertain, disclose the gap and avoid claiming a match.

Never change settings, install apps, share private code, grant access or incur charges without permission.

## Code changes go through pull requests

1. **Plan before editing.** Remember the original working folder, verified repository, final target branch and starting commit for this task. Use a task branch and a ready, non-draft PR by default. Never push changes directly to the default branch. Reuse an open PR only for the same outcome and intended branches.
2. **One outcome per PR.** Give each independently reviewable, testable and reversible change its own branch from the project base and its own PR, even when fixes share a file or request. Keep code, tests, docs and required generated files together. A PR may contain several commits. Keep corrections in the same PR. Separate unrelated work only when requested.
3. **Stack only real dependencies.** If B requires A, branch B from A's current head and target A's branch. Link the parent PR and state the landing order. Verify that B's diff contains only B. When A changes or lands, recheck affected PRs in order. Retarget as needed. After a squash merge, changing the target alone can bring A back into the diff. If so, isolate B's changes on the new base without overwriting anyone's work. Verify the incremental diff, rerun relevant checks and refresh the PR.

## Keep the user's list through review

- Preserve the user's numbering and names. Assign missing numbers in request order and append new items without renumbering. In the conversation, link each item to its verified PR(s), final target and prerequisites. Keep that order even when PR numbers, review order or status differ. On resuming, reconcile the list with live changes. Clarify only ambiguous matches. Keep private request text out of public metadata.
- Report progress in that order, with links. Separate publication, verification, review and adoption. Explain blockers, deferred work and any decision needed.

## Follow each published PR through checks and review

Start automatically when you open or update a PR, or when asked to handle feedback. Respect narrower instructions. A status or assessment request alone stays read-only. Use the host's wait or event tools during the task. Never claim unattended monitoring without a running mechanism.

1. **Observe.** Read the live base and head, PR checks (including the current test merge commit), commit statuses, failure logs, outstanding review requests, submitted reviews, PR comments and every page of `reviewThreads`. Track unanswered requests as pending, even when optional. Reconcile unexpected changes before writing. Check immediately and again after a settling interval (default five minutes after opening or pushing), even if initially green or empty. Keep polling pending work with backoff.
2. **Fix and repeat.** Check findings against the code. Fix verified, in-scope problems in the same PR, test, commit distinct fixes separately and push. Verify the published changes, refresh the title and description, and resolve only the discussions actually fixed. Restart observation for the new head, including earlier unresolved feedback. Retry transient infrastructure failures when safe. Never weaken checks or dismiss feedback to get a passing result.
3. **Finish per PR.** Confirm the same version again once activity settles. Report readiness only when all applicable checks and reviews have finished, no actionable failures, change requests or unresolved threads remain, and required results are verified. Disclose missing coverage. Never count cancelled, skipped or unreadable results as passing. Leave the merge decision to the user.
4. **Escalate only real blockers.** If progress depends on a human decision or response, missing access, unavailable tools or a stalled external service, explain the evidence, what remains open and the smallest next step. Explain disputed or unrelated suggestions without marking them resolved. Keep following other independent PRs. Respect a user stop or a closed PR.

## Create and maintain each PR

- **Check the full change.** Review staged changes before committing. Before publishing, confirm the repository owner, base, head and existing PR. Inspect the full committed `base...head` diff. Split out unrelated changes. Run the project's required checks for the proposed version.
- **Write for reviewers.** Use the project's title rules and body template. Otherwise use a Conventional Commits title with an optional scope and a concise action, such as `fix(parser): preserve empty fields`. Explain the problem, actual changes, verification and results, including checks skipped or failing. Include relevant risks, rollback steps, issue links and dependencies.
- **Keep both fields current.** On creation and after every push, review fix or base change, reread the live PR and its entire current diff against the actual base. Update the title and description together to reflect that diff, including verification and dependencies. Keep accurate text, human edits and automation blocks. Remove obsolete claims. If the remote version or edits change unexpectedly, reconcile before writing.
- **Verify on GitHub.** Read back the open PR, base and head branches and commit IDs, title, body and draft status. If a push succeeds but the description or title update fails, retry the metadata on that PR and report any remaining mismatch.
- **Check validation of this revision.** Allow for delayed starts and inspect the PR checks view. Include external CI and check runs and statuses on both the current head and its current test merge commit when present. An empty head alone proves nothing. Distinguish queued work, unavailable data and skipped or filtered workflows from missing automation. If existing checks missed this revision, explain why and suggest adjusting them where appropriate. For a confirmed gap, follow [Check repository automation](#check-repository-automation).
- **Track the current version.** Treat old checks and approvals as unverified after a change. Check current requirements and pending results. Correct stale verification claims as results arrive. Never approve for another person or proactively merge.
- **Check review of this revision.** After publishing, allow time for reviewers. Check outstanding review requests separately from submitted reviews, threads and summaries in comments or checks for this version. An unanswered request is pending. A completed human or AI review counts even with no findings. Passing tests and bot acknowledgments do not. Distinguish missing, pending, unreadable, skipped or rate-limited reviews. If an existing reviewer missed this revision, explain how to restore coverage.

## Apply only the user's selection

1. **Wait for the user's explicit decision.** Opening a PR, fixing it, green checks, review approvals, bot messages and silence grant no merge permission. Leave it open until a human user clearly chooses what to merge. Never enable auto-merge or enqueue a merge on their behalf. “Merge #26” or “use the new version for 1 and 3” on an identified list is sufficient. Do not ask twice. “The rest” covers only the remaining items in that list, respecting prior holds. Questions, previews and preferences are not decisions. Clarify ambiguous scope, local vs shared intent or materially changed contents.
2. **Keep deferred work.** “Leave 2 as it is” keeps its PR open and its changes available. Honor “only” and exclusions. Close an unmerged PR only on clear permanent rejection, after checking dependents. Preserve branches and history. Reversing an already merged change requires a separate decision.
3. **Check the whole selection before writing.** Compare each live diff to its intended outcome and final destination, including inherited changes. If a chosen item needs an excluded or missing change, explain the dependency by name. Ask once whether to proceed with just the independent items or also include the prerequisite. Wait for the choice. Never silently expand scope, merge a child into a review branch, or accept a bundled diff containing excluded work.
4. **Never merge a PR with unresolved review feedback.** Check each selected PR up front and again immediately before merging it. Read current reviews and every page of GitHub `reviewThreads`. Any `isResolved: false` blocks the PR, including outdated threads and bot comments. Also stop for outstanding requests for changes or incomplete review data. Passing checks, approval and explicit merge instructions do not override this rule. Never bypass it with auto-merge or a queue.
5. **Merge in dependency order.** Explain what remains open and hold the affected PR and its dependents. Other authorized changes may proceed independently unless the user requires them to land together. Respect all other conditions. Before each merge recheck the actual target, expected target commit, reviewed head, required checks and approvals. Use **Squash and merge**, pin the expected head where supported and use the current PR title as the subject if compatible. If unavailable without a project alternative, stop. Recheck children against the final branch after each parent lands.
6. **Verify each result.** Read back the merged PR, destination and resulting commit. Check the actual change against the agreed scope and record the verified target tip. If the target moves unexpectedly, a merge fails or the outcome is uncertain, stop, reconcile live state and report completed and pending items separately. Never retry blindly.

## Finish in the original project

When the user chooses changes to use, include a safe local update unless they requested remote-only work or project rules say otherwise. For a status question, inspect only. If the batch is incomplete, explain the actual result before changing the user's checkout.

1. **Identify the destination again.** Return to the original folder and verify its repository and worktree. Fetch the intended remote. Match the final destination and its tip to the verified merge results, including selected changes and excluding deferred work. Stop on an unexpected advance or an uncertain match. Use the actual merge commits, since squash changes commit IDs.
2. **Protect ongoing work.** Inspect the branch, upstream, local-only commits, other worktrees, operations in progress, submodules, staged and unstaged edits, untracked and ignored paths. Check both the switch and the update for collisions, including file/directory changes. Preserve unrelated files. Stop if work could be lost, carried across unexpectedly or hidden. Never force, reset, clean, auto-stash or change a different checkout to make this succeed.
3. **Update safely.** Switch only from a safe task branch to the verified local target. Require that the local target equals or is an ancestor of the verified tip. Preserve the staged and unstaged portions of unrelated edits. Protect ignored files and disable automatic stashing even when configured locally. Use `git checkout --no-guess --no-overwrite-ignore <target>` and `git merge --ff-only --no-overwrite-ignore --no-autostash <verified-tip>`. Recheck the preserved edits and staging after each step. Stop on local divergence, a target already in use elsewhere or any unexpected result.
4. **Prove the result.** Recheck the current folder, branch, HEAD, local target and live remote tip against that exact commit. Check the index and actual files against it, including untracked effects. Verify the chosen outcomes and absence of excluded changes with targeted checks. A clean status, a successful command or another checkout alone is insufficient.

After full verification, give one short confirmation naming what is now in the original folder and what is still available for later. For example, “Your project on this computer now includes the first and third changes, and the second is saved for later.” Use names if numbers alone are unclear. Skip the table and Git details unless needed or requested. If anything is pending, differs locally or was saved separately, explain that and the next safe step instead of claiming a complete match.

### When unfinished edits block an update

Name the affected work and say what has already changed on GitHub. If a separate save is safe, offer “Save these edits separately on this computer, then update” or “Leave this folder as it is for now”. Wait for a choice. Deferral leaves the checkout, index and saved work untouched.

Only with explicit permission, save the agreed edits locally. For edits to existing regular files, use `git stash create` only if **all** tracked edits are in scope and safe to store. Give the result a unique local name with `git stash store -m <label> <id>`. Verify the saved ID, original HEAD, index and working contents against the originals before moving any edits aside.

The incoming version can change the same files. Proceed only if restoring the verified edits to HEAD is safe and removes the entire overlap. Stop if anything changed since saving or another collision would remain. Restore just those files in the index and working tree to their original HEAD. Repeat all safety checks before switching or updating. Never sweep in untracked or ignored files, upload, auto-apply or drop the save. Tell the user how to find it by name, including if the update stalls. If preservation is uncertain, leave the work in place.

## Everyday Git safeguards

Verify uploads against the remote. Before writing, check the repository and branch, including staged, unstaged and untracked changes. Stop on ambiguity, conflicts or risk of loss. Verify the result and remaining edits.

- Commit only requested changes. Exclude secrets and generated clutter. Preserve unrelated edits and staging. Ask if you can't safely separate changes. Saving locally never authorizes a push.
- Use the host to undo a specific edit. Never assume it matches the last commit. Prefer reverting shared commits. Never silently reset, clean, force-push or rewrite history.
- [Protect local edits](#finish-in-the-original-project) when switching or syncing. Only fast-forward from a verified upstream. On divergence, preserve both histories and explain the options.

## Existing Easy GitHub records

Keep the original project, managed drafts and `.handoff` or custom state directory in place. Never use ordinary Git writes in a managed draft or initialize replacement records.

For [local recovery](https://github.com/ai-shifu/easy-github/blob/5150104e27c2ac9c694fe4ed3aff57e67e9d7ef2/skills/easy-github/references/local.md) or [team records](https://github.com/ai-shifu/easy-github/blob/5150104e27c2ac9c694fe4ed3aff57e67e9d7ef2/skills/easy-github/references/workflow.md), use a separate copy of the complete `skills/easy-github/` directory from the linked commit. Do not register a second Skill. Check compatibility first. Start with `local.py inspect` or `newgit.py locate`. Avoid `newgit.py status` for read-only checks because it can complete an interrupted acceptance. If the tools or records are missing or incompatible, stop. Restore or export only on request.

For managed test deliveries, use authorized **read-only** tools to check the PR, exact head and base commits, CI and reviews. Only the [archived adapter](https://github.com/ai-shifu/easy-github/blob/5150104e27c2ac9c694fe4ed3aff57e67e9d7ef2/skills/easy-github/references/github.md) may publish or post reviews with authorization, exclusively in designated private `newgit-integration-*` repositories on `github.com`. Never bypass its repository, registered delivery, frozen ref or exact-version checks. If unavailable or refused, keep the delivery local and explain why.
