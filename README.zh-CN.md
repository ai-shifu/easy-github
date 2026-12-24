# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**照常用 Codex 或 Claude Code 改代码。Easy GitHub 帮助手把每个独立问题分别提交成一个合并请求（PR）。** 在决定是否合入前，你能看到改了什么、为什么改、哪些检查已经通过。

## 安装

在 Mac 或 Linux 上，把这句话发给编程助手。

```text
请从 https://github.com/ai-shifu/easy-github 安装或更新 Easy GitHub，并完成自检。
```

## 在自己的项目里用

照常告诉助手你想改什么。**项目指令优先**，包括适用的 `AGENTS.md`、`CLAUDE.md`、贡献指南和 PR 模板。项目没有规定的部分，Easy GitHub 默认这样做。

- **一个 PR 解决一个问题。** 两个独立问题分别开分支、提 PR。每个修复带上自己的测试和文档。
- **有依赖才叠放。** 如果第二项改动必须基于第一项，第二个 PR 只展示新增的改动，并链接到第一个 PR。
- **代码变了，说明跟着变。** 每次推送后，助手都会核对整个 PR 的改动，更新标题和正文，再去 GitHub 确认结果。还没完成的检查会单独说明，是否合入由你决定。
- **一个 PR 合成一个提交。** 获得你的合并授权后，助手使用 **Squash and merge**，把这个 PR 开发期间的多次提交合成目标分支上的一次提交。

想先看看怎么拆，可以说“这些改动应该怎么拆？先只给我看方案。”也可以让助手[在本机保存或撤回改动](docs/zh-CN/examples.md)。

安装不会改动项目。技能在任务期间使用助手已获授权的工具，不启动后台服务。单独的[测试适配器](skills/easy-github/references/zh-CN/github.md)仍限指定的私有测试仓库。

[安装遇到问题？](docs/zh-CN/installation.md) · [使用示例](docs/zh-CN/examples.md) · [开发与测试](CONTRIBUTING.zh-CN.md) · [MIT 许可证](LICENSE)
