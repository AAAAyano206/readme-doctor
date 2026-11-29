"""命令行入口。"""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__, report as reporting

BAR = {"ok": "✓", "warn": "!", "fail": "✗"}


def badges_markdown(repo: str) -> str:
    base = "https://github.com/%s/actions/workflows" % repo
    return "\n".join(
        [
            "[![test](%s/test.yml/badge.svg)](%s/test.yml)" % (base, base),
            "[![release](%s/release.yml/badge.svg)](%s/release.yml)" % (base, base),
        ]
    )


def cmd_check(args) -> int:
    result = reporting.run(args.path)
    if args.json:
        payload = {k: v for k, v in result.items() if k != "text"}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print("README 体检：%s" % result["path"])
        for item in result["results"]:
            mark = BAR[item["status"]]
            print("  %s %-22s %s" % (mark, item["label"], item["detail"]))
        print("\n得分：%d / 100" % result["score"])
        tips = reporting.suggestions(result)
        if tips:
            print("\n可以补的：")
            for tip in tips:
                print("  - %s" % tip)
    if args.min_score and result["score"] < args.min_score:
        return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="readme-doctor", description="README 体检：结构、徽章、截图、链接、占位符")
    parser.add_argument("path", nargs="?", default=".", help="README 文件或仓库目录（默认当前目录）")
    parser.add_argument("--version", action="version", version="readme-doctor %s" % __version__)
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    parser.add_argument("--min-score", type=int, default=70, help="低于这个分数退出码为 1（默认 70，0 表示不检查）")
    parser.add_argument("--badges", metavar="OWNER/REPO", help="生成 test/release 徽章 markdown 并退出")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.badges:
        print(badges_markdown(args.badges))
        return 0
    try:
        return cmd_check(args)
    except OSError as exc:
        print("readme-doctor: %s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
