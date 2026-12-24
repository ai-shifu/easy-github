# 安装或更新 Easy GitHub

[English](../installation.md) | [简体中文](installation.md)

在电脑上打开 **Codex** 或 **Claude Code**，发下面这一条消息。你不用打开自己的项目、登录 GitHub 或敲命令。

```text
请从 https://github.com/ai-shifu/easy-github 给当前助手安装或更新 Easy GitHub 0.2.0，若首页还是旧版就用 feat/beginner-onboarding。
按安装指南运行示例，确认当前助手能识别它。保留我的修改，别动我的项目。
```

助手会先检查你的 Mac 或 Linux 电脑，再告诉你装了哪个版本、示例有没有通过、当前助手能不能找到 Easy GitHub。

示例从临时文件夹里的一个标题开始。原件始终是 `Hello`。示例把 `Welcome` 留一版，再把草稿改成 `Draft`，检查本地预览，分别试着恢复这两版。结束后自动清理临时文件。整个过程只在电脑里模拟修改，不调用 AI 模型，也不访问 GitHub。

**如果助手还没找到 Easy GitHub**，刷新技能列表或新开一个对话。在 Codex 里发 `$easy-github 带我试一次示例`，在 Claude Code 里发 `/easy-github 带我试一次示例`。

## 用自己的文件夹试试

先在编辑器里保存文件，再打开你想试的那个文件夹。普通文件夹就行，没用过 Git 也可以。试着对助手说下面这句话。

> 先告诉我会复制哪些文件、跳过哪些。帮我在副本里试着改一下首页大标题，保留原件，给我看本地预览。

Easy GitHub 从磁盘上已保存的文件开始。复制前先看清单。它会跳过常见的密钥文件、设置为忽略的文件、缓存和链接，其他私人文件仍有可能被选中。本地预览可以对比文字和静态网页。回到对话里，可以请助手留一版，或恢复之前的版本并保留当前草稿。

把原文件夹和历史目录留在原处。比如单独的 `面包房` 文件夹，旁边会多出一个 `面包房.handoff`。下次开新对话，重新打开原文件夹就能接着做。如果指定过别的历史目录，记得告诉助手。[跟着面包房的例子试一遍](examples.md)。

## 给安装助手的操作步骤

