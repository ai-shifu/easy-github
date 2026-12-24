# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**让 AI 在你的项目副本里改。** 对比前后效果，喜欢就留一版，改坏了随时能回来。原件留在原处。

## 从自己的项目开始

先保存文件，再用 Mac 或 Linux 上的 Codex 或 Claude Code 打开**项目文件夹**。普通文件夹就行，不用学 Git、注册 GitHub 账号或自己敲命令。

把下面这段话发给助手。

```text
请从 https://github.com/ai-shifu/easy-github 安装或更新 Easy GitHub 0.3.1，完成自检。
检查我打开的项目，告诉我会复制哪些文件、跳过哪些。先别改动。
```

看看助手找到的文件夹对不对、最近改的文件在不在里面。如果助手无法确定项目，选中你想改的那个文件夹就行。[安装遇到问题？](docs/zh-CN/installation.md)

## 试着改一改

告诉助手你想在副本里改什么。比如正在写一篇文章，可以说“在副本里把开头缩短一半，保留事实，给我看前后对比。”

打开助手给的**最新预览链接**，对比原件和草稿。接下来按需说一句就行。

- “这个不错，帮我留一版，叫‘精简版’。”
- “再试试更口语化的开头。”
- “还是用精简版，帮我恢复。” 助手会先备份当前草稿。
- “把精简版导出到新文件夹，告诉我在哪儿。”

也可以直接导出喜欢的版本，不用先恢复。导出会保留原件，不会对外发布。[看完整用法](docs/zh-CN/examples.md)

## 下次接着改

重新打开原文件夹，在 Codex 里说 `$easy-github 继续上次的修改`。用 Claude Code 就把开头换成 `/easy-github`。请把原件和单独存放历史的 `.handoff` 文件夹留在原处。

新副本以已经存盘的文件为准，默认跳过常见密钥文件、缓存、日志和被忽略的文件。分享前请检查导出内容，保管好预览和历史。预览支持文本和静态网页，旧链接保留当时的内容。需要运行的应用请另行测试。

<details>
<summary>团队协作与开发</summary>

当前为原型 v0.3.1。你选择的编程工具负责修改代码，Easy GitHub 负责保留版本、找回任务和整理团队交付。GitHub 写入仅支持私有的 `newgit-integration-*` 测试仓库。可创建和更新 PR、发表 AI 审查意见，不支持合并、代人批准或多人身份认证。

[技能说明](skills/easy-github/references/zh-CN/skill.md) · [外部编程工具与权限](skills/easy-github/references/zh-CN/coders.md) · [开发与测试](CONTRIBUTING.zh-CN.md)

</details>

[MIT 许可证](LICENSE)
