"""Tests for the capability-diff signature helpers."""

from mcptools.diff_cmd import (
    _prompt_signature,
    _resource_signature,
    _tool_signature,
)


class TestToolSignature:
    def test_params_sorted_alphabetically(self):
        tool = {
            "inputSchema": {
                "properties": {"beta": {"type": "string"}, "alpha": {"type": "integer"}}
            }
        }
        assert _tool_signature(tool) == "alpha:integer,beta:string"

    def test_required_params_marked_with_star(self):
        tool = {
            "inputSchema": {
                "properties": {"q": {"type": "string"}},
                "required": ["q"],
            }
        }
        assert _tool_signature(tool) == "q*:string"

    def test_missing_type_defaults_to_any(self):
        tool = {"inputSchema": {"properties": {"x": {}}}}
        assert _tool_signature(tool) == "x:any"

    def test_no_schema_is_empty_signature(self):
        assert _tool_signature({}) == ""

    def test_signature_distinguishes_required_change(self):
        base = {"inputSchema": {"properties": {"q": {"type": "string"}}}}
        changed = {
            "inputSchema": {
                "properties": {"q": {"type": "string"}},
                "required": ["q"],
            }
        }
        assert _tool_signature(base) != _tool_signature(changed)


class TestResourceSignature:
    def test_combines_mime_and_description(self):
        res = {"mimeType": "text/plain", "description": "notes"}
        assert _resource_signature(res) == "text/plain|notes"

    def test_missing_fields_are_empty(self):
        assert _resource_signature({}) == "|"

    def test_metadata_change_is_detected(self):
        a = {"mimeType": "text/plain", "description": "v1"}
        b = {"mimeType": "text/plain", "description": "v2"}
        assert _resource_signature(a) != _resource_signature(b)


class TestPromptSignature:
    def test_lists_arguments_with_required_marker(self):
        prompt = {
            "arguments": [
                {"name": "code", "required": True},
                {"name": "style", "required": False},
            ]
        }
        assert _prompt_signature(prompt) == "code*,style"

    def test_no_arguments_is_empty(self):
        assert _prompt_signature({"arguments": []}) == ""
