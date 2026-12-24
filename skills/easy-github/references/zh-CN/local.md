# 本机副本、留版与恢复

[English](../local.md) | 简体中文 · [技能说明](skill.md)

个人试改默认走这里。普通文件夹、带有未提交修改的 Git 项目、还没有提交的项目都可以。由助手执行包内命令，按成功返回的 JSON 原值替换占位符。以顶层 `SKILL.md` 所在目录为技能目录，无需用户输入路径或编号。

## 没有项目也能开始

```bash
python3 "<技能目录>/scripts/local.py" bakery --lang zh-CN --tool "<当前工具>"
```

英文用 `--lang en`。不需要项目路径。程序在 `~/Easy GitHub/Bakery` 创建或找回面包房练习，历史在旁边。再次打开保留已有草稿和原先的内容语言。使用返回的 `source`、`work_id`、`attempt`、`workspace` 和 `preview`。只在 `workspace` 里修改。不覆盖无关文件夹，也不重置已有练习。临时自检与此分开。

用户主目录本身属于 Git 项目，或默认位置已被占用时，保留原状。用用户选定的项目外位置，在安装命令（带 `--bakery`）或 `local.py bakery` 后加 `--library "<练习文件夹绝对路径>"`。上级目录应已存在。保存这个位置供下次继续使用。原件、历史和默认导出目录 `Exports` 都在这里。

## 选对文件

优先使用用户点名的文件夹，未指定时用当前打开的项目。选择原件的子目录就只处理该子目录。已有草稿按整个草稿记录版本。遇到 `draft_subfolder` 时说明范围，让用户选择打开整个草稿或从原件中对应的子目录开始，不擅自扩大范围。缺少项目或对象不明确时才询问。只能带上已经存盘的文件。

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" inspect
```

- 这一步只检查，不初始化。只问文件清单就到此为止。查看 `files`、`bytes` 和 `excluded`，用日常语言简述范围和重要遗漏。核对用户特意提到的内容，例如营业时间。范围不对、可能有敏感内容或缺少关键文件时先停下核实。
- 已修改和新增的文件以磁盘为准，删除的文件不会回来。应用选中范围内的 `.gitignore` 规则并保留这些普通规则文件。默认跳过常见凭据文件名、日志、工具状态、缓存、链接、Git 内部文件、嵌套仓库和特殊文件。按名称筛选无法识别所有秘密。不要上传预览或历史目录。
- 在新对话中重新打开原文件夹或当前草稿，按 `work_id` 或 `tasks` 中的任务名找回。带有 `saved_versions` 字段的都是本机任务，包括值为零的任务。匹配明确就用下方的 `history`，有歧义才按标题让用户挑。团队交付走[团队工作流](workflow.md)。查不到旧任务时，不要新建来代替。
- 新任务的历史目录默认在文件夹旁边。如果文件夹属于更大的 Git 项目，历史放在整个项目外。保留原文件夹和返回的 `state`。已知自定义位置时，在各子命令前加 `--state "<历史目录>"`，放在源目录、所在仓库和安装目录之外。工具需要额外的写入权限时解释原因，不转而修改原件。

## 开始或继续

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" begin --fingerprint "<fingerprint>" --title "<任务名>" --tool "<当前工具>"
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" history --work "<id>"
```

只有用户想要新副本时才从原文件夹运行 `begin`，起始文件留作第 1 版。遇到 `folder_changed` 时重新检查文件和范围。新任务使用当前磁盘文件，已有草稿独立保留，原件的后续修改不会自动同步进来。

修改前回读 `history`，把**当前** `workspace` 和用户需求交给当前编程工具。只在那里修改和测试，管理程序不生成业务代码。核对实际效果。每次改完主动给新预览链接。需要运行的应用另在副本里测试。

## 每次修改都用新预览收尾

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" edited --work "<id>" --attempt <attempt> --lang zh-CN
```

编程工具停写后，每次都主动执行这一步，无需用户提出。程序读取当前草稿并生成新的私密预览。此步骤由助手执行，不在后台监控其他编辑器。留版和恢复已自动返回新的 `preview`，直接给链接，提醒旧页面保持原样。保留结果的 `fingerprint` 和 `attempt` 供导出使用。若出现 `preview_error`，原操作已完成，只重试预览。

## 留存、比较与恢复

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" save --work "<id>" --attempt <attempt> --label "<版本名>" --handoff --lang zh-CN
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" preview --work "<id>" --lang zh-CN
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" restore --work "<id>" --attempt <attempt> --version "<版本ID>" --handoff --lang zh-CN
```

- 用用户起的名字，或用一句话概括改动。留版或恢复前，确认写入已停止，核对当前尝试和重要遗漏。之后才能使用 `--handoff` 声明停写。这个选项不会主动停止写入。留版只保存在本机。
- `versions` 按返回顺序从第 1 版开始显示。结合名字、时间、效果和 `draft_matches` 说明原件快照、留存版、备份与草稿。最后一项 `draft` 是当前草稿，序号可能变化。恢复时用本任务已保存版本的确切 ID。有歧义先核实，无需用户提供内部编号。
- 给出 `preview` 返回的本地文件链接。英文使用 `--lang en`。可用 `--version "<版本ID>"` 预先选中一版。页面包含生成时的文件内容，请保持私密。支持 UTF-8 文本和静态 HTML，不运行项目脚本，不加载外部资源。每版最多列出 500 个文件，单文件内容上限 256 KiB，各版共享 4 MiB 预算。二进制和超出限制的文件可能只显示文件名。修改后重新生成预览。
- 恢复先保存 `backup`，再打开新 `workspace`。旧目录连同跳过的文件一并保留，只在新草稿继续操作。每次改变后从原文件夹或新目录回读 `history`。确认目标版本出现在 `draft_matches`，备份也已列出。中断时先查看历史再重试。告诉用户哪些文件还在、怎么找回备份。此流程不覆盖或发布原件。

## 把成果带走

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" export --work "<id>" --version "<已保存版本ID>"
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" export --work "<id>" --version draft --attempt <attempt> --fingerprint "<fingerprint>" --handoff
```

核对本任务中的目标版本。原件、留存版和备份都可以直接导出，无需先恢复。导出当前草稿时先确认停写，使用用户选中预览对应的尝试次数和指纹。如果版本不明确或草稿已变，先给新预览并核实用户想要哪份，不擅自换成最新文件。检查范围、私密内容和遗漏。选中的文件即使因过大而无法显示，也会导出。

默认在 `~/Easy GitHub/Exports` 里新建文件夹，重名自动编号。用户指定位置时加 `--dest "<新文件夹的绝对路径>"`。不覆盖、不发布、不带历史。核对 `status=exported`、`files` 和 `destination`，给出文件夹链接。有 `entrypoint` 时一并给出。面包房的 `index.html` 可以双击离线打开，其他项目可能仍需安装依赖或运行服务。
