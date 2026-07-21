"""Tests for the JSON-RPC client helpers (pure logic only, no subprocesses)."""

import pytest

from mcptools.client import MCPError, parse_server_spec


class TestParseServerSpec:
    def test_python_file_uses_python_interpreter(self):
        assert parse_server_spec("server.py") == ("python", ["server.py"])

    def test_python_file_with_path(self):
        assert parse_server_spec("src/app/server.py") == (
            "python",
            ["src/app/server.py"],
        )

    def test_js_file_uses_node(self):
        assert parse_server_spec("server.js") == ("node", ["server.js"])

    def test_ts_file_uses_node(self):
        assert parse_server_spec("index.ts") == ("node", ["index.ts"])

    def test_explicit_command_is_split_into_command_and_args(self):
        assert parse_server_spec("python server.py --flag") == (
            "python",
            ["server.py", "--flag"],
        )

    def test_bare_command_has_no_args(self):
        assert parse_server_spec("my-mcp-server") == ("my-mcp-server", [])

    def test_leading_and_trailing_whitespace_is_stripped(self):
        assert parse_server_spec("  server.py  ") == ("python", ["server.py"])

    def test_empty_spec_raises_value_error(self):
        with pytest.raises(ValueError, match="cannot be empty"):
            parse_server_spec("")

    def test_whitespace_only_spec_raises_value_error(self):
        with pytest.raises(ValueError, match="cannot be empty"):
            parse_server_spec("   ")


class TestMCPError:
    def test_message_includes_code_and_message(self):
        err = MCPError(-32601, "Method not found")
        assert "-32601" in str(err)
        assert "Method not found" in str(err)

    def test_attributes_are_preserved(self):
        err = MCPError(-32000, "boom", data={"detail": "x"})
        assert err.code == -32000
        assert err.message == "boom"
        assert err.data == {"detail": "x"}

    def test_data_defaults_to_none(self):
        assert MCPError(1, "msg").data is None
