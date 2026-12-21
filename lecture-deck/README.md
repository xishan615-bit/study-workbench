# lecture-deck · 一章一份 PDF → 一份独立精讲 HTML

把课程课件（PDF）改写成**可独立打开、可打印、不依赖任何服务**的「本章精讲」页面：
先识别知识点，再用一个场景把整章讲通，最后给考点与自测。

这个目录只做这一件事，**不依赖**任何课程复习工作台；它被设计成「一次只处理一份 PDF」，
所以每次产出的内容都足够聚焦。

## 快速开始

```powershell
# 1) 只读一份 PDF，抽出逐页文本
python tools/build_deck.py --pdf "C:\path\to\your\lecture01.pdf" --extract-only

# 2) 读 _text/<文件名>.txt，写 JSON（结构见 docs/生成流程.md）
# 3) 渲染 + 自动校验（占位符/外链/SVG/锚点）
python tools/build_deck.py --pdf "C:\path\to\your\lecture01.pdf" `
    --data courses/example/decks/lec01.json `
    --out  courses/example/Lecture-1-Example.html

# 4) 只校验
python tools/build_deck.py --check courses/example/Lecture-1-Example.html

# 整门课一次重建（内部仍是一份一份读）
python tools/build_all.py --course courses/example/course.json
```

产出的 HTML 双击即可看，不需要服务器；`index.html` 是讲义库首页。

## 目录

```
template/deck.html          统一版式（CSS、目录、头部、自查表脚本）
tools/deck.py               核心：抽取 / 渲染 / 校验 / 建索引
tools/build_deck.py         单份 CLI（--pdf 只能给一个）
tools/build_all.py          按课程清单批量（每份仍单独构建）
docs/生成流程.md            7 步流程、质量红线、JSON 结构
docs/PROMPT.md              直接投喂给模型的提示词
courses/example/course.json 最简课程清单（PDF ↔ 数据 ↔ 输出）
courses/example/decks/      示例数据（可完整复现）
tests/test_pipeline.py      模板、渲染、校验、清单一致性
```

## 三条铁律

1. **一次一份 PDF**：`--pdf` 只接受一个路径，JSON 里的 `source.pdf` 必须同名、页数必须一致，否则直接报错退出。
2. **产物自包含**：单文件 HTML，无外链、无 CDN、无外部图片；图一律手写 SVG。
3. **没有例子/数据的段落删掉**：每节必须有具体数字、表或图。

## 一讲是怎么组织的

| 区块 | 内容 |
|---|---|
| ① 本章在讲什么 | 8–12 个知识点：图标 + 名称 + 一句话 + 页码 |
| ② 换一种讲法 | 6–9 个「判断句」，每节 = 判断标准 + 具体例子（表/手算/SVG）+ 口诀 + 反例 |
| ③ 考点清单 | 8–12 行：考点 / 常见问法 / 踩分点 / 页码 |
| ④ 自测 | 3–5 题折叠答案 + 6–10 条交卷自查 |

## 新增一讲

1. 在 `courses/<课程>/decks/` 放数据 JSON，`source.pdf` 写文件名、`source.pages` 写页数；
2. 在 `course.json` 的 `decks` 里加一条（chapter / pdf / data / out）；
3. `python tools/build_all.py --course courses/<课程>/course.json`。

## 校验能挡住什么

- 模板占位符没替换、目录锚点缺失；
- 出现 `http(s)://` 外链（离线要求）；
- 任何一张 SVG 不是合法 XML；
- 页数与 JSON 声明不一致、PDF 与 JSON 不是同一份。

这些都由代码检查，**不靠人眼**。

## 打印

每份讲义自带打印样式（隐藏目录、避免分页断裂），浏览器「打印 → 另存为 PDF」即可；
A4 黑白打印时正文、表格、SVG 都保持清晰，因为所有图都是矢量。
