#!/usr/bin/env python
"""Build (or check) exactly one lecture deck.

    python tools/build_deck.py --pdf "<one>.pdf" --data courses/dsc5003/decks/lec04-sql.json \
        --out courses/dsc5003/第4讲-SQL-精讲.html
    python tools/build_deck.py --pdf "<one>.pdf" --extract-only
    python tools/build_deck.py --check courses/dsc5003/第4讲-SQL-精讲.html
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="一份 PDF → 一份独立精讲 HTML（一次只允许一份）")
    ap.add_argument("--pdf", type=Path, help="唯一的一份源 PDF")
    ap.add_argument("--data", type=Path, help="讲义数据 JSON")
    ap.add_argument("--out", type=Path, help="输出 HTML")
    ap.add_argument("--template", type=Path, default=None, help="模板路径（默认 template/deck.html）")
    ap.add_argument("--text-dir", type=Path, default=None, help="抽出的文本放哪（默认 _text/）")
    ap.add_argument("--extract-only", action="store_true", help="只抽文本，供撰写数据用")
    ap.add_argument("--check", type=Path, help="只校验已生成的 HTML")
    args = ap.parse_args()

    try:
        if args.check:
            info = deck.check(args.check)
            print(f"OK  {args.check.name} | sections: {info['sections']} | svg: {info['svg']} | bytes: {info['bytes']}")
            return 0
        if not args.pdf:
            ap.error("必须指定 --pdf（一次只读一份）")
        if args.extract_only:
            text, pages = deck.extract_text(args.pdf, args.text_dir)
            print(f"OK  已抽取 {pages} 页 → {text}")
            print("    接下来：读这份文本，写 JSON（source.pdf 填本文件名、source.pages 填页数）")
            return 0
        if not (args.data and args.out):
            ap.error("构建需要 --data 与 --out（或用 --extract-only）")
        info = deck.build_one(args.pdf, args.data, args.out, args.template, args.text_dir)
        print(f"OK  {info['out']}")
        print(f"    PDF {args.pdf.name}（{info['pages']} 页）→ {info['text']}")
        print(f"    sections: {info['sections']} | svg: {info['svg']} | bytes: {info['bytes']} | 外链: 无")
        return 0
    except deck.BuildError as exc:
        print(f"失败：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
