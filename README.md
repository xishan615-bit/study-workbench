# Study Workbench · 思维导图课程复习工作台

一个运行在本机的结构化课程复习工作台，专为攻克高密度理工/统计/机器学习英文课件设计。拒绝扁平零散的纯文本摘要，通过**交互式思维导图、同屏原页中英双语对照、行内黑话翻译官、交互直觉沙盘、作图题特训与双面 A4 小抄打印**，把零散 PPT 变成真正看得懂、记得住的知识体系。

## 核心特性

- **全景与分章思维导图**：用真实多级树状结构呈现概念之间的父子包含、演进改进（`↳ 演进原因`）与角色定位（`总纲 / 流派 / 模型 / 改进变体 / 评判裁判 / 诊断排雷`），告别扁平流水账。
- **深度拆解 + 同屏原页 PPT 破译**：支持 KaTeX 数学公式渲染、同门对比表与交互式单选题自测；右侧固定同屏显示高清原页课件，下方提供**逐点破译**与**中英双语逐条对照**，不遮挡阅读，随时核对防漏细节。
- **全站“黑话翻译官”**：内置高频专有名词大白话词典（含生活类比），正文中所有术语自动标虚线下划线，悬停或点击即刻弹出通俗解释，也可一键打开全局词典搜索。
- **内置交互直觉沙盘**：针对抽象概念（如偏差-方差 U 型曲线、虚拟变量与交互项、L1 菱形 vs L2 圆形约束、自然样条边界方差、SVM 软间隔松弛变量）提供可拖动参数的实时 SVG 沙盘。
- **手绘作图题特训 & 双面 A4 小抄**：支持一键遮挡原图默画自测踩分点；自动汇总核心公式与个人笔记，支持双栏 A4 打印/导出 PDF。
- **划词追问 & 离线导出**：选中讲解或原文任意句子即可向本机助教追问；学习进度、做题记录与笔记保存在本机工作区，并可导出离线阅读版 HTML。

## 快速开始

需要 Python 3.10 或更新版本。

```sh
python -m study_workbench
```

Windows 可直接双击 `打开复习.cmd`。

- **内置示例**：克隆后无须额外文件即可运行内置概率统计示例。
- **接入你自己的课程（全本地、不入库）**：在工作区放入 `course.local.json` 与原课件 PDF，运行 `python -m study_workbench --pdf 你的课件.pdf` 即可渲染 `page-build/` 并生成本地复习台（`.gitignore` 默认忽略所有课程 PDF、渲染图、`course.local.json` 与个人学习记录）。

## 给 AI 安装 Skills

仓库里有两份可直接安装的技能，安装后你的 AI 就能按这套方法替你处理**自己的**课件：

- `skills/study-workbench/SKILL.md` —— 把课程 PDF 变成思维导图复习工作台
- `skills/lecture-deck/SKILL.md` —— 把**一份** PDF 变成一份独立精讲 HTML

```powershell
# 复制到你的 AI 技能目录（二选一，按你用的客户端）
xcopy /E /I skills "%USERPROFILE%\.agents\skills"
xcopy /E /I skills "%USERPROFILE%\.claude\skills"
```

装好后直接对 AI 说：
「用 study-workbench 技能，根据我的 PDF 建一门课的复习工作台」
或「用 lecture-deck 把这一份 PDF 做成精讲」。

技能只包含方法、模板和脚本；**不包含任何课程资料**。别人把 `course.local.json` 和 PDF 放进自己的本地工作区就行。

## 讲义生成器（lecture-deck）

`lecture-deck/` 是与工作台配套的单文件讲义生成器：模板 + 构建脚本 + 校验 + 示例，运行方式见 [lecture-deck/README.md](lecture-deck/README.md)。

## 项目结构

| 路径 | 内容 |
| --- | --- |
| `study_workbench/app.py` | 本机服务、静态课件按需服务、问答接口、学习记录与离线导出 |
| `study_workbench/course.py` | 课程数据加载、树状层级与页码连续性校验 |
| `study_workbench/lessons/` | 内置演示课程数据 |
| `study_workbench/web/workbench.html` | 思维导图、同屏课件破译、黑话气泡、交互沙盘、作图特训与 A4 小抄前端 |
| `tests/` | 状态持久化、问答上下文、课程加载与导出边界测试 |
| `skills/` | 可安装的 AI 技能（study-workbench / lecture-deck） |
| `lecture-deck/` | 单 PDF → 独立精讲 HTML 的模板、脚本、示例与测试 |

详细编写规范见 [课程讲解编写指南](docs/lesson-authoring.md)，开发与验证说明见 [项目说明](docs/development.md)。
