"""Import-smoke test for every command module.

This guards against syntax-level regressions that only surface on older
interpreters — e.g. a backslash inside an f-string expression, which is a
SyntaxError before Python 3.12 (PEP 701). Importing each module forces it to
compile on whatever interpreter the CI matrix is running.
"""

import importlib

import pytest

COMMAND_MODULES = [
    "mcptools.cli",
    "mcptools.client",
    "mcptools.utils",
    "mcptools.bench_cmd",
    "mcptools.dev_cmd",
    "mcptools.diff_cmd",
    "mcptools.docs_cmd",
    "mcptools.init_cmd",
    "mcptools.inspect_cmd",
    "mcptools.proxy_cmd",
    "mcptools.test_cmd",
    "mcptools.validate_cmd",
]


@pytest.mark.parametrize("module", COMMAND_MODULES)
def test_module_imports(module):
    assert importlib.import_module(module) is not None
