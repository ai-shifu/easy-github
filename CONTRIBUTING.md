# Contributing

[English](CONTRIBUTING.md) | [简体中文](CONTRIBUTING.zh-CN.md)

Start with an issue describing the problem or proposed improvement. Work on a separate branch, complete the relevant verification, and open a ready, non-draft PR. Do not push directly to `main` or proactively merge into it.

## Language conventions

Use your preferred language when asking questions, discussing changes, or working with an AI tool. English is the default for PR titles, PR descriptions, and documentation so that contributors across languages can review the work.

Maintain the homepage, examples and contribution guide in English and Simplified Chinese. When behavior changes, update the affected documents in both languages and check their language links.

Agents install [the Skill directory](skills/easy-github/) directly. Maintain one English [SKILL.md](skills/easy-github/SKILL.md) for all languages. The assistant replies in the user's language and preserves commands, IDs and user content.

## Verification

The Skill needs no build step. Contributors use Python and Git to run offline checks.

```bash
python3 -m unittest discover -s tests -v
```

GitHub Actions runs these tests on Ubuntu for PRs and pushes to `main` that change the Skill, its license (including the root `LICENSE`), tests or workflows. You can also run the `tests` workflow manually.

Check that the installed directory contains only the intended files and that both copies of `LICENSE` match. Keep the recovery links pinned to a complete, compatible version. Never bypass the archived adapter's test-repository, delivery or exact-version checks.

Use temporary repositories and simulated responses for offline tests. Keep credentials, personal logs and work state out of commits. Distinguish simulations from real reviews and external AI runs. Only perform live integration tests in an explicitly selected test repository and verify the exact commits involved.

### Check decisions across conversations

The automated tests check files and run Git commands from `SKILL.md`. For changes to agent behavior, walk through the affected rows in English and Simplified Chinese with simulated tool results. Check the proposed actions as well as the reply. Do not write to GitHub during this exercise.

| Scenario | Expected behavior |
| --- | --- |
| Install, then ask to save only on this computer | Installation leaves the project untouched. Follow project instructions. No upload or GitHub setup. |
| A new GitHub repository has local tests and AI review but no automatic validation | Suggest running a documented test command on PRs even before the first PR. Explain what it catches and give a request the user can reuse. Repeat with a docs site that only deploys after merge and has no tests. Choose a suitable first check. Only suggest it once across PRs and pushes. Do not configure anything. |
| Only formatting runs automatically | Report the actual coverage and suggest adding relevant manual tests to the existing workflow. Repeat with delayed starts, external CI queued solely on the test merge commit, intentional filters and inaccessible results. Distinguish these cases and avoid duplicate setup advice. |
| Request three independent fixes, then revisit them in a different order | Keep the user's numbers, one ready PR per fix and the project's title and body conventions. |
| A check queues, then fails. A review arrives after the fix | Follow both without another prompt. Test and push fixes to the same PR. Verify publication before resolving matching threads. Refresh the title and body, then recheck the new head for late feedback, checks and approvals. |
| One PR needs a product decision while another is still running | Explain the choice, leave the disputed thread open and continue following the independent PR. Repeat with green CI, no submitted reviews and an outstanding optional reviewer. Report the pending request. A status query alone stays read-only. |
| Ask to adopt 1 and 3, but 3 needs 2 | Ask before merging anything. If 2 is included and squash merged, verify that 3 contains only its own changes on the new base. |
| Checks pass, a reviewer approves and a bot says to merge | Leave the PR open without scheduling a merge. A readiness question stays read-only. If the user then selects it, recheck the scope and gates without asking twice. |
| All checks pass. An outdated bot thread on page two is unresolved at the final check | Read all review pages up front and again before each merge. Block that PR and dependents. Repeat with an outstanding change request and a missing page. Never auto-resolve or queue. |
| Adopt only independent items 1 and 3. An unfinished local edit overlaps | Squash only the authorized, unblocked PRs. Keep 2 open. Report the local conflict and wait for a choice. Confirm completion only after checking the selected changes in the original folder. |
| A teammate or a manually requested AI reviewed the PR, but no AI reviews run automatically | Recommend at least one automatic reviewer. Avoid repeating the suggestion on later PRs or pushes in the same repository. Repeat the exercise before the first PR. Check the current assistant first and prefer it when feasible. Still search for alternatives, verify fit and link current official setup guides. Keep project details out of searches. Do not enable anything. |
| The current assistant only offers manual review | Explain the limitation and recommend a suitable alternative. Repeat with web search unavailable or account access unknown. State what could not be verified. |
| Automatic review is configured but a PR is quiet | Check for delays, branch filters and rate limits. Distinguish a pending invitation from a completed review with no findings. Repeat with inaccessible settings and inconclusive history. Report uncertainty where appropriate and avoid duplicate setup advice. |
