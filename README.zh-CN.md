# Easy GitHub

[English](README.md) | [简体中文](README.zh-CN.md)

**让 AI 在副本里改。喜欢就留一版，改坏了随时能回来。** 你只要会打开文件夹、跟助手说话就能用。原件留在原处，整个过程可以在电脑上完成，无需 GitHub 账号。

## 第一次用

打开 **Codex** 或 **Claude Code**，把这段话发给它。

```text
请从 https://github.com/ai-shifu/easy-github 给当前助手安装或更新 Easy GitHub 0.2.0，
若首页还是旧版就用 feat/beginner-onboarding。按安装指南运行示例，确认能用。
保留我的修改，别动我的项目。
```

助手会用一个临时文件演示。原件写着 `Hello`，留存版写着 `Welcome`。草稿后来改成了 `Draft`，恢复到 `Welcome` 后，仍能找回 `Draft`。如果助手还看不到这个技能，按提示新开一个对话。

支持 Mac 和 Linux。助手会检查电脑上有没有 Python 3.11 和 Git 2.31 或更新版本。遇到问题见[安装指南](docs/zh-CN/installation.md)。

## 拿自己的文件试一次

先在编辑器里保存文件，再用助手打开项目所在的**普通文件夹**。以面包房网页为例，在 Codex 里说下面这句话。用 Claude Code 就把开头换成 `/easy-github`。

```text
$easy-github 在副本里把首页大标题改成“欢迎光临”，给我看效果，别改原件。
```

打开助手给的预览，点“原件”和“当前草稿”就能比较。然后可以一句一句地说。

1. “这个不错，帮我留一版，叫‘欢迎版’。”
2. “再试试‘今日面包已出炉’，先当草稿。”
3. “给我看看之前留的版本和现在的草稿。”
4. “还是用欢迎版，帮我恢复。”

恢复前，助手会把“今日面包已出炉”也存好。换个对话时，重新打开原文件夹，说“上次改首页做到哪了？” [跟着面包房示例走一遍](docs/zh-CN/examples.md)

## 我的文件放在哪儿？

- 新副本按你**已经存盘**的文件创建。默认跳过常见密钥、日志、缓存和被忽略的文件。助手会说明跳过了什么。预览支持静态网页和文本，完整运行网站需要另行测试。
- 原件和历史分开放。比如 `面包房` 旁边会多出一个 `面包房.handoff` 文件夹，里面有副本、历史和预览。请保留两个文件夹，不要把预览或历史发给别人。恢复会新建草稿，原项目和已上线的网站都保持原样。

<details>
<summary>团队协作与开发</summary>

当前为原型 v0.2.0。你选择的编程工具负责修改代码，Easy GitHub 负责保留版本、找回任务和整理团队交付。GitHub 写入仅支持私有的 `newgit-integration-*` 测试仓库。可创建和更新 PR、发表 AI 审查意见，不支持合并、代人批准或多人身份认证。

[技能说明](skills/easy-github/references/zh-CN/skill.md) · [外部编程工具与权限](skills/easy-github/references/zh-CN/coders.md) · [开发与测试](CONTRIBUTING.zh-CN.md)

</details>

[MIT 许可证](LICENSE)
