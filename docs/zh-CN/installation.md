# 安装或更新 Easy GitHub

[English](../installation.md) | [简体中文](installation.md)

在 Mac 或 Linux 上打开 Codex 或 Claude Code，发这句话。

```text
请从 https://github.com/ai-shifu/easy-github 安装或更新 Easy GitHub，并完成自检。
```

安装不会修改你的项目。照常做项目就行。想先看看[助手会怎样提 PR](examples.md)，可以问“按项目规则，这些改动应该怎么拆成 PR？先只给我看方案。”

如果助手找不到技能，刷新技能列表或在同一项目下新开一个对话。可以在 Codex 里说 `$easy-github 只查看当前项目的 Git 状态`，在 Claude Code 里说 `/easy-github 只查看当前项目的 Git 状态`。

## 给安装助手的操作步骤

1. 识别当前应用，检查是否已有安装。确认系统为 macOS 或 Linux，有 Git 2.31+ 和 Python 3.11+。若 `python3` 太旧，使用已安装的合适版本。缺少依赖时，用用户的语言说明下一步。本机使用无需 `gh`、GitHub 登录或额外的 AI。
2. 在项目外的新临时目录下载[官方仓库](https://github.com/ai-shifu/easy-github)的默认分支。仅在用户明确指定时使用其他来源或版本。核对清单和安装路径，保留自定义内容，不要求用户选择版本或分支。
3. 在临时仓库根目录，根据当前应用执行一条命令。英文提示可省略 `--lang zh-CN`。

   | 应用 | 安装或更新并自检 |
   |---|---|
   | Codex | `python3 scripts/install_skill.py --target codex --try-it --lang zh-CN` |
   | Claude Code | `python3 scripts/install_skill.py --target claude --try-it --lang zh-CN` |

4. 核对退出码、`status`（`installed`、`upgraded` 或 `unchanged`）和 `example.status=passed`。自检在临时仓库中验证 Git 提交、对比和恢复，结束后自动清理。另行确认当前会话能否使用技能。`host_discovery=codex_cli_verified` 只说明新启动的 Codex 命令行工具找到了技能。Claude Code、自定义安装位置或无法确认时会返回 `unverified`。
5. 简要说明是否已安装、是否能用，有问题时告诉用户下一步。版本号、内部路径和自检样本只在排错或用户询问时展示。仅安装时不扫描项目、不创建任务。若同一请求还包含工作需求，回到用户选中的项目继续处理。只有涉及 Git 或 GitHub 的操作才使用[技能说明](../../skills/easy-github/references/zh-CN/skill.md)。只清理本次创建的临时仓库。

## 手动安装

### 从仓库安装

请在 macOS 或 Linux 上使用 UTF-8 终端，不支持原生 Windows。自动升级和从旧版历史中单独取回文件时，需要 Python 自带的 `ctypes` 和系统提供的 `renameat2`（Linux）或 `renameatx_np`（macOS）。无需额外安装 Python 包。

在项目外的目录下载仓库，再按上表选择对应的安装命令。

```bash
git clone https://github.com/ai-shifu/easy-github.git
cd easy-github
```

- **Codex** 默认安装到 `~/.codex/skills/easy-github/`。如已配置 `CODEX_HOME`，则使用 `$CODEX_HOME/skills/easy-github/`。加上 `--try-it` 时还会检查 `~/.agents/skills/easy-github/`，优先沿用已有的共享安装。
- **Claude Code** 使用 `~/.claude/skills/easy-github/`。详见 [Claude Code 官方说明](https://code.claude.com/docs/en/skills)。
- **其他工具** 先确认它支持的技能目录。指定最终安装目录的完整路径，末尾包含 `easy-github`。

```bash
python3 scripts/install_skill.py --dest /absolute/path/to/skills/easy-github --try-it --lang zh-CN
```

加上 `--try-it` 时，内容完全相同的安装或链接可以直接复用。安装器核对官方清单和文件后，只自动升级能识别且未经修改的旧版安装目录。不会通过技能软链接升级。省略 `--try-it` 时，只在指定位置安装或核对文件。

### 使用压缩包或已有安装

[dist/easy-github.skill](../../dist/easy-github.skill) 是 ZIP 压缩包。如有需要，可将副本改名为 `.zip`。把完整的 `easy-github/` 文件夹解压到技能目录中空闲的位置。项目、日志和凭据放在安装目录之外。

在已安装的 `easy-github/` 目录里运行 `python3 scripts/try_it.py` 即可单独自检。看到 `status=passed` 后回到你的项目文件夹开始使用。

## 安装遇到问题

- **多份安装、链接失效或文件内容不同**。保留原状，先看路径和差异，再决定保留哪份。
- **升级失败或系统不支持自动升级**。先查看安装器报告的路径，包括可能返回的 `previous_path`，确认旧版是否已恢复，再决定怎么重试。
- **自检失败**。查看报错和安装路径。首次安装的文件可能还在，解决报错后再试同一条命令。

## 卸载

只删除安装器报告的 `easy-github/` 安装目录。如果是软链接，只删除链接本身。请保留原项目、历史目录、草稿和导出文件。
