# 参与开发

[English](CONTRIBUTING.md) | [简体中文](CONTRIBUTING.zh-CN.md)

先通过 issue 描述问题或提出改进。修改时使用独立分支，完成相关验证后提交非草稿 PR；不要直接推送或主动合并到 `main`。

## 语言约定

提问、讨论改动或与 AI 工具协作时，可以使用你习惯的语言。PR 标题、PR 描述和文档默认使用英文，方便不同语言背景的贡献者审查。

英文文档是维护基线。简体中文译本位于 `README.zh-CN.md`、`CONTRIBUTING.zh-CN.md`、`docs/zh-CN/` 和 `skills/easy-github/references/zh-CN/`。请保持语言切换和相对链接有效。修改行为或操作说明时，同时更新两种语言，保留一致的能力边界、验证要求和事实区分。

编程助手直接安装 [Skill 目录](skills/easy-github/)。直接编辑 `SKILL.md`、[简体中文译本](skills/easy-github/references/zh-CN/skill.md) 和 `agents/openai.yaml`，只保留一个入口。命令、ID 和用户内容保持原样。新增译本时，链接对应的英文原文并更新[目录检查](tests/test_skill_directory.py)。

## 验证

Skill 无需构建。贡献者使用 Python 和 Git 运行离线检查。

```bash
python3 -m unittest discover -s tests -v
```

检查安装目录是否只包含预期文件，两份 `LICENSE` 是否一致。恢复链接要指向固定、完整且兼容的版本。不得绕过归档适配器对测试仓库、交付记录和精确版本的校验。

离线测试使用临时仓库和模拟响应。不要提交凭据、个人日志或工作状态。区分模拟、真人评审和外部 AI 实际执行。真实联调只能使用明确指定的测试仓库，并核对涉及的精确提交。
