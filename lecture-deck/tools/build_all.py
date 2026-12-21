#!/usr/bin/env python
"""Rebuild every deck of a course from its manifest.

    python tools/build_all.py --course courses/dsc5003/course.json
    python tools/build_all.py --course courses/dsc5003/course.json --check
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="按课程清单重建全部讲义（每份仍是一次一份 PDF）")
    ap.add_argument("--course", type=Path, required=True, help="课程清单 JSON")
    ap.add_argument("--check", action="store_true", help="只校验现有 HTML，不重新构建")
    args = ap.parse_args()

    try:
        results = deck.build_course(args.course, check_only=args.check)
    except deck.BuildError as exc:
        print(f"失败：{exc}", file=sys.stderr)
        return 1
    total_sections = sum(r.get("sections", 0) for r in results)
    total_svg = sum(r.get("svg", 0) for r in results)
    print(f"{'校验' if args.check else '构建'}完成：{len(results)} 讲 | 共 {total_sections} 节 | 共 {total_svg} 张图")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
