"""对 README 做静态检查：不联网也能判断「像不像一个能发出去的项目」。"""

from __future__ import annotations

import os
import re
from typing import List, Optional

HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
FENCE = re.compile(r"^```", re.MULTILINE)
IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)\)")
HTML_IMG = re.compile(r"<img[^>]+src=[\"']([^\"']+)[\"']", re.IGNORECASE)

SECTION_WORDS = {
    "install": ("install", "installation", "quick start", "quickstart", "getting started", "安装", "快速开始", "上手"),
    "usage": ("usage", "how to use", "example", "examples", "用法", "使用", "示例"),
    "license": ("license", "licence", "许可证", "许可"),
    "dev": ("development", "develop", "contributing", "build", "开发", "贡献"),
}


def read_readme(path: str) -> Optional[str]:
    if os.path.isdir(path):
        for name in ("README.md", "README.markdown", "readme.md", "README.rst", "README.txt", "README"):
            candidate = os.path.join(path, name)
            if os.path.isfile(candidate):
                path = candidate
                break
        else:
            return None
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def headings(text: str) -> List[tuple]:
    return [(len(m.group(1)), m.group(2).strip()) for m in HEADING.finditer(text)]


def first_paragraph(text: str) -> str:
    """取 h1 之后的第一段非空文本。"""

    lines = text.splitlines()
    started = False
    paragraph: List[str] = []
    for line in lines:
        stripped = line.strip()
        if not started:
            if stripped.startswith("# "):
                started = True
            continue
        if not stripped:
            if paragraph:
                break
            continue
        if stripped.startswith("#") or stripped.startswith("```"):
            if paragraph:
                break
            continue
        if stripped.startswith("![") or stripped.startswith("[!["):
            continue
        paragraph.append(stripped)
    return " ".join(paragraph)


def code_blocks(text: str) -> int:
    return len(FENCE.findall(text)) // 2


def images(text: str) -> List[str]:
    urls = [m.group(2) for m in IMAGE.finditer(text)]
    urls += [m.group(1) for m in HTML_IMG.finditer(text)]
    return urls


def is_badge(url: str) -> bool:
    lowered = url.lower()
    return "shields.io" in lowered or "/badge/" in lowered or "badge.svg" in lowered or "badgen.net" in lowered


def section_text(text: str, words: tuple) -> Optional[str]:
    """返回标题匹配 words 的那一节正文（到下一个同级或更高级标题为止）。"""

    entries = list(HEADING.finditer(text))
    for index, match in enumerate(entries):
        title = match.group(2).strip().lower()
        if any(word in title for word in words):
            level = len(match.group(1))
            start = match.end()
            end = len(text)
            for later in entries[index + 1 :]:
                if len(later.group(1)) <= level:
                    end = later.start()
                    break
            return text[start:end]
    return None


def local_links(text: str, base: str) -> List[str]:
    """返回指向本地且不存在的链接目标。"""

    missing = []
    for match in LINK.finditer(text):
        target = match.group(2).split("#")[0].strip()
        if not target or target.startswith(("http://", "https://", "mailto:", "#", "tel:")):
            continue
        target = target.strip("<>")
        full = os.path.normpath(os.path.join(base, target))
        if not os.path.exists(full):
            missing.append(target)
    return sorted(set(missing))
