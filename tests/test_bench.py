"""Tests for benchmark default-parameter generation."""

from mcptools.bench_cmd import _default_params


def test_only_required_params_are_generated():
    tool = {
        "inputSchema": {
            "properties": {
                "name": {"type": "string"},
                "verbose": {"type": "boolean"},
            },
            "required": ["name"],
        }
    }
    assert _default_params(tool) == {"name": "test"}


def test_type_specific_defaults():
    tool = {
        "inputSchema": {
            "properties": {
                "s": {"type": "string"},
                "i": {"type": "integer"},
                "n": {"type": "number"},
                "b": {"type": "boolean"},
                "a": {"type": "array"},
                "o": {"type": "object"},
            },
            "required": ["s", "i", "n", "b", "a", "o"],
        }
    }
    assert _default_params(tool) == {
        "s": "test",
        "i": 1,
        "n": 1.0,
        "b": True,
        "a": [],
        "o": {},
    }


def test_unknown_type_falls_back_to_string():
    tool = {
        "inputSchema": {
            "properties": {"x": {"type": "geojson"}},
            "required": ["x"],
        }
    }
    assert _default_params(tool) == {"x": "test"}


def test_missing_type_defaults_to_string():
    tool = {"inputSchema": {"properties": {"x": {}}, "required": ["x"]}}
    assert _default_params(tool) == {"x": "test"}


def test_no_required_params_returns_empty_dict():
    tool = {"inputSchema": {"properties": {"x": {"type": "string"}}}}
    assert _default_params(tool) == {}
