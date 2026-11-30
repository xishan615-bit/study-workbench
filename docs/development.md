# 项目说明

应用绑定本机回环地址。浏览器显示复习讲义和问答，服务端把学习记录保存到当前工作区。实时问答使用本机 Codex CLI，只提交当前知识点、选中的原句、近期对话和相关笔记。

```mermaid
flowchart LR
  lesson["课程知识树"] --> page["复习页面"]
  page -->|选句提问| tutor["问答"]
  tutor -->|回答和草稿| page
  page -->|保存位置、对话和笔记| local["本机学习记录"]
  local -->|重新打开| page
  local -->|已确认笔记| export["离线阅读版"]
```

## 内容和状态

工作台优先读取工作区内的 `course.local.json`，其中 `groups` 是章节下的小节，`nodes` 是知识点，`pages` 是逐页索引，`meta` 提供章节清单和 PDF 总页数。可参考 [全课模式的测试示例](../tests/test_workbench.py)。内置演示数据在 `study_workbench/lessons/probability.py`。

知识点用稳定 ID 关联对话和笔记。`beginner` 是可选的零基础讲解段落数组，`refs` 记录对应的 PDF 页码。修改讲解或英文表达时保留原 ID。如果拆分或合并知识点，先确定旧笔记对应的条目。

本机状态保存当前知识点、阅读位置、最近选句，以及各知识点的对话、未确认草稿和已确认笔记。导出的阅读版包含知识点和已确认笔记。原课件与具体的导入配置由本机工作区管理。

课程讲解、原页对照与练习的编写方式见 [课程讲解编写指南](lesson-authoring.md)。

## 开发与验证

在仓库根目录运行下面的命令。

```sh
python -m study_workbench --build
python -m unittest discover -s tests -v
```

测试使用临时工作区和替身问答服务，可在没有课程 PDF 或 Codex 登录的环境运行。改动包含浏览器交互时，再试一轮「选句、提问、保存、重开、导出」。

每次启动时复习页会从当前代码重新生成。可通过 `--workspace` 指定独立的工作区，用于试改或演示。
