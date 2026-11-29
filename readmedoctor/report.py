"""把检查结果打成体检报告和分数。"""

from __future__ import annotations

import os
from typing import List

from . import checks

OK = "ok"
WARN = "warn"
FAIL = "fail"

CHECKS = [
    ("readme", "找得到 README", 10),
    ("title", "有一级标题", 8),
    ("summary", "标题后有一段简介", 10),
    ("install", "有安装 / 快速开始", 12),
    ("usage", "有用法或示例", 12),
    ("code", "有代码块", 8),
    ("badges", "有徽章", 6),
    ("screenshot", "有截图", 6),
    ("license", "写了许可证", 8),
    ("dev", "有开发 / 贡献说明", 6),
    ("links", "本地链接都活着", 8),
    ("placeholders", "没有 TODO 占位", 6),
]


def run(path: str) -> dict:
    text = checks.read_readme(path)
    base = path if os.path.isdir(path) else os.path.dirname(os.path.abspath(path))
    results = []

    def add(key: str, status: str, detail: str) -> None:
        label, weight = next((c[1], c[2]) for c in CHECKS if c[0] == key)
        results.append({"key": key, "label": label, "status": status, "detail": detail, "weight": weight})

    if text is None:
        for key, label, weight in CHECKS:
            results.append(
                {
                    "key": key,
                    "label": label,
                    "status": FAIL if key == "readme" else WARN,
                    "detail": "没找到 README.md" if key == "readme" else "跳过（没有 README）",
                    "weight": weight,
                }
            )
        return {"path": path, "score": 0, "results": results, "text": ""}

    titles = checks.headings(text)
    summary = checks.first_paragraph(text)
    codes = checks.code_blocks(text)
    urls = checks.images(text)
    badges = [url for url in urls if checks.is_badge(url)]
    shots = [url for url in urls if not checks.is_badge(url)]
    missing_links = checks.local_links(text, base)
    placeholders = [
        line.strip()
        for line in text.splitlines()
        if ("TODO" in line.upper() or "FIXME" in line.upper()) and not line.strip().startswith("|")
    ]

    add("readme", OK, "README 存在")
    add("title", OK if any(level == 1 for level, _ in titles) else FAIL, "找到 # 标题" if any(l == 1 for l, _ in titles) else "缺少一级标题")
    if summary:
        add("summary", OK if len(summary) <= 280 else WARN, "%d 字：%s" % (len(summary), summary[:80]))
    else:
        add("summary", WARN, "标题后没有说明文字")

    for key, words in (("install", checks.SECTION_WORDS["install"]), ("usage", checks.SECTION_WORDS["usage"])):
        block = checks.section_text(text, words)
        add(key, OK if block and block.strip() else WARN, "有对应章节" if block and block.strip() else "没有对应章节")

    add("code", OK if codes >= 1 else WARN, "%d 个代码块" % codes)
    add("badges", OK if badges else WARN, "%d 个徽章" % len(badges))
    add("screenshot", OK if shots else WARN, "%d 张图片" % len(shots))

    license_block = checks.section_text(text, checks.SECTION_WORDS["license"])
    license_file = any(
        os.path.exists(os.path.join(base, name)) for name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING")
    )
    add(
        "license",
        OK if license_block or license_file else FAIL,
        "有许可证" if license_block or license_file else "没有 LICENSE 文件也没写许可证",
    )
    dev_block = checks.section_text(text, checks.SECTION_WORDS["dev"])
    add("dev", OK if dev_block and dev_block.strip() else WARN, "有开发说明" if dev_block and dev_block.strip() else "没有开发说明")

    add("links", OK if not missing_links else FAIL, "全部可访问" if not missing_links else "缺失：%s" % ", ".join(missing_links[:5]))
    add("placeholders", WARN if placeholders else OK, "有 %d 处 TODO" % len(placeholders) if placeholders else "没有占位符")

    total_weight = sum(item["weight"] for item in results)
    earned = sum(item["weight"] for item in results if item["status"] == OK)
    score = int(round(earned / float(total_weight) * 100)) if total_weight else 0
    return {"path": path, "score": score, "results": results, "text": text}


def suggestions(report: dict) -> List[str]:
    tips = []
    for item in report["results"]:
        if item["status"] == OK:
            continue
        tips.append("%s（%s）" % (item["label"], item["detail"]))
    return tips
