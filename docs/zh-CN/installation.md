# 安装或更新 Easy GitHub

[English](../installation.md) | [简体中文](installation.md)

在 Mac 或 Linux 电脑上打开 **Codex** 或 **Claude Code**，发下面这条消息。无需准备项目、注册 GitHub 账号或敲命令。

```text
请从 https://github.com/ai-shifu/easy-github 给当前助手安装或更新 Easy GitHub 0.3.0。
我没有项目，请按安装指南打开能继续修改的面包房示例，给我预览链接。
```

点开链接，第一次应该能看到**小麦面包房**。示例会留在电脑上。以前用过的话，打开的就是上次的草稿。

## 改一改，再把成果拿走

回到对话里，一次发一句。

1. “把面包房网页的大标题改成‘欢迎光临’。”
2. “帮我留一版，叫‘欢迎版’。”
3. “把欢迎版导出到一个新文件夹，告诉我在哪里。”

**修改或恢复后，请打开助手给的最新预览链接。** 旧预览不会自动刷新。导出后，双击新文件夹里的 `index.html` 就能单独看网页。可以把整个导出文件夹带走，网页不会自动上线。[继续试改并恢复之前的版本](examples.md)

下次想接着做，在 Codex 里说 `$easy-github 打开我的面包房示例`，在 Claude Code 里说 `/easy-github 打开我的面包房示例`。如果助手还没找到技能，刷新技能列表或新开一个对话。请把原件 `Bakery` 和历史目录 `Bakery.handoff` 留在 `~/Easy GitHub/` 里。

## 给安装助手的操作步骤

1. 识别当前应用，检查是否已有安装。确认系统为 macOS 或 Linux，有 Git 2.31+ 和 Python 3.11+。若 `python3` 太旧，使用已安装的合适版本。缺少依赖时，用用户的语言说明下一步。无需用户项目、`gh`、登录或额外的 AI。
2. 将 [Easy GitHub](https://github.com/ai-shifu/easy-github) 下载到用户项目之外的新临时目录，查看 `skills/easy-github/manifest.json` 里的版本。若 `main` 为 0.3.0 或更新版本，优先用它。若更旧，检查 `feat/bakery-to-export` 并阅读该分支的安装指南。若两处都找不到所需版本或更新版本，停下并说明情况。
3. 在临时仓库根目录，按当前应用**只运行一条命令**。英文使用 `--lang en`。`--bakery` 已包含 `--try-it` 临时自检，自检后打开可以继续修改的示例。只想安装和自检时，把 `--bakery --lang zh-CN` 换成 `--try-it`。

   | 应用 | 安装或更新并打开面包房 |
   |---|---|
   | Codex | `python3 scripts/install_skill.py --target codex --bakery --lang zh-CN` |
   | Claude Code | `python3 scripts/install_skill.py --target claude --bakery --lang zh-CN` |

4. 成功后核对 `status`（`installed`、`upgraded` 或 `unchanged`）、`example.status=passed`。用户要面包房时，还要核对 `bakery.status`（`created` 或 `resumed`），检查 `bakery.preview` 对应的文件，给用户可点击的链接和一句可以尝试的修改。保留安装版本和路径供查询。后续按[本机版本指南](../../skills/easy-github/references/zh-CN/local.md)修改、生成新预览和导出。
5. 单独确认当前会话能否使用技能。`host_discovery=codex_cli_verified` 只说明新启动的 Codex 命令行工具找到了技能。Claude Code、自定义安装位置或无法确认时会返回 `unverified`。需要时提示按上文新开对话。只清理自己创建的临时仓库。

用户主目录本身属于 Git 项目，或默认位置已被占用时，保留原状。用用户选定的项目外位置，在安装命令（带 `--bakery`）或 `local.py bakery` 后加 `--library "<练习文件夹绝对路径>"`。上级目录应已存在。保存这个位置供下次继续使用。原件、历史和默认导出目录 `Exports` 都在这里。

## 手动安装

### 从仓库安装

请在 macOS 或 Linux 上使用 UTF-8 终端，不支持原生 Windows。为防止导出时覆盖已有文件夹，程序使用 Python 自带的 `ctypes`，并要求系统库提供 `renameat2`（Linux）或 `renameatx_np`（macOS）。引导安装会在写入文件前检查这项支持。无需额外安装 Python 包。

在项目之外的新目录里，先查看 `main` 上的版本。

```bash
git clone https://github.com/ai-shifu/easy-github.git
cd easy-github
python3 -c 'import json; print(json.load(open("skills/easy-github/manifest.json"))["version"])'
```

仅当版本低于 0.3.0 时，才在这份新下载的仓库中运行 `git switch feat/bakery-to-export`，再查一次版本。确认是 0.3.0 或更新版本后，运行上表中对应的安装命令。

- **Codex** 默认安装到 `~/.codex/skills/easy-github/`。如已配置 `CODEX_HOME`，则使用 `$CODEX_HOME/skills/easy-github/`。两种引导安装方式都会检查 `~/.agents/skills/easy-github/`，优先沿用已有的共享安装。
- **Claude Code** 使用 `~/.claude/skills/easy-github/`。详见 [Claude Code 官方说明](https://code.claude.com/docs/en/skills)。
- **其他工具** 先确认它支持的技能目录。指定最终安装目录的完整路径，末尾包含 `easy-github`。

```bash
python3 scripts/install_skill.py --dest /absolute/path/to/skills/easy-github --bakery --lang zh-CN
```

加上 `--bakery` 或 `--try-it` 时，内容完全相同的安装或链接可以直接复用。安装器核对官方清单和文件后，只自动升级能识别、未经修改的 0.1.2、0.1.3、0.1.4 或 0.2.0 安装目录。不会通过技能软链接升级。两个选项都不加时，只在指定位置安装或核对文件。

### 使用压缩包或已有安装

[dist/easy-github.skill](../../dist/easy-github.skill) 是 ZIP 压缩包。如有需要，可将副本改名为 `.zip`。把完整的 `easy-github/` 文件夹解压到技能目录中空闲的位置。项目、日志和凭据放在安装目录之外。

在已安装的 `easy-github/` 目录里运行下面的命令，新建或继续使用面包房示例。Claude Code 用户把 `codex` 换成 `claude`。

```bash
python3 scripts/local.py bakery --lang zh-CN --tool codex
```

打开返回的 `preview` 文件。只想自检时，用 `python3 scripts/try_it.py`。它在临时文件中模拟修改，核对 `Hello`、`Welcome` 和 `Draft` 三个标题后自动清理。

## 安装遇到问题

- **多份安装、链接失效或文件内容不同**。保留原状，先看路径和差异，再决定保留哪份。
- **升级失败或系统不支持自动升级**。先查看安装器报告的路径，包括可能返回的 `previous_path`，确认旧版是否已恢复，再决定怎么重试。
- **面包房打不开**。安装和自检可能已经通过。检查提示位置是否已有其他文件或链接，先保留原状。解决冲突后，用上方命令重新打开面包房。

## 卸载

只删除安装器报告的 `easy-github/` 安装目录。如果是软链接，只删除链接本身。请保留原项目、历史目录、草稿和导出文件。
