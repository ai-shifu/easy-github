# 安装 Easy GitHub

[English](../installation.md) | [简体中文](installation.md)

## 让编程助手帮你安装

把[首页第一段提示词](../../README.zh-CN.md#第一次用)发给电脑上的 Codex 或 Claude Code。没有自己的项目或 GitHub 账号也能先用示例试一试。

已经装过的话，在 Codex 里说 `$easy-github 带我试一次示例`，在 Claude Code 里说 `/easy-github 带我试一次示例`。

### 给安装助手的操作步骤

1. 识别当前应用。检查系统是否为 macOS 或 Linux，Git 是否为 2.31 或更新版本，是否有 Python 3.11 或更新版本。缺少依赖时，用用户的语言说明接下来要做的第一件事。更改系统软件前先征得同意。无需其他编程工具、`gh`、登录或访问用户项目。
2. 先查看是否已经安装。将[公开仓库](https://github.com/ai-shifu/easy-github)下载到用户项目之外的新临时目录。保留已有的自定义安装和软链接。遇到版本不一致时停下，避免另装一份。
3. 在临时仓库中按当前应用**只运行一条**对应命令。如果 `python3` 太旧，改用已安装的合适版本。

   | 应用 | 安装并运行示例 |
   |---|---|
   | Codex | `python3 scripts/install_skill.py --target codex --try-it` |
   | Claude Code | `python3 scripts/install_skill.py --target claude --try-it` |

4. 用日常语言说明实际结果。`installed` 或 `unchanged` 表示文件已核对，只有 `example.status=passed` 才表示示例通过。展示原件、交付稿和草稿的标题，说明这是本地模拟。如果应用还没列出该技能，提示新开会话并给出上面对应的试用语句。只清理自己创建的临时仓库。

为 Codex 安装时，`--try-it` 也会检查 `~/.agents/skills/easy-github`。如果共享安装或其软链接指向的内容与安装包完全一致，就直接复用。如果发现多份安装、失效链接或不同内容，保留现状，等用户决定如何处理。

## 手动安装

### 环境要求

| 使用方式 | 需要什么 |
|---|---|
| 本地代码管理 | macOS/Linux、Python 3.11+、Git 2.31+，以及已有提交的本地 Git 项目 |
| 在 AI 工具中使用 Skill | 支持本地 Skill 的工具，例如 Codex 或 Claude Code |
| 可选的外部 CLI runner | 你要调用的 Codex、Claude Code 或 Copilot CLI 已安装且能正常使用 |
| GitHub 测试仓库集成 | 已登录的 `gh`，以及符合限制的目标测试仓库 |

当前程序使用 `fcntl` 进行状态锁定，不支持原生 Windows。无需额外安装 Python 运行依赖。CI 测试 Python 3.11 和 3.13。请使用 UTF-8 终端和区域设置（locale），确保非 ASCII 路径和参数正确传递。

### 从仓库安装

克隆默认的 `main` 分支：

```bash
git clone https://github.com/ai-shifu/easy-github.git
cd easy-github
```

### Codex

```bash
python3 scripts/install_skill.py --target codex
```

默认安装到 `~/.codex/skills/easy-github/`；若配置了 `CODEX_HOME`，使用其 `skills/easy-github/` 目录。安装器会输出实际路径。

在 Codex 中使用 `$easy-github`：

```text
用 $easy-github 查看这个项目的代码协作状态，先不要修改业务代码。
```

### Claude Code

```bash
python3 scripts/install_skill.py --target claude
```

安装位置为 `~/.claude/skills/easy-github/`。在 Claude Code 中使用：

```text
/easy-github 帮我为这项改动准备独立工作目录。
```

Claude Code 的 Skill 位置和调用方式见[官方说明](https://code.claude.com/docs/en/skills)。Skill 可在 Claude Code 内直接管理工作；可选 runner 的认证和可用性仍取决于你的本机环境。

### 自定义目录

`--dest` 指定最终的 Skill 文件夹，不是其父目录：

```bash
python3 scripts/install_skill.py --dest /absolute/path/to/skills/easy-github
```

使用支持 Skill 的其他工具时，先确认该工具的安装目录和调用方式。支持通过 runner 启动某款编程 CLI，不代表已经为该工具安装了原生 Skill。

安装器会校验包内文件。若目标已是完全相同的安装，则不改动；若已有内容不同，则停止，避免覆盖你的修改。升级前可先备份或移走旧安装，再安装新版本。业务状态和工作目录应放在安装目录之外，不能一起覆盖或迁移。

### 从安装包手动安装

仓库提供 [dist/easy-github.skill](../../dist/easy-github.skill)。它是 ZIP 文件，内部只有一个 `easy-github/` 顶层文件夹。

1. 下载并解压安装包；如解压软件不识别扩展名，可先将副本改名为 `.zip`。
2. 将整个 `easy-github/` 文件夹复制到目标工具的 Skills 目录。
3. 确认目录内存在 `SKILL.md`、`scripts/`、`references/`、`manifest.json` 和 `LICENSE`。

不要只复制 `SKILL.md`，也不要把已有项目的状态库、日志或凭据放进 Skill 目录。

## 核验安装

在安装好的 Skill 目录中运行示例，无需打开自己的项目。

```bash
python3 scripts/try_it.py
```

成功时，会看到 `"status": "passed"` 和 `Hello`、`Welcome`、`Draft` 三个标题。脚本会创建临时的本地 Git 项目，模拟编辑，核对保存的版本，最后清理临时文件。全程不调用模型或访问 GitHub。

准备好后打开自己的项目。Skill 能找到默认位置和已有的任务目录。曾经指定过其他状态目录时，从源项目重新开始需要说明那个位置。详细步骤见[本地工作流](../../skills/easy-github/references/zh-CN/workflow.md)。

## 卸载

确认不再需要该安装后，删除安装器报告的 `easy-github/` 文件夹即可。不要删除业务状态目录或其中的工作空间；卸载 Skill 不代表这些改动已经被接受或备份。
