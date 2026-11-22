# SDSC5001 复习工作台

一个本机复习原型。第一章「概率与统计」有可搜索的知识树、中文详解、英文术语和题干。你可以选中一句话提问，把生成的复习笔记保存到相应知识点。重开页面时可以恢复阅读位置、对话和笔记。

## 电脑上开始复习

安装 Python 3.9 或更高版本。在 Windows 双击 `打开复习.cmd`，也可以在仓库目录运行下面的命令。首次运行会自动生成复习 HTML 并打开本机页面。

```powershell
python server.py
```

实时问答使用电脑上已登录的 Codex CLI。「试一条示例」可直接体验笔记和恢复流程。实时问答不可用时，页面会显示当前知识点的课件导读。

## 在本机导入原课件

仓库提供知识点和 PDF 页码索引。若要在页面里看到原课件，用自己的 `SDSC5001_Lecture 10 Course review.pdf` 运行：

```powershell
python -m pip install PyMuPDF
python server.py --pdf "C:\path\to\SDSC5001_Lecture 10 Course review.pdf"
```

导入会把 PDF 第 2–21 页写到本机 `page-build/`，再生成含原页的复习 HTML。原 PDF、原页图片、生成的 HTML、个人问答与笔记都被 Git 忽略。

## 调整与更新

- `chapter.py`：知识树、中文讲解、英文表达和逐页对应。已有知识点的 ID 用来关联本机记忆，调整文案时保留 ID。
- `template.html`：复习页、目录、问答面板和手机阅读版。
- `server.py`：本机保存、Codex 问答和 HTML 生成。

改完讲义或页面，运行 `python server.py --build` 后刷新。学习记录保存在本机 `学习记录-本机.json`，备份时可单独复制。点页面上的「下载阅读版」可导出包含已确认笔记的 HTML，方便在手机上离线看。
