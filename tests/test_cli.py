"""CLI wiring tests.

These exercise argument parsing and command dispatch via Typer's CliRunner.
Every command handler that would touch a live MCP server is mocked, so no
subprocess or network activity happens here.
"""

import pytest
from typer.testing import CliRunner

from mcptools import __version__
from mcptools.cli import app

runner = CliRunner()


def test_version_flag_prints_version_and_exits():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.stdout


def test_no_args_shows_help():
    result = runner.invoke(app, [])
    # no_args_is_help -> Typer exits 0/2 depending on version but prints help
    assert "Swiss Army knife" in result.stdout


def test_help_lists_all_commands():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    for cmd in ["init", "inspect", "test", "validate", "diff", "bench", "docs"]:
        assert cmd in result.stdout


def test_init_dispatches_with_template_option(mocker):
    run_init = mocker.patch("mcptools.init_cmd.run_init")
    result = runner.invoke(app, ["init", "myserver", "--template", "api"])
    assert result.exit_code == 0
    run_init.assert_called_once_with("myserver", template="api")


def test_init_defaults_to_basic_template(mocker):
    run_init = mocker.patch("mcptools.init_cmd.run_init")
    runner.invoke(app, ["init", "myserver"])
    run_init.assert_called_once_with("myserver", template="basic")


def test_init_requires_a_name():
    result = runner.invoke(app, ["init"])
    assert result.exit_code != 0


def test_validate_below_min_score_exits_nonzero(mocker):
    mocker.patch("mcptools.validate_cmd.run_validate", return_value=42)
    result = runner.invoke(app, ["validate", "server.py", "--min-score", "80"])
    assert result.exit_code == 1


def test_validate_meeting_min_score_exits_zero(mocker):
    mocker.patch("mcptools.validate_cmd.run_validate", return_value=95)
    result = runner.invoke(app, ["validate", "server.py", "--min-score", "80"])
    assert result.exit_code == 0


def test_validate_without_min_score_ignores_low_score(mocker):
    mocker.patch("mcptools.validate_cmd.run_validate", return_value=10)
    result = runner.invoke(app, ["validate", "server.py"])
    assert result.exit_code == 0


def test_bench_passes_runs_option_through(mocker):
    run_bench = mocker.patch("mcptools.bench_cmd.run_bench")
    result = runner.invoke(app, ["bench", "server.py", "--runs", "3"])
    assert result.exit_code == 0
    run_bench.assert_called_once_with("server.py", tool=None, params=None, runs=3)


def test_diff_requires_two_servers(mocker):
    run_diff = mocker.patch("mcptools.diff_cmd.run_diff")
    result = runner.invoke(app, ["diff", "a.py"])  # only one arg
    assert result.exit_code != 0
    run_diff.assert_not_called()
