# 找回已有的 Easy GitHub 草稿

[English](../local.md) | 简体中文 · [技能说明](skill.md)

只用于找回 Easy GitHub 已经保存的工作。普通项目使用编程助手的 Git 工具。原文件夹、草稿和历史留在原处。不重新初始化，不在受管理的草稿中直接执行 Git 写入。

## 找到目标版本

从包内顶层 `SKILL.md` 所在目录按绝对路径运行 `scripts/local.py`。使用原文件夹或当前草稿。已知自定义历史位置时，在子命令前加 `--state "<历史目录>"`。按成功返回的 JSON 原值使用编号。

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" inspect
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" history --work "<id>"
```

- 找不到对应历史时停止。按 `work_id` 或 `tasks` 中的标题找到任务。含有 `saved_versions` 的是本机任务，值可以为零。团队记录见[团队历史](workflow.md)。
- 核对工作目录、`versions`、`draft_matches` 和 `excluded`。用当前助手说明差异。有歧义时用名称或时间询问。要撤回上次受保护的修改时，使用确切的 `before_edit` ID。它已在 `draft_matches` 中时无需恢复。不按列表位置猜测。
- 只查询就到此为止。恢复前核对目标范围，确认外部写入已停止后才能声明 `--handoff`。该选项无法停止写入。受管理的草稿覆盖整个任务，不能把子目录请求擅自扩大到整个项目。

## 按需恢复或取回文件

```bash
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" restore --work "<id>" --attempt <attempt> --version "<版本ID>" --handoff --lang zh-CN
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" export --work "<id>" --version "<版本ID>"
python3 "<技能目录>/scripts/local.py" --source "<文件夹>" export --work "<id>" --version draft --attempt <attempt> --fingerprint "<fingerprint>" --handoff
```

只执行用户要求的操作。恢复时先保存 `backup`，再打开新的 `workspace`。从原文件夹或新目录回读 `history`，核对目标已在 `draft_matches` 中，备份已在 `versions` 中。备份可以撤销恢复。保留原工作目录及被跳过的文件。中断或返回 `preview_error` 时先查历史，避免重复操作。

要单独取回文件时，使用已选版本的确切 ID，或所选草稿当时的尝试次数和指纹。内容有变化时先停下。核对 `status=exported`、`files` 和 `destination`，给出本机路径并说明重要遗漏。副本不含版本历史。不覆盖原件，不上传私人文件。