1. 识别当前应用，检查是否已有安装。确认系统为 macOS 或 Linux，有 Git 2.31+ 和 Python 3.11+。若 `python3` 太旧，优先使用已安装的合适版本。缺少依赖时，用用户的语言说明下一步。更改系统软件前先征得同意。示例无需其他编程工具、`gh`、登录或访问用户项目。
2. 将[公开仓库](https://github.com/ai-shifu/easy-github)下载到用户项目之外的新临时目录。查看 `skills/easy-github/manifest.json`。若 `main` 为 0.2.0 或更新版本，优先用它。等待合并期间，仅当 `main` 版本更旧时才用 `feat/beginner-onboarding`。核对所选版本，按该版本的安装指南操作。如果两处都没有 0.2.0 或更新版本，停下并说明情况。
3. 在临时仓库根目录，按当前应用**只运行一条**对应命令。

   | 应用 | 安装或更新并运行示例 |
   |---|---|
   | Codex | `python3 scripts/install_skill.py --target codex --try-it` |
   | Claude Code | `python3 scripts/install_skill.py --target claude --try-it` |

4. 用用户的语言分别说明三项结果。

   | 检查项 | 怎么判断成功 |
   |---|---|
   | 文件 | `installed`、`upgraded` 或 `unchanged`。告诉用户版本和路径。 |
   | 本地示例 | `example.status=passed`。展示原件、留存版（`delivered`）和草稿。没有发给其他人。 |
   | 当前应用 | 查看当前会话的可用技能，或核实一次实际调用。无法确认时如实说明，给出上方刷新或新开对话的步骤及对应试用语句。 |

   `host_discovery=codex_cli_verified` 只说明新启动的 Codex 命令行工具找到了技能。当前会话是否已加载，还需单独确认。没有该工具、使用 Claude Code 或自定义 `--dest`、探测未能确认时，结果为 `unverified`。

5. 只清理自己创建的临时仓库。保留已有链接、自定义文件和安装器提示需要检查的目录。

## 手动安装

### 环境要求

本地版本功能需要 macOS 或 Linux、Python 3.11+ 和 Git 2.31+。程序使用 `fcntl` 加锁，不支持原生 Windows。无需额外安装 Python 包。请使用 UTF-8 终端和区域设置。

团队交接从已有提交的 Git 项目开始。可选的外部工具调用需要可用的 Codex、Claude Code 或 Copilot 命令行工具。单独启用 GitHub 集成时，需要已登录的 `gh` 和符合限制的测试仓库。

### 从仓库安装

在项目之外的新目录里，先检查 `main` 上的版本。

```bash
git clone https://github.com/ai-shifu/easy-github.git
cd easy-github
python3 -c 'import json; print(json.load(open("skills/easy-github/manifest.json"))["version"])'
```

仅当版本低于 0.2.0 时，才在这份新下载的仓库中运行 `git switch feat/beginner-onboarding`，再查一次版本。确认是 0.2.0 或更新版本后，运行上表中对应的安装命令。

- **Codex** 默认安装到 `~/.codex/skills/easy-github/`。如已配置 `CODEX_HOME`，则使用 `$CODEX_HOME/skills/easy-github/`。加上 `--try-it` 时也会检查 `~/.agents/skills/easy-github/`，优先沿用已有的共享安装。
- **Claude Code** 使用 `~/.claude/skills/easy-github/`。详见 [Claude Code 官方说明](https://code.claude.com/docs/en/skills)。
- **其他工具** 先确认它支持的技能目录和调用方式。指定最终安装目录的绝对路径，末尾包含 `easy-github`。

```bash
python3 scripts/install_skill.py --dest /absolute/path/to/skills/easy-github --try-it
```

加上 `--try-it` 时，内容完全相同就直接复用，包括指向相同内容的软链接。安装器会核对官方清单和所有文件，只自动升级可识别、未经修改的 0.1.2、0.1.3 和 0.1.4 安装目录。不会通过技能软链接升级。省略 `--try-it` 只会在指定位置安装或核对文件，跳过共享位置检测、升级和示例。

### 从压缩包安装

[dist/easy-github.skill](../../dist/easy-github.skill) 是 ZIP 压缩包。如有需要，可将副本改名为 `.zip`。把完整的 `easy-github/` 文件夹解压到技能目录中空闲的位置。检查其中是否有 `SKILL.md`、`scripts/`、`references/`、`manifest.json` 和 `LICENSE`。项目历史、日志和凭据都应放在安装目录之外。

无论用哪种方式安装，都可以在已安装的 `easy-github/` 目录里单独运行示例。

```bash
python3 scripts/try_it.py
```

成功时会看到 `"status": "passed"`、`Hello`、`Welcome` 和 `Draft`。应用能否识别技能，仍需按上文单独核实。

## 安装遇到问题

- **多份安装、链接失效或文件内容不同**。先保留原状，请助手列出路径和差异，再决定保留哪份。不要另装一份来绕过问题。
- **无法自动升级**。当前系统或文件系统可能不支持安全交换目录。保留现有安装，检查后再决定怎么处理。
- **示例失败或安装中断**。先查看安装器报告的路径。首次安装的文件可能还在。若升级失败，检查安装器是否已恢复上一版。出现两个路径或 `previous_path` 时，先检查两处内容，暂时别删。解决报错后再试同一条命令。

## 卸载

只删除安装器报告的 `easy-github/` 安装目录。如果是软链接，只删除链接本身。请保留原项目、历史目录和草稿。[进一步了解本地工作流](../../skills/easy-github/references/zh-CN/local.md)。
