# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**在 Codex 或 Claude Code 里，用日常语言操作 Git 和 GitHub。** 照常做你的项目。需要管理版本时，告诉助手想保留什么、撤回什么，或者查什么。

## 安装

在 Mac 或 Linux 上，把这句话发给编程助手。

```text
请从 https://github.com/ai-shifu/easy-github 安装或更新 Easy GitHub，并完成自检。
```

## 在自己的项目里用

| 你可以说 | 助手会做什么 |
|---|---|
| 哪些改动还没存进 Git？ | 只查看当前项目，用助手原有的工具展示差异。 |
| 只把这次修复用 Git 留一版，存在本机。 | 核对要保存的内容，只在本机提交指定的改动。 |
| 撤回上次提交，保留我今天改的东西。 | 核对要撤回的版本，先保护后续工作，再撤回。 |
| 我在 GitHub 上提的改动，检查都过了吗？ | 核对最新版本，分别说明测试结果和审查进度。 |

本机使用 Git 无需 GitHub 账号。安装不会改动项目。编辑、预览和交付文件都由原来的编程助手处理。Easy GitHub 不会自动保存每次编辑。

**项目指令优先。** Easy GitHub 遵循项目中适用的 `AGENTS.md`、`CLAUDE.md`、贡献指南和 PR 模板，使用编程助手已获授权的 GitHub 工具。单独的[测试适配器](skills/easy-github/references/zh-CN/github.md)仍限指定的私有测试仓库。

[安装遇到问题？](docs/zh-CN/installation.md) · [更多 Git 用法](docs/zh-CN/examples.md) · [开发与测试](CONTRIBUTING.zh-CN.md) · [MIT 许可证](LICENSE)
