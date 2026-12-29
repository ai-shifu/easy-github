# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**Give your AI coding assistant room to solve the problem. Let it catch the GitHub details you might miss.**

Easy GitHub is a skill for AI coding assistants like Codex and Claude Code. The model decides how to write the code. Easy GitHub gives it just enough guidance to follow through on the steps people often overlook in Git and GitHub.

Say all the tests pass. Then you ask your assistant to change one more line. **Those results are for the previous version.** Once your assistant pushes the change to GitHub, it follows up on tests and reviews for the new version without another prompt. You decide whether to keep the change.

Tell your assistant what to change and what to keep in your own words. It follows your project's rules. You don't need to learn Git commands or GitHub terminology first.

## What gets easier

- **Save a version just by asking.** Keep it on your computer without a GitHub account, or ask your assistant to keep a private copy on GitHub too.
- **You decide what to keep.** Ask for three changes and keep just two. Your assistant flags changes that need to go together and waits for your choice, even when every check passes.
- **Understand a change months later.** Each description explains what changed, why and how it was checked. Your assistant keeps the title and description current as the code evolves.
- **Catch mistakes early.** When you give your assistant permission to work on GitHub, it can spot missing automatic checks even before your first pull request. It suggests a check that fits your project, such as running existing tests or finding broken links. You decide whether to set it up.
- **Get fixes checked again.** After submitting a change, your assistant follows checks and feedback, fixes what it can and checks again. It flags decisions for you and holds back changes with unresolved feedback.
- **Get a second look automatically.** If your project lacks automatic AI code review, your assistant checks what your current coding tool supports, looks up alternatives and recommends a setup. You decide whether to enable it.
- **Find and undo a single change.** By default, each independent change gets one entry in the project's history, even after several rounds of edits.
- **Protect work in progress.** Your assistant asks before an update could overwrite unfinished work. Afterward, it checks that the project on your computer matches your choices.

## Install

Send this message to your coding assistant.

```text
Please install Easy GitHub.
https://github.com/ai-shifu/easy-github/tree/main/skills/easy-github
```

## Open your project and try these requests

> Save the current version on my computer first.

> Make the three changes we discussed. Tell me whether each one passed its checks.

> Take a look at the feedback. Fix what makes sense and ask me if you're unsure.

> Keep the first and third changes. Save the second for later. Check that the project on my computer matches what I picked.

> I want to undo one of yesterday's changes. Show me what changed first. Leave the files alone for now.

[More examples](docs/examples.md) · [MIT license](LICENSE)
