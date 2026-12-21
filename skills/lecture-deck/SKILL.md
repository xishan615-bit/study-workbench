---
name: lecture-deck
description: Turn ONE course PDF into one standalone, visual, plain-language lecture page (HTML) with knowledge-point map, worked examples, exam table and self-test. Use when the user asks to make a lecture deck / 本章精讲 / 用科普方式讲这一章 for a single PDF. One PDF per run; never batch or merge lectures.
---

# lecture-deck · one PDF → one standalone HTML

## Hard rules

1. **One PDF per run.** The builder accepts exactly one `--pdf`, and the data file's `source.pdf` must match that file name or it stops.
2. **Self-contained output.** One HTML file, no external links, no CDN, no remote images. Figures are hand-written SVG.
3. **No paragraph without a concrete example.** Every section needs a number, a table or a figure.

## Where the tool lives

This skill ships with the `study-workbench` repository:

```
lecture-deck/
  template/deck.html          shared layout (CSS, TOC, title block, checklist script)
  tools/deck.py               extract / render / validate / build index
  tools/build_deck.py         CLI for one deck
  tools/build_all.py          CLI for a course manifest
  docs/生成流程.md             7-step workflow, JSON schema, quality red lines
  docs/PROMPT.md              prompt to feed a model directly
  courses/example/            minimal working example
```

## Commands

```powershell
cd <repo>\lecture-deck

# 1) extract text from exactly one PDF
python tools\build_deck.py --pdf "<your one>.pdf" --extract-only

# 2) read _text/<name>.txt, write the JSON for this lecture
# 3) render + validate
python tools\build_deck.py --pdf "<same one>.pdf" --data courses\example\decks\<lecture>.json --out "<out>.html"

# 4) validate an existing page
python tools\build_deck.py --check "<out>.html"

# whole course from a manifest (each deck is still built from one PDF)
python tools\build_all.py --course courses\example\course.json
```

## Authoring flow

1. **Identify** 8–12 knowledge points (name | the problem it solves | page number). Only items that could be an exam question; skip tabs, exercises, readings.
2. **Reorder** them into 6–9 judgement sentences, one question per section (what trouble it solves / how to tell / when it fails / how it is used later). Never follow page order.
3. **Write each section** with four parts: a criterion (`<p class="lead">`), one concrete example (number / table / SVG), a slogan (`.key`), a counter-example (`.warn`).
4. **Exam table**: 8–12 rows (point | typical question | what earns marks | page).
5. **Self-test**: 3–5 `<details>` with answers + 8–10 checklist items.

## Data JSON

```json
{"source": {"pdf": "<same name as --pdf>", "pages": 90},
 "kicker": "...", "title": "...", "h1": "...", "lead": "...",
 "meta": ["45 min", "4 stages", "6 figures", "10 exam points"],
 "sections": [{"id": "map", "toc": "0 · map", "html": "<section id=\"map\">...</section>"}],
 "footer": ""}
```

## Quality red lines

- a section with no number / table / figure → rewrite;
- a claim with no `(p.N)` page reference → add one;
- "very important / widely used / well known" → delete;
- figure and text not telling the same story → fix the figure;
- two PDFs merged into one deck → discard and start over.

## Delivery

Deliver the HTML only; keep the JSON so the file can be rebuilt. The builder prints page count, section count, byte size and "external links: none".
