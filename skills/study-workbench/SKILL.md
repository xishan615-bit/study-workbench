---
name: study-workbench
description: Build or upgrade a local Mind-Map Study Workbench from course slides/PDFs with hierarchical concept trees, side-by-side bilingual slide decoding, inline plain-Chinese jargon tooltips, interactive visual sandboxes, exam sketching drills, and printable A4 cheat sheets. Use when the user wants to review a university course, turn dense slides/PDFs into a structured study workbench, or fix abstract/scattered AI study notes.
---

# Study Workbench — 结构化思维导图课程复习台构建指南

当用户需要把一门大学课程（特别是理工、统计、机器学习、计算机等高密度英文 PPT 课程）改造成真正能学懂、抓得住考点的本机复习工作台时，遵循以下架构与内容铁律。

## 核心原则（反“鸡肋摘要”铁律）

1. **先抓考情与主线，拒绝盲目全量烧 Token**：
   - 先看期末/考试说明页（考试范围、题型如单选/手绘作图/计算、是否允许带 A4 小抄），优先以老师浓缩后的总复习 PDF 或核心讲次为数据源，绝不对几百页重复/事务页做低质量批量扩写。
2. **严禁扁平谜语目录，必须建立真实树状思维导图**：
   - 严禁用散文提问式标题当分类（如“要把哪些留下来？”）。
   - 每个章节必须有 1 个根总纲节点（`role: "overview"`, `parent: null`），下挂清晰树状子节点：通过 `parent`、`role`（`overview` / `family` / `method` / `variant` / `metric` / `diagnostic`）和 `edgeLabel`（演进箭头原因，如 `"嫌 2^p 穷举太慢 → 贪心近似"`）彻底分清谁是谁的子类、谁是改进变体、谁只是评估裁判。
   - 顶层配「全课进化主线总谱（`masterTracks`）」，把跨讲次的演进逻辑串成 2–4 条清晰主线。
3. **同屏原页 PPT ＋ 中英双语逐条对照（防 AI 漏细节）**：
   - 用 PyMuPDF 将课件每页渲染为 `page-build/pXX.jpg`，通过 HTTP `/page-build/pXX.jpg` 按需加载（不要把几十 MB 图片全塞进 HTML Base64）。
   - 右侧固定栏默认同屏显示当前节点对应的原页 PPT，下方必须同时给出：
     1. **本页逐点破译（`slideGuide`）**：提炼核心考点与公式/图表读法；
     2. **本页课件中英双语逐条对照（`meta.pageBilingual`）**：每条清洗后的英文原句下紧跟自然中文翻译，方便用户核对 AI 有没有漏细节，并支持划词追问。
4. **零黑话“人话拆解” ＋ 行内术语气泡词典**：
   - 讲解正文支持 KaTeX 数学公式（并配离线降级渲染），遵循「族谱坐标（`position`）→ 痛点与极简数字手算（`intuition`）→ 同门横向对比表（`comparison`，专杀单选）→ 考场暗雷（`traps`）→ 交互式自测单选（`mcq`）」。
   - 全站内置行内专有名词“说人话”气泡词典（`GLOSSARY`：大白话定义 + 生活类比），自动给正文、对比表、双语原文中的专业术语加虚线下划线，悬停/点击即刻解码，消除“谜语感”。
5. **抽象概念靠交互沙盘，作图题靠遮挡默画，闭卷考靠双面 A4 小抄**：
   - 对最抽象的动态关系嵌入轻量原生 SVG 交互沙盘（如滑块调参数观察曲线/边界实时变化）。
   - 若考试含画图题（Sketching），单独提供「必考画图特训」视图（典型考法 + 坐标轴 + 踩分要素 + 扣分死穴 + 一键遮住原图默画）。
   - 若考试允许带小抄，提供双栏 `@media print` 优化的「双面 A4 救命小抄」视图，并自动汇入用户在各节点随手记的个人笔记。
6. **助教侧边栏直出可交互 HTML/SVG 卡片**：
   - 助教回复中的 `html` / `svg` 代码块在侧边栏直接通过沙盒 `iframe`（`sandbox="allow-scripts"`）内嵌渲染，自动适配高度并支持弹窗「放大看」、Blob「新窗口」全屏打开、切换「源码」与一键「复制」，无需用户手动存为本地 `.html` 文件。

## 仓库与去敏规范

- 仓库：`xishan615-bit/study-workbench`（克隆后本地扩展；本技能源文件在 `skills/study-workbench/SKILL.md`）。安装：把 `skills/` 下的目录复制到你 AI 的技能目录（如 `~/.agents/skills/` 或 `~/.claude/skills/`）。工作台代码在仓库根目录，`lecture-deck/` 是配套的讲义生成器。
- **严禁将具体课程资料推上 GitHub**：所有课程 PDF、`page-build/` 渲染图、`course.local.json`、`学习记录-本机.json` 及导出的课程 HTML 均留在 `.gitignore` 中，仓库源码中不写死具体课程代码、校名、老师名或考试日期，统一通过 `course.local.json` 的 `meta` 字段动态注入。

## 标准交付与验证步骤

1. 渲染 PDF 至 `page-build/pXX.jpg`（宽度约 1080px，JPEG 质量 78）；
2. 生成并通过 `study_workbench.course.load_course` 校验 `course.local.json`（确认所有 `parent`、`refs`、连续页码 `1..N` 合法）；
3. 运行 `python -m study_workbench --build` 与 `python -m unittest discover -s tests -v`；
4. 启动本机服务 `python -m study_workbench --port 8751` 并校验 `/` 与 `/page-build/pXX.jpg` 返回 200。
