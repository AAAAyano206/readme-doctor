from readmedoctor import report


def test_good_readme_scores_high(tmp_path):
    (tmp_path / "README.md").write_text(
        "# demo\n\n简介。\n\n## 安装\n\n```\npip install demo\n```\n\n## 用法\n\n```\ndemo\n```\n\n## License\n\nMIT\n",
        encoding="utf-8",
    )
    (tmp_path / "LICENSE").write_text("MIT", encoding="utf-8")
    result = report.run(str(tmp_path))
    assert result["score"] >= 70
    keys = {item["key"]: item["status"] for item in result["results"]}
    assert keys["title"] == "ok"
    assert keys["license"] == "ok"


def test_missing_readme_is_zero(tmp_path):
    result = report.run(str(tmp_path))
    assert result["score"] == 0
    assert report.run(str(tmp_path))["results"][0]["status"] == "fail"


def test_broken_link_and_todo(tmp_path):
    (tmp_path / "README.md").write_text("# x\n\nintro\n\n[missing](nope.md)\n\nTODO: add docs\n", encoding="utf-8")
    result = report.run(str(tmp_path))
    keys = {item["key"]: item["status"] for item in result["results"]}
    assert keys["links"] == "fail"
    assert keys["placeholders"] == "warn"
    assert any("链接" in tip or "链接都活着" in tip for tip in report.suggestions(result))
