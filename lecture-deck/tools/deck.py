"""Core of the lecture-deck pipeline: one PDF in, one standalone HTML out.

Design rules (enforced in code, not by hope):
  * one deck at a time - build_one() takes exactly one PDF;
  * the JSON must declare the same source file name and page count;
  * the rendered HTML is validated (placeholders, external links, SVG, anchors)
    before it is written;
  * nothing here imports the study workbench: this package is standalone.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "template" / "deck.html"
TEXT_DIR = ROOT / "_text"

PLACEHOLDERS = ("{{TITLE}}", "{{KICKER}}", "{{H1}}", "{{LEAD}}", "{{META}}", "{{TOC}}", "{{SECTIONS}}", "{{FOOTER}}")


class BuildError(RuntimeError):
    pass


def extract_text(pdf: Path, text_dir: Path | None = None) -> tuple[Path, int]:
    """Dump every page of *one* PDF to a page-marked text file."""
    try:
        import pymupdf
    except ImportError as exc:  # pragma: no cover
        raise BuildError("需要 PyMuPDF：python -m pip install PyMuPDF") from exc
    text_dir = Path(text_dir or TEXT_DIR)
    text_dir.mkdir(parents=True, exist_ok=True)
    target = text_dir / f"{pdf.stem}.txt"
    with pymupdf.open(pdf) as doc:
        chunks = [f"### p.{i}\n{page.get_text('text').strip()}\n" for i, page in enumerate(doc, 1)]
        pages = len(doc)
    target.write_text("\n".join(chunks), encoding="utf-8")
    return target, pages


def render(data: dict, template_path: Path | None = None) -> str:
    template = Path(template_path or TEMPLATE).read_text(encoding="utf-8")
    sections = data["sections"]
    toc = "\n".join(f'  <a href="#{s["id"]}">{s["toc"]}</a>' for s in sections)
    body = "\n\n".join(s["html"] for s in sections)
    meta = "".join(f"<span>{m}</span>" for m in data.get("meta", []))
    values = {
        "{{TITLE}}": data["title"], "{{KICKER}}": data["kicker"], "{{H1}}": data["h1"],
        "{{LEAD}}": data["lead"], "{{META}}": meta, "{{TOC}}": toc,
        "{{SECTIONS}}": body, "{{FOOTER}}": data.get("footer", ""),
    }
    for key, value in values.items():
        if key not in template:
            raise BuildError(f"模板缺少占位符 {key}")
        template = template.replace(key, value)
    return template


def validate(html: str) -> list[str]:
    problems = []
    if re.search(r"\{\{[A-Z0-9]+\}\}", html):
        problems.append("仍有未替换的模板占位符")
    if re.search(r"https?://", html):
        problems.append("含外部链接（要求离线自包含）")
    ids = re.findall(r'<section id="([^"]+)"', html)
    if not ids:
        problems.append("一个 section 都没有")
    if len(ids) != len(set(ids)):
        problems.append("section id 重复")
    for anchor in ids:
        if f'href="#{anchor}"' not in html:
            problems.append(f"目录缺少 #{anchor}")
    for index, svg in enumerate(re.findall(r"<svg\b.*?</svg>", html, re.S), 1):
        try:
            ElementTree.fromstring(svg)
        except ElementTree.ParseError as exc:
            problems.append(f"第 {index} 张 SVG 不合法：{exc}")
    return problems


def build_one(pdf: Path, data_path: Path, out_path: Path, template: Path | None = None,
              text_dir: Path | None = None) -> dict:
    """Build exactly one deck. Returns a small summary dict."""
    pdf, data_path, out_path = Path(pdf), Path(data_path), Path(out_path)
    if not pdf.is_file():
        raise BuildError(f"找不到 PDF：{pdf}")
    data = json.loads(data_path.read_text(encoding="utf-8"))
    source = data.get("source", {})
    if source.get("pdf") and source["pdf"] != pdf.name:
        raise BuildError(f"数据里的 source.pdf = {source['pdf']}，与传入的 {pdf.name} 不一致；一次只允许一份 PDF。")
    text_path, pages = extract_text(pdf, text_dir)
    if source.get("pages") and int(source["pages"]) != pages:
        raise BuildError(f"页数不一致：数据写 {source['pages']}，实际 {pages} 页。")
    html = render(data, template)
    problems = validate(html)
    if problems:
        raise BuildError("构建校验失败：\n - " + "\n - ".join(problems))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    return {"out": out_path, "pages": pages, "sections": len(data["sections"]),
            "svg": len(re.findall(r"<svg", html)), "bytes": len(html.encode("utf-8")),
            "text": text_path}


def check(path: Path) -> dict:
    html = Path(path).read_text(encoding="utf-8")
    problems = validate(html)
    if problems:
        raise BuildError("校验失败：\n - " + "\n - ".join(problems))
    return {"sections": len(re.findall(r'<section id="', html)),
            "svg": len(re.findall(r"<svg", html)), "bytes": len(html.encode("utf-8"))}


def rebuild_index(course_dir: Path, title: str = "本章精讲", subtitle: str = "",
                  exam: dict | None = None, weights: dict | None = None) -> Path:
    """Write index.html: exam-weight summary on top, cards grouped in tiers."""
    course_dir = Path(course_dir)
    weights = {str(k): int(v) for k, v in (weights or {}).items()}
    decks = sorted(course_dir.glob("第*讲-*-精讲.html"),
                   key=lambda p: int(re.match(r"第(\d+)讲", p.name).group(1)))
    cards = []
    for path in decks:
        html = path.read_text(encoding="utf-8")
        chapter = re.match(r"第(\d+)讲", path.name).group(1)
        h1 = re.search(r"<h1>(.*?)</h1>", html, re.S)
        kicker = re.search(r'<div class="kicker">(.*?)</div>', html, re.S)
        cards.append({
            "chapter": chapter,
            "file": path.name,
            "h1": re.sub(r"\s+", " ", h1.group(1)).strip() if h1 else path.stem,
            "kicker": re.sub(r"\s+", " ", kicker.group(1)).strip() if kicker else "",
            "sections": len(re.findall(r'<section id="', html)),
            "svgs": len(re.findall(r"<svg", html)),
            "kb": round(len(html.encode()) / 1024),
            "weight": weights.get(chapter, 0),
        })

    tiers = [("S", 15, "15% —— 三块并列最高，先啃"),
             ("A", 10, "10–14% —— 次高，性价比好"),
             ("B", 5, "5–9% —— 基础分，别丢"),
             ("C", 0, "支撑 / 低占比 —— 有余力再看")]

    def tier_of(w):
        return "S" if w >= 15 else "A" if w >= 10 else "B" if w >= 5 else "C"

    groups = {key: [] for key, _, _ in tiers}
    for card in cards:
        groups[tier_of(card["weight"])].append(card)
    for key in groups:
        groups[key].sort(key=lambda c: (-c["weight"], c["chapter"]))

    def card_html(c):
        if c["weight"]:
            badge = '<span class="w w-%s">%d%%</span>' % (tier_of(c["weight"]).lower(), c["weight"])
        else:
            badge = '<span class="w w-support">支撑</span>'
        return (
            '<a class="deck" href="%s">\n'
            '      <div class="top"><div class="k">%s</div>%s</div>\n'
            '      <h2>%s</h2>\n'
            '      <div class="m"><span>%d 节</span><span>%d 张图</span><span>%d KB</span></div>\n'
            '    </a>' % (c["file"], c["kicker"], badge, c["h1"], c["sections"], c["svgs"], c["kb"])
        )

    sections_html = ""
    for key, floor, label in tiers:
        if not groups[key]:
            continue
        sections_html += (
            '<div class="tier"><div class="tier-head"><span class="tier-key">%s</span>%s</div>\n'
            '      <div class="grid">%s</div></div>' % (key, label, "".join(card_html(c) for c in groups[key]))
        )

    chart = ""
    if exam and exam.get("topics"):
        total = sum(t["weight"] for t in exam["topics"]) or 100
        bars = "".join(
            '<div class="seg" style="width:%.2f%%" title="%s %d%%"><span>%s</span><b>%d%%</b></div>'
            % (t["weight"] / total * 100, t["name"], t["weight"], t["name"], t["weight"])
            for t in exam["topics"])
        chart = (
            '<div class="chart-wrap"><div class="chart-title">期末考试占比（官方页）</div>'
            '<div class="chart">%s</div>'
            '<div class="chart-note">讲义按讲次拆分权重：RA &amp; SQL 35%% 摊到第 2–5 讲；支撑性的第 7、8 讲不单独计分。</div></div>'
            % bars)

    page = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s · 讲义库</title>
<style>
 body{margin:0;background:#f6f8fb;color:#0f172a;font:16px/1.7 "Segoe UI","PingFang SC","Microsoft YaHei",system-ui,sans-serif}
 .hero{background:linear-gradient(135deg,#1e3a8a,#2563eb 45%%,#0ea5e9);color:#fff;padding:38px 24px 30px}
 .hero-in{max-width:1040px;margin:0 auto}
 .hero h1{margin:6px 0 6px;font-size:30px}
 .hero p{margin:0;opacity:.92;font-size:15px}
 .wrap{max-width:1040px;margin:0 auto;padding:24px 24px 70px}
 .chart-wrap{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:14px 16px 10px;margin:-42px 0 22px;box-shadow:0 8px 24px rgba(15,23,42,.08)}
 .chart-title{font-size:12.5px;font-weight:700;color:#334155;margin-bottom:8px}
 .chart{display:flex;height:34px;border-radius:8px;overflow:hidden;border:1px solid #e2e8f0}
 .seg{display:flex;align-items:center;justify-content:center;gap:6px;color:#fff;font-size:11px;white-space:nowrap;overflow:hidden}
 .seg:nth-child(1){background:#94a3b8} .seg:nth-child(2){background:#dc2626} .seg:nth-child(3){background:#ea580c}
 .seg:nth-child(4){background:#ca8a04} .seg:nth-child(5){background:#0d9488} .seg:nth-child(6){background:#2563eb} .seg:nth-child(7){background:#7c3aed}
 .seg b{font-size:11.5px}
 .chart-note{font-size:11.5px;color:#64748b;margin-top:7px}
 .tier{margin:26px 0 8px}
 .tier-head{display:flex;align-items:center;gap:9px;font-size:12.5px;font-weight:700;color:#475569;margin:0 0 10px}
 .tier-key{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:7px;background:#0f172a;color:#fff;font-size:13px}
 .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
 .deck{display:block;background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:15px 17px;text-decoration:none;color:inherit}
 .deck:hover{border-color:#2563eb;box-shadow:0 6px 18px rgba(37,99,235,.10)}
 .top{display:flex;justify-content:space-between;align-items:center;gap:8px}
 .k{font-size:11.5px;color:#2563eb;font-weight:700;letter-spacing:.03em}
 .w{font-size:11.5px;font-weight:800;padding:1px 7px;border-radius:999px}
 .w-s{background:#fee2e2;color:#b91c1c} .w-a{background:#ffedd5;color:#c2410c}
 .w-b{background:#dbeafe;color:#1d4ed8} .w-support{background:#f1f5f9;color:#64748b}
 .deck h2{font-size:16.5px;margin:7px 0 9px;line-height:1.45}
 .m{display:flex;gap:10px;font-size:12px;color:#64748b}
 .note{margin-top:20px;font-size:12.5px;color:#64748b}
</style></head>
<body>
<header class="hero"><div class="hero-in">
  <div style="font-size:12px;letter-spacing:.18em;opacity:.85;font-weight:700">LECTURE DECKS</div>
  <h1>%s</h1>
  <p>%s</p>
</div></header>
<div class="wrap">
  %s
%s
  <p class="note">生成方式：<code>python tools/build_deck.py --pdf &lt;一份 PDF&gt; --data &lt;JSON&gt; --out &lt;HTML&gt;</code>，一次只读一份课件。权重按讲次拆分，同一主题跨多讲。</p>
</div>
</body></html>
""" % (title, title, subtitle or "每讲一份独立的 HTML：先识别知识点，再用一个场景讲通，最后给考点与自测。", chart, sections_html)
    target = course_dir / "index.html"
    target.write_text(page, encoding="utf-8")
    return target



def build_course(course_json: Path, check_only: bool = False) -> list[dict]:
    manifest = json.loads(Path(course_json).read_text(encoding="utf-8"))
    course_dir = Path(course_json).resolve().parent
    source_dir = Path(manifest["source_dir"])
    results = []
    for item in manifest["decks"]:
        out = course_dir / item["out"]
        if check_only:
            summary = check(out)
            summary["out"] = out
            results.append(summary)
            continue
        pdf = source_dir / item["pdf"]
        data = course_dir / item["data"]
        results.append(build_one(pdf, data, out))
    rebuild_index(course_dir, manifest.get("title", "本章精讲"), manifest.get("subtitle", ""),
                  manifest.get("exam"), manifest.get("weights"))
    return results
