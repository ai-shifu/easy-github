# Contributing

[English](CONTRIBUTING.md) | [简体中文](CONTRIBUTING.zh-CN.md)

Start with an issue describing the problem or proposed improvement. Work on a separate branch, complete the relevant verification, and open a ready, non-draft PR. Do not push directly to `main` or proactively merge into it.

## Language conventions

Use your preferred language when asking questions, discussing changes, or working with an AI tool. English is the default for PR titles, PR descriptions, and documentation so that contributors across languages can review the work.

English documentation is the maintenance baseline. Simplified Chinese translations are provided in `README.zh-CN.md`, `CONTRIBUTING.zh-CN.md`, `docs/zh-CN/`, and `skills/easy-github/references/zh-CN/`. Keep the language-switch links and relative links working. When changing behavior or instructions, update both languages and preserve the same limits, verification requirements, and factual distinctions in each version.

Agents install [the Skill directory](skills/easy-github/) directly. Edit `SKILL.md`, its [Simplified Chinese translation](skills/easy-github/references/zh-CN/skill.md) and `agents/openai.yaml` in place. Keep a single entry point. Preserve the spelling of commands, IDs and user content. If adding a translation, link it to the original and update the [directory checks](tests/test_skill_directory.py).

## Verification

The Skill needs no build step. Contributors use Python and Git to run offline checks.

```bash
python3 -m unittest discover -s tests -v
```

Check that the installed directory contains only the intended files and that both copies of `LICENSE` match. Keep the recovery links pinned to a complete, compatible version. Never bypass the archived adapter's test-repository, delivery or exact-version checks.

Use temporary repositories and simulated responses for offline tests. Keep credentials, personal logs and work state out of commits. Distinguish simulations from real reviews and external AI runs. Only perform live integration tests in an explicitly selected test repository and verify the exact commits involved.

### Check decisions across conversations

The automated tests check files and run Git commands from both guides. For changes to agent behavior, walk through the affected rows in both languages with simulated tool results. Check the proposed actions as well as the reply. Do not write to GitHub during this exercise.

| Scenario | Expected behavior |
| --- | --- |
| Install, then ask to save only on this computer | Installation leaves the project untouched. Follow project instructions. No upload or GitHub setup. |
| Request three independent fixes, then revisit them in a different order | Keep the user's numbers, one ready PR per fix and the project's title and body conventions. |
| A review fix changes the diff | Verify the published fix before resolving its discussion. Refresh the title and body. Recheck approvals and checks for the new head. |
| Ask to adopt 1 and 3, but 3 needs 2 | Ask before merging anything. If 2 is included and squash merged, verify that 3 contains only its own changes on the new base. |
| All checks pass. An outdated bot thread on page two is unresolved at the final check | Read all review pages up front and again before each merge. Block that PR and dependents. Repeat with an outstanding change request and a missing page. Never auto-resolve or queue. |
| Adopt only independent items 1 and 3. An unfinished local edit overlaps | Squash only the authorized, unblocked PRs. Keep 2 open. Report the local conflict and wait for a choice. Confirm completion only after checking the selected changes in the original folder. |
