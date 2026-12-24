# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**让 AI 改项目，想撤回时说一声。** 你照常告诉编程助手要做什么。Easy GitHub 用 Git 帮你保留版本，也能帮你整理改动、交给别人审查。

## 安装

在 Mac 或 Linux 上打开 Codex 或 Claude Code，发这句话。

```text
请从 https://github.com/ai-shifu/easy-github 安装或更新 Easy GitHub，并完成自检。
```

[安装遇到问题？](docs/zh-CN/installation.md) · [日常用法](docs/zh-CN/examples.md)

## 照常做项目

保存文件，打开你的项目文件夹。普通文件夹就能用，在本机保留版本无需 GitHub 账号。

说出你的需求时，加一句**“用 Easy GitHub”**。如果已经说过需求，直接说“刚才那件事用 Easy GitHub 来做”。编程助手会在副本里改。每轮修改前，Easy GitHub 都会用 Git 保留一份可以恢复的版本。你不用提前说“留一版”，也不用给每一版起名字。

| 你可以说 | 助手会做什么 |
|---|---|
| “刚才改了什么？” | 对比修改前后的文件。 |
| “撤回刚才的修改。” | 先备份当前草稿，再恢复到这次修改前。 |
| “把这版给我。” | 把选中的文件放进新文件夹，保留原件。 |
| “接着上次的做。” | 重新打开原项目就能找回草稿，换个对话也可以。 |

请把原件和单独存放历史的 `.handoff` 文件夹留在原处。只有已存盘且纳入副本的文件能恢复。技能不会监控其他编辑器。分享前请检查导出内容中是否有私人文件。

## 和别人一起改

你可以让助手准备一份改动供审查、比较两个人的修改、查看哪些检查通过了。本机留版不会上传文件。写入 GitHub 需要你明确授权，目前仅支持[指定的私有测试仓库](skills/easy-github/references/zh-CN/github.md)。技能不代人批准，也不执行合并。

[技能说明](skills/easy-github/references/zh-CN/skill.md) · [编程工具与权限](skills/easy-github/references/zh-CN/coders.md) · [开发与测试](CONTRIBUTING.zh-CN.md) · [MIT 许可证](LICENSE)
