# Usage examples

[English](examples.md) | [简体中文](zh-CN/examples.md)

## Make a bakery page and take it with you

With Codex or Claude Code on your Mac or Linux computer, you can make a web page that opens offline. You can start without any project files or a GitHub account.

### 1. Open the bakery

Send the [installation message on the home page](../README.md) to your assistant. If you already see a bakery preview, go straight to step 2. If you have Easy GitHub installed and want to open the bakery, send this message. In Claude Code, use `/easy-github` in place of `$easy-github`.

```text
$easy-github I don't have a project. Help me make a bakery website.
```

Open the preview link. The first time, look for **Wheat Bakery**, a loaf of bread, a menu and the hours **09:00 – 18:00**. If you've tried the bakery before, the assistant reopens your work.

### 2. Try two headings

Send these messages one at a time. Wait for your assistant to finish each step.

```text
Change the large heading on the page to “Welcome”. Keep the hours and browser tab title as they are.
```

```text
Save this version as “Welcome”.
```

```text
Try “Fresh bread is ready” as the heading. Keep this one as a draft.
```

**Open the newest link in the chat.** Your assistant gives you a new preview after each edit, save and restore. Earlier previews stay as they were when generated. Click the entries to compare the headings. The opening hours should stay the same.

| Preview entry | Heading |
|---|---|
| 1 · Original | Wheat Bakery |
| 2 · Saved | Welcome |
| 3 · Draft | Fresh bread is ready |

### 3. Pick your favorite

You can stay in the same chat. If you start a new one, ask the assistant to pick up where you left off.

```text
$easy-github Reopen my “Wheat Bakery” example and show me the versions.
```

To keep editing the Welcome version, send this message in the chat.

```text
Restore “Welcome” and keep my current draft.
```

In the new preview, the draft should now say **Welcome**. Select **Before restore** to see **Fresh bread is ready**. You can restore that backup later.

### 4. Take the page with you

```text
Export the current draft to a new folder. Show me where it is and which file to open.
```

Open the folder your assistant links to and **double-click `index.html`**. You should see the bakery with the heading “Welcome”. This page works offline, even on a computer without Easy GitHub. You can move the exported folder or give it to someone else. Exporting leaves your live website alone.

You can also skip restoring and ask to **export the saved Welcome version** directly. The current draft stays as it is.

- The default export goes to `~/Easy GitHub/Exports/Bakery`. The next export goes to `Bakery 2`, and so on.
- To keep editing later, leave `~/Easy GitHub/Bakery` and `~/Easy GitHub/Bakery.handoff` in place. Keep your history and preview links private.

## Try your own files

Save your files in your editor and open the project folder in your assistant. An ordinary folder works. For example, suppose you just changed your website's opening time from 8 AM to 9 AM.

```text
$easy-github Check which files you'll copy and skip. Make sure my page says 9 AM.
In a copy, change the main heading to “Welcome”. Leave my originals alone and keep everything local.
```

Your coding tool edits the copy. If the assistant sees 8 AM, check the folder and save your latest changes before trying again. Follow the same steps to save, restore and export. The preview shows static HTML and text. Scripts and external resources stay disabled. Some files appear by name only. Other projects may need their own software to run after export.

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
