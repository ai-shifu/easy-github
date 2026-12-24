# 本机副本、留版与恢复

[English](../local.md) | 简体中文 · [技能说明](skill.md)

个人试改默认走这里。普通文件夹、带有未提交修改的 Git 项目、还没有提交的项目都可以。由助手执行包内命令，按成功返回的 JSON 原值替换占位符。以顶层 `SKILL.md` 所在目录为技能目录，无需用户输入路径或编号。

## 选对文件

优先使用用户点名的文件夹，未指定时用当前打开的项目。选择原件的子目录就只处理该子目录。已有草稿按整个草稿记录版本。遇到 `draft_subfolder` 时说明范围，让用户选择打开整个草稿或从原件中对应的子目录开始，不擅自扩大范围。缺少项目或对象不明确时才询问。只能带上已经存盘的文件。

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" inspect
```

- 这一步只检查，不初始化。只问文件清单就到此为止。查看 `files`、`bytes` 和 `excluded`，提醒用户注意范围异常和重要遗漏，需要时再列完整清单。核对用户特意提到的内容。范围不对、可能有敏感内容或缺少关键文件时先停下核实。
- 已修改和新增的文件以磁盘为准，删除的文件不会回来。应用选中范围内的 `.gitignore` 规则并保留这些普通规则文件。默认跳过常见凭据文件名、日志、工具状态、缓存、链接、Git 内部文件、嵌套仓库和特殊文件。按名称筛选无法识别所有秘密。不要上传预览或历史目录。
- 继续工作时，对原文件夹或当前草稿执行 `inspect`。使用打开的草稿的 `work_id`，或按任务名在 `tasks` 中找到对应的 `id`。带有 `saved_versions` 字段的都是本机任务，包括值为零的任务。即使换了新对话，匹配明确就用下方的 `history`，有歧义才按标题让用户挑。团队交付走[团队工作流](workflow.md)。查不到旧任务时，不要新建来代替。
- 新任务的历史目录默认在文件夹旁边。如果文件夹属于更大的 Git 项目，历史放在整个项目外。保留原文件夹和返回的 `state`。已知自定义位置时，在各子命令前加 `--state "<历史目录>"`，放在源目录、所在仓库和安装目录之外。工具需要额外的写入权限时解释原因，不转而修改原件。

## 开始或继续

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" begin --fingerprint "<fingerprint>" --title "<任务名>" --tool "<当前工具>"
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" history --work "<id>"
```

用户通过技能发起新的修改时，从原文件夹运行 `begin`。无需另外要求用户创建副本。传入 `inspect` 返回的 `fingerprint`，后续用 `begin` 返回的 `id` 作为 `--work`。起始文件留作第 1 版。遇到 `folder_changed` 时重新检查文件和范围。新任务使用当前磁盘文件，已有草稿独立保留，原件的后续修改不会自动同步进来。

## 每轮修改前保留起点

仅在确实要改动时执行。每轮用户要求的修改执行一次，第一轮也要执行。先确认外部写入已停止，回读本任务的 `history`，核对工作目录、文件范围和重要遗漏。使用当前的 `attempt` 和 `fingerprint`。

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" before-edit --work "<id>" --attempt <attempt> --fingerprint "<fingerprint>" --handoff
```

- 程序核验并复用内容相同的版本，或用 Git 将纳入范围的当前文件存为 `checkpoint`。记录本轮修改前的确切版本，无需用户命名或额外操作。
- 确认 `status=protected` 且返回的版本指纹匹配后，将返回的 `workspace` 和用户原始需求交给编程工具。只在该目录修改和测试。出现 `draft_changed` 时重新核对草稿，先处理意外变化。保护失败就停止修改。
- 查询、留版、恢复、导出都不执行这一步，以免重设修改起点。此操作无法保护被排除的文件，也不会监控其他编辑器。

## 每次修改都用新预览收尾

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" edited --work "<id>" --attempt <attempt> --lang zh-CN
```

编程工具停写后，每次都主动执行这一步，无需用户提出。程序读取当前草稿并生成新的私密预览。此步骤由助手执行，不在后台监控其他编辑器。留版和恢复已自动返回新的 `preview`，给出静态文件对比链接。实际运行结果以编程工具的检查为准。保留结果的 `fingerprint` 和 `attempt` 供导出使用。若出现 `preview_error`，原操作已完成，只重试预览。

## 留存、比较与恢复

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" save --work "<id>" --attempt <attempt> --label "<版本名>" --handoff --lang zh-CN
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" preview --work "<id>" --lang zh-CN
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" restore --work "<id>" --attempt <attempt> --version "<版本ID>" --handoff --lang zh-CN
```

- 撤回刚才的修改时，重新读取本任务的 `history`，使用确切的 `before_edit` ID。如果它已在 `draft_matches` 中，说明所选文件与修改前一致。如果缺失或有歧义，先对比可用版本，必要时才请用户选择。成功恢复后会清除此标记。想撤销恢复时用该次的 `backup`。
- 用用户起的名字，或用一句话概括改动。留版或恢复前，确认写入已停止，核对当前尝试和重要遗漏。之后才能使用 `--handoff` 声明停写。这个选项不会主动停止写入。留版只保存在本机。
- `versions` 按返回顺序从第 1 版开始显示。结合名字、时间、效果和 `draft_matches` 说明原件快照、留存版、修改前自动保存、恢复前备份与草稿。最后一项 `draft` 是当前草稿，序号可能变化。恢复时用本任务已保存版本的确切 ID。有歧义先核实，无需用户提供内部编号。
- 给出 `preview` 返回的本地文件链接。英文使用 `--lang en`。可用 `--version "<版本ID>"` 预先选中一版。预览保留生成时的文件内容，请保持私密。支持 UTF-8 文本和静态 HTML，不运行项目脚本，不加载外部资源。每版最多列出 500 个文件，单文件内容上限 256 KiB，各版共享 4 MiB 预算。二进制和超出限制的文件可能只显示文件名。修改后重新生成预览。
- 恢复先保存 `backup`，再打开新 `workspace`。旧目录连同跳过的文件一并保留，只在新草稿继续操作。每次改变后从原文件夹或新目录回读 `history`。确认目标版本出现在 `draft_matches`，备份也已列出。中断时先查看历史再重试。告诉用户哪些文件还在、怎么找回备份。此流程不覆盖或发布原件。

## 把成果带走

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" export --work "<id>" --version "<已保存版本ID>"
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" export --work "<id>" --version draft --attempt <attempt> --fingerprint "<fingerprint>" --handoff
```

核对本任务中的目标版本。原件、留存版和备份都可以直接导出，无需先恢复。导出当前草稿时先确认停写，使用用户选中预览对应的尝试次数和指纹。如果版本不明确或草稿已变，先给新预览并核实用户想要哪份，不擅自换成最新文件。检查范围、私密内容和遗漏。选中的文件即使因过大而无法显示，也会导出。

默认在 `~/Easy GitHub/Exports` 里新建文件夹，重名自动编号。用户指定位置时加 `--dest "<新文件夹的绝对路径>"`。不覆盖、不发布、不带历史。核对 `status=exported`、`files` 和 `destination`，给出文件夹链接。有 `entrypoint` 时一并给出。导出文件夹独立使用，有些项目仍需安装依赖或运行服务。要带着历史继续修改，请重新打开原项目。
