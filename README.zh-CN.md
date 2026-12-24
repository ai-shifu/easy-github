# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**想让 AI 试着改一版，又怕改坏原来的项目？** Easy GitHub 会给它一份独立的副本。你可以先看效果，再决定要不要保留这一版给别人看。继续改草稿，也不会改变已经交出去的版本。

## 第一次用

打开 **Codex** 或 **Claude Code**，把下面这段话发给它。你不用自己敲命令，也不用准备项目或登录 GitHub。

```text
请从 https://github.com/ai-shifu/easy-github 给当前工具安装 Easy GitHub。
按仓库的安装指南跑一次自带示例，告诉我结果。保留已有安装，不改我的项目。
```

你会看到一个改首页标题的小例子。原件是 `Hello`，交出去的是 `Welcome`。后来草稿改成了 `Draft`，前两份依然没变。示例结束后，临时文件会自动清理。

支持 Mac 和 Linux，需要 Python 3.11 和 Git 2.31 或各自的更新版本。安装助手会先检查环境。遇到问题或想手动安装，见[安装指南](docs/zh-CN/installation.md)。

## 用自己的项目试试

打开一个已有 Git 提交的项目。在 Codex 里发下面这句话，Claude Code 用户把开头换成 `/easy-github`。

```text
$easy-github 帮我试着把首页标题改成“欢迎光临”，先给我看效果，保留原件。
```

之后可以接着说：

- “这版做好了，帮我留一份，接下来我还想再改。”
- “上次改首页的事做到哪了？”
- “把小林和小周的改动放在一起试试，先别收下。”

当前的编程工具负责改代码。Easy GitHub 负责保留版本、找回任务和整理改动。两份改动涉及同一个文件时，它会保留原稿，准备新副本交给编程工具调整。[查看完整例子](docs/zh-CN/examples.md)

## 先了解两个限制

- **原项目不会自动更新。** 首次只复制已提交的版本。以后在本地“收下”只更新 Easy GitHub 自己保管的团队版本，不会同步原项目或 GitHub。
- **当前为原型 v0.1.4。** GitHub 写入仅支持私有的 `newgit-integration-*` 测试仓库，可创建和更新 PR、发表 AI 审查意见。没有合并、代人批准或多人身份认证功能。

[使用说明](skills/easy-github/references/zh-CN/skill.md) · [外部编程工具与权限](skills/easy-github/references/zh-CN/coders.md) · [开发与测试](CONTRIBUTING.zh-CN.md) · [MIT 许可证](LICENSE)
