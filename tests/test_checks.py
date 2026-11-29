from readmedoctor import checks


GOOD = """# demo

一个用来测试的示例项目。

[![test](https://github.com/x/y/actions/workflows/test.yml/badge.svg)](https://github.com/x/y)

![screenshot](docs/shot.png)

## 安装

```bash
pip install demo
```

## 用法

```bash
demo --help
```

## License

MIT
"""


def test_headings_and_summary():
    assert checks.headings(GOOD)[0] == (1, "demo")
    assert checks.first_paragraph(GOOD) == "一个用来测试的示例项目。"


def test_code_blocks_and_images():
    assert checks.code_blocks(GOOD) == 2
    urls = checks.images(GOOD)
    assert any(checks.is_badge(u) for u in urls)
    assert "docs/shot.png" in urls


def test_section_text():
    block = checks.section_text(GOOD, ("install", "安装"))
    assert "pip install demo" in block
    assert checks.section_text(GOOD, ("nope",)) is None


def test_local_links(tmp_path):
    (tmp_path / "exists.md").write_text("x", encoding="utf-8")
    text = "[ok](exists.md) [bad](missing.md) [web](https://example.com)"
    assert checks.local_links(text, str(tmp_path)) == ["missing.md"]


def test_read_readme(tmp_path):
    assert checks.read_readme(str(tmp_path)) is None
    (tmp_path / "README.md").write_text(GOOD, encoding="utf-8")
    assert "demo" in checks.read_readme(str(tmp_path))
