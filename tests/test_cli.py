import json

from readmedoctor import cli


def test_version(capsys):
    try:
        cli.main(["--version"])
    except SystemExit as exc:
        assert exc.code == 0
    assert "readme-doctor" in capsys.readouterr().out


def test_json_output(tmp_path, capsys):
    (tmp_path / "README.md").write_text("# t\n\nhello\n", encoding="utf-8")
    code = cli.main([str(tmp_path), "--json", "--min-score", "0"])
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["score"] >= 0
    assert "results" in payload


def test_low_score_exit_code(tmp_path, capsys):
    (tmp_path / "README.md").write_text("# t\n", encoding="utf-8")
    assert cli.main([str(tmp_path), "--min-score", "90"]) == 1


def test_badges(capsys):
    assert cli.main(["--badges", "AAAAyano206/demo"]) == 0
    out = capsys.readouterr().out
    assert "test.yml/badge.svg" in out and "release.yml" in out
