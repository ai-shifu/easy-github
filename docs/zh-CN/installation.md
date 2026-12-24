# 安装或更新 Easy GitHub

[English](../installation.md) | [简体中文](installation.md)

先保存文件，再用 Mac 或 Linux 上的 Codex 或 Claude Code 打开你的**项目文件夹**。普通文件夹即可，无需注册 GitHub 账号或自己敲命令。

```text
请从 https://github.com/ai-shifu/easy-github 安装或更新 Easy GitHub 0.3.1，完成自检。
检查我打开的项目，告诉我会复制哪些文件、跳过哪些。先别改动。
```

助手会告诉你安装和自检是否成功，找到哪个文件夹，哪些文件会放进副本。这一步不会新建草稿。如果助手无法确定项目，请选中你要改的那个文件夹。

## 开始修改

告诉助手你想改什么，请它在副本里改，给你看预览。每次改完都打开**最新链接**。你可以请它留一版、恢复之前的版本，或导出到新文件夹。[用自己的文件走一遍](examples.md)

如果助手还没找到技能，刷新技能列表或在同一项目下新开一个对话。在 Codex 里说 `$easy-github 检查我打开的项目`，在 Claude Code 里说 `/easy-github 检查我打开的项目`。

## 给安装助手的操作步骤

1. 识别当前应用，检查是否已有安装。确认系统为 macOS 或 Linux，有 Git 2.31+ 和 Python 3.11+。若 `python3` 太旧，使用已安装的合适版本。缺少依赖时，用用户的语言说明下一步。本机使用无需 `gh`、GitHub 登录或额外的 AI。
2. 记住用户选中的项目位置。将 [Easy GitHub](https://github.com/ai-shifu/easy-github) 下载到项目外的新临时目录，查看 `skills/easy-github/manifest.json`。若 `main` 为 0.3.1 或更新版本，优先用它。若更旧，按下方手动安装步骤检查 [PR #4](https://github.com/ai-shifu/easy-github/pull/4)。若两处都找不到所需版本或更新版本，停下并说明情况。
3. 在临时仓库根目录，按当前应用**只运行一条命令**。英文提示可省略 `--lang zh-CN`。

   | 应用 | 安装或更新并自检 |
   |---|---|
   | Codex | `python3 scripts/install_skill.py --target codex --try-it --lang zh-CN` |
   | Claude Code | `python3 scripts/install_skill.py --target claude --try-it --lang zh-CN` |

4. 核对退出码、`status`（`installed`、`upgraded` 或 `unchanged`）和 `example.status=passed`。自检使用临时文件，结束后自动清理。告知用户安装版本和自检结果。单独确认当前会话能否使用技能。`host_discovery=codex_cli_verified` 只说明新启动的 Codex 命令行工具找到了技能。Claude Code、自定义安装位置或无法确认时会返回 `unverified`。
5. 只清理自己创建的临时仓库。用户要求检查项目时，按[本机版本指南](../../skills/easy-github/references/zh-CN/local.md)使用已安装的 `local.py --source "<用户项目>" inspect`，避免误选安装目录。目标不明确才询问要用哪个已有文件夹。说明包含和跳过的文件，等用户提出修改需求后再创建副本。

## 手动安装

### 从仓库安装

请在 macOS 或 Linux 上使用 UTF-8 终端，不支持原生 Windows。为防止导出时覆盖已有文件夹，程序使用 Python 自带的 `ctypes`，并要求系统库提供 `renameat2`（Linux）或 `renameatx_np`（macOS）。引导安装会在写入文件前检查这项支持。无需额外安装 Python 包。

在项目之外的新目录里，先查看 `main` 上的版本。

```bash
git clone https://github.com/ai-shifu/easy-github.git
cd easy-github
python3 -c 'import json; print(json.load(open("skills/easy-github/manifest.json"))["version"])'
```

若 `main` 版本低于 0.3.1，在这份新下载的仓库里依次运行 `git fetch origin refs/pull/4/head` 和 `git switch --detach FETCH_HEAD`，再查一次版本。确认是 0.3.1 或更新版本后，运行上表中对应的安装命令。

- **Codex** 默认安装到 `~/.codex/skills/easy-github/`。如已配置 `CODEX_HOME`，则使用 `$CODEX_HOME/skills/easy-github/`。加上 `--try-it` 时还会检查 `~/.agents/skills/easy-github/`，优先沿用已有的共享安装。
- **Claude Code** 使用 `~/.claude/skills/easy-github/`。详见 [Claude Code 官方说明](https://code.claude.com/docs/en/skills)。
- **其他工具** 先确认它支持的技能目录。指定最终安装目录的完整路径，末尾包含 `easy-github`。

```bash
python3 scripts/install_skill.py --dest /absolute/path/to/skills/easy-github --try-it --lang zh-CN
```

加上 `--try-it` 时，内容完全相同的安装或链接可以直接复用。安装器核对官方清单和文件后，只自动升级能识别、未经修改的 0.1.2、0.1.3、0.1.4、0.2.0 或 0.3.0 安装目录。不会通过技能软链接升级。省略 `--try-it` 时，只在指定位置安装或核对文件。

### 使用压缩包或已有安装

[dist/easy-github.skill](../../dist/easy-github.skill) 是 ZIP 压缩包。如有需要，可将副本改名为 `.zip`。把完整的 `easy-github/` 文件夹解压到技能目录中空闲的位置。项目、日志和凭据放在安装目录之外。

在已安装的 `easy-github/` 目录里运行 `python3 scripts/try_it.py` 即可单独自检。看到 `status=passed` 后回到你的项目文件夹开始使用。

## 安装遇到问题

- **多份安装、链接失效或文件内容不同**。保留原状，先看路径和差异，再决定保留哪份。
- **升级失败或系统不支持自动升级**。先查看安装器报告的路径，包括可能返回的 `previous_path`，确认旧版是否已恢复，再决定怎么重试。
- **自检失败**。查看报错和安装路径。首次安装的文件可能还在，解决报错后再试同一条命令。

## 卸载

只删除安装器报告的 `easy-github/` 安装目录。如果是软链接，只删除链接本身。请保留原项目、历史目录、草稿和导出文件。
