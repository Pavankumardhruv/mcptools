"""Tests for the project scaffolder (`mcptools init`).

The scaffolder writes into the current working directory and shells out to
`git init`. We chdir into a temp dir and mock the subprocess so no real git
process runs and nothing touches the user's filesystem.
"""

import pytest

from mcptools import init_cmd


@pytest.fixture
def in_tmp(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    # Prevent a real `git init` from running during scaffolding.
    monkeypatch.setattr(init_cmd.subprocess, "run", lambda *a, **k: None)
    return tmp_path


def test_basic_template_creates_expected_files(in_tmp):
    init_cmd.run_init("myserver", template="basic")
    root = in_tmp / "myserver"
    for rel in [
        "server.py",
        "pyproject.toml",
        "tests/test_server.py",
        ".gitignore",
        "README.md",
    ]:
        assert (root / rel).is_file(), f"missing {rel}"


def test_name_is_substituted_into_files(in_tmp):
    init_cmd.run_init("weather-bot", template="basic")
    root = in_tmp / "weather-bot"
    assert 'FastMCP("weather-bot")' in (root / "server.py").read_text()
    assert 'name = "weather-bot"' in (root / "pyproject.toml").read_text()
    assert "# weather-bot" in (root / "README.md").read_text()


def test_api_template_adds_httpx_dependency_and_env_var(in_tmp):
    init_cmd.run_init("news-api", template="api")
    root = in_tmp / "news-api"
    pyproject = (root / "pyproject.toml").read_text()
    server = (root / "server.py").read_text()
    assert "httpx" in pyproject
    # name_upper substitution: hyphens become underscores, uppercased
    assert "NEWS_API_API_URL" in server


def test_basic_template_has_no_httpx(in_tmp):
    init_cmd.run_init("plain", template="basic")
    pyproject = (in_tmp / "plain" / "pyproject.toml").read_text()
    assert "httpx" not in pyproject


def test_database_template_uses_sqlite(in_tmp):
    init_cmd.run_init("store", template="database")
    server = (in_tmp / "store" / "server.py").read_text()
    assert "sqlite3" in server
    assert "create_record" in server


def test_git_init_is_invoked(in_tmp, monkeypatch):
    calls = []
    monkeypatch.setattr(
        init_cmd.subprocess, "run", lambda *a, **k: calls.append((a, k))
    )
    init_cmd.run_init("gitproj", template="basic")
    assert len(calls) == 1
    assert calls[0][0][0][:2] == ["git", "init"]


def test_unknown_template_exits_without_creating_dir(in_tmp):
    with pytest.raises(SystemExit) as exc:
        init_cmd.run_init("bad", template="nonexistent")
    assert exc.value.code == 1
    assert not (in_tmp / "bad").exists()


def test_existing_directory_aborts(in_tmp):
    (in_tmp / "dupe").mkdir()
    with pytest.raises(SystemExit) as exc:
        init_cmd.run_init("dupe", template="basic")
    assert exc.value.code == 1


def test_generated_server_is_valid_python(in_tmp):
    # The scaffolded server.py should at least parse as valid Python.
    import ast

    init_cmd.run_init("syntax-check", template="database")
    source = (in_tmp / "syntax-check" / "server.py").read_text()
    ast.parse(source)  # raises SyntaxError if the template is malformed
