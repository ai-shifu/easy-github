# Usage examples

[English](examples.md) | [简体中文](zh-CN/examples.md)

These examples describe intended actions and expected workflows. They do not claim that any action has succeeded in your current project. `$easy-github` is the Codex invocation syntax; use `/easy-github` in Claude Code.

Easy GitHub manages versions and handoffs. Your chosen coding tool still writes the application code. Final reports should distinguish actual results, AI recommendations, and human decisions.

## Try a new heading on a bakery homepage

### Start with the files on your computer

In Codex or Claude Code, open the **Bakery** folder containing your homepage, `index.html`. An ordinary folder works. In this example the page heading reads “Wheat Bakery”. You just changed the opening time from 8 AM to 9 AM. Save that edit in your editor first.

```text
$easy-github Check this folder and tell me what you'll copy and skip.
Make sure the homepage says 9 AM. Leave the original alone and keep everything local.
```

Check that `index.html` is included and that the assistant found 9 AM. If it still sees 8 AM, check which folder you opened and whether you saved the file. Ask it to check again before starting.

```text
Start a local copy called “Bakery heading”. In the copy, change the large heading
on the page to “Welcome”. Keep the browser tab title and opening time.
Show me the preview.
```

Your coding tool edits the draft. Easy GitHub keeps the starting files as version 1. Open the local preview the assistant gives you and select `index.html`. Switch between the original and the draft. Both should show 9 AM.

### Save a version and keep experimenting

Once the editor has finished writing, send these messages one at a time. Wait for the save to finish before making the next change.

```text
Save this draft locally as “Welcome”. Don't send it to anyone.
```

```text
Now try “Fresh bread is ready” as the heading. Leave that as a draft.
```

Keep the original folder and the history folder the assistant identifies. For a standalone folder called `Bakery`, the default is `Bakery.handoff` beside it. Leave both in place. Saving a version here does not publish the site or send anything for review.

### Find it in a new chat and restore it

Reopen the original **Bakery** folder in your coding tool. Start a new chat and ask for the task by name.

```text
$easy-github Find “Bakery heading” and show me the saved versions and current draft.
```

| Preview entry | Heading |
|---|---|
| 1 · Original | Wheat Bakery |
| 2 · Saved | Welcome |
| 3 · Draft | Fresh bread is ready |

The preview is a read-only snapshot. You can switch versions and files there. It shows static HTML and text, with scripts and external resources disabled. Images, binary files and large files may appear by name only. Ask for a fresh preview after editing.

Once all tools have stopped editing the draft, **return to the chat** and tell the assistant which version you want.

```text
Restore version 2, “Welcome”. Keep my current draft and show me the result.
```

Easy GitHub first saves “Fresh bread is ready” as a **Before restore** backup. It creates a new working copy of “Welcome” and keeps the old copy. Your original still says “Wheat Bakery”. To switch back, ask the assistant to **restore the “Fresh bread is ready” backup**. Continue editing in the new folder the assistant reports.

## Two people, two tools, one feature

This separate example uses the team handoff workflow. Ask explicitly for team workspaces and deliveries. Team initialization starts from a committed Git version. Your local bakery saves stay private and do not become team deliveries automatically.

Suppose the original membership price is CNY 99:

- Lin uses Codex to change the price to CNY 129.
- Zhou uses GitHub Copilot CLI to add coupon discounts, still calculating from CNY 99.

Prepare separate workspaces so that both tools work independently from the same project version. After both tools stop writing, hand off both deliveries and ask:

```text
Use $easy-github to check whether these two deliveries can work together.
Neither the price change nor the coupon change has been accepted. If revisions are needed, prepare a new workspace for the coupon fix and preserve both original workspaces.
```

The Skill should use the frozen price-change delivery as the comparison target and produce a combination preview. It should not first accept the price change and thereby change the team's version.

The prototype takes a conservative approach when two deliveries touch the same file: it requests an external revision. Call it a Git text conflict only when actual Git output establishes one.

When a fix is needed, the program creates a new workspace based on the price-change candidate and provides the diffs and original intent of both deliveries. Hand that directory back to the original coding tool:

```text
Restore the coupon feature in the new revision workspace while keeping the price at CNY 129.
With no coupon, the total should be CNY 129. A CNY 20 coupon should reduce it to CNY 109. An excessive discount must not reduce the total below CNY 0.
Run the relevant checks, stop writing when finished, and hand the result back to Easy GitHub.
```

These values are requirements to verify. After the fix, freeze a new delivery, prepare review materials, and check the exact candidate. Checks and approvals for the old version do not carry over automatically. A combination preview still does not mean either delivery has been accepted.

Later, once the price change has passed its own review and checks and a person has confirmed its local acceptance into the team's version, ask:

```text
Use $easy-github to update the coupon work to the current local team version.
The price change has been accepted locally. Prepare a new workspace so the coding tool can restore the coupon feature, then hand it off and review it again. Do not accept it yet.
```

This ordinary `update` does not need a new dependency. After confirming that the frozen price-change version is in the local team's history, the program prepares a new workspace from the current team version. The new delivery and review are no longer marked as combination previews. The original workspaces, old deliveries, and old preview reviews remain available. Recheck the CNY 129, CNY 109, and CNY 0 minimum behaviors on the new candidate, then let a person decide whether to accept it locally. Merging the price change only on GitHub does not automatically update the separate local team version.

## Send changes to GitHub for review without merging

The GitHub adapter currently supports only private test repositories on `github.com` whose names start with `newgit-integration-`. The target baseline must already exist and match the delivery baseline. The adapter cannot manage arbitrary production repositories.

Once these conditions are met and `gh` is authenticated, specify the target explicitly:

```text
Use $easy-github to send this frozen delivery to my specified test repository for review.
Check the target repository, baseline, and any existing PR first to avoid duplicates.
Create a ready, non-draft PR. Record AI reviews as COMMENT only. Do not approve or merge.
```

If the coupon fix is based on the unmerged price-change delivery, its PR can target the price-change delivery branch so that both PRs remain unmerged. Reviews must bind to the head, base branch, and base SHA that were actually examined.

Afterward, the report should show each of the following separately:

- The PR link, current version, and whether it remains open and unmerged.
- The exact version CI ran against and its actual results.
- The AI review's tool, scope, findings, and COMMENT link.
- Whether a person has actually confirmed the change.

Creating a PR does not mean CI has passed. An AI review finding no issues does not mean a person has approved. Easy GitHub provides no GitHub merge or `APPROVE` operation and never proactively merges into `main`.

## When a tool is temporarily unavailable

```text
The current coding tool is not responding correctly. Use $easy-github to preserve the completed changes and failure record, then continue with the alternative tool I specify.
```

The Skill should first confirm that the old tool has stopped writing, then record the tool change and new handoff location. It will not present simulated output as real execution by the new tool or change global authentication settings without authorization just to keep going.

## What does local acceptance mean?

The local `accept` operation updates only the team version inside the isolated state repository. It does not update the source project or GitHub. A `preview_only` candidate cannot be accepted.

If you decide to accept a local candidate, explicitly confirm the exact review and where it should be accepted. The Skill must recheck that the versions and authorization still match, then read back the result. It must not report a candidate as already incorporated when it is only ready for review.

See the [Skill workflow reference](../skills/easy-github/references/workflow.md) for the detailed machine interface.
