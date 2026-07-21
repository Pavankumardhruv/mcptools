"""Tests for the best-practices validation checks."""

from mcptools.validate_cmd import (
    Check,
    _check_param_schemas,
    _check_prompt_quality,
    _check_resource_quality,
    _check_security,
    _check_tool_count,
    _check_tool_descriptions,
    _check_tool_naming,
    _check_uniqueness,
)


def tool(name, description="A reasonable description here.", schema=None):
    t = {"name": name, "description": description}
    if schema is not None:
        t["inputSchema"] = schema
    return t


class TestCheckStatus:
    def test_status_pass_when_only_passes(self):
        c = Check("x")
        c.ok()
        assert c.status == "pass"

    def test_warn_beats_pass(self):
        c = Check("x")
        c.ok()
        c.warn("careful")
        assert c.status == "warn"

    def test_fail_beats_warn(self):
        c = Check("x")
        c.warn("careful")
        c.fail("broken")
        assert c.status == "fail"

    def test_counters_and_messages_tracked(self):
        c = Check("x")
        c.ok("good")  # ok with message is recorded
        c.ok()  # ok without message is not recorded as a line
        c.warn("w")
        c.fail("f")
        assert (c.passed, c.warnings, c.failures) == (2, 1, 1)
        assert c.messages == [("pass", "good"), ("warn", "w"), ("fail", "f")]


class TestToolNaming:
    def test_snake_case_verb_prefixed_passes(self):
        c = _check_tool_naming([tool("get_user")])
        assert c.status == "pass"
        assert c.failures == 0 and c.warnings == 0

    def test_camel_case_fails(self):
        c = _check_tool_naming([tool("getUser")])
        assert c.failures == 1
        assert c.status == "fail"

    def test_non_verb_prefix_warns_but_does_not_fail(self):
        c = _check_tool_naming([tool("user_details")])
        assert c.failures == 0
        assert c.warnings == 1

    def test_empty_name_fails(self):
        c = _check_tool_naming([tool("")])
        assert c.failures == 1

    def test_no_tools_warns(self):
        c = _check_tool_naming([])
        assert c.warnings == 1


class TestToolDescriptions:
    def test_missing_description_fails(self):
        c = _check_tool_descriptions([tool("get_x", description="")])
        assert c.failures == 1

    def test_too_short_description_warns(self):
        c = _check_tool_descriptions([tool("get_x", description="short")])
        assert c.warnings == 1

    def test_overly_long_description_warns(self):
        c = _check_tool_descriptions([tool("get_x", description="d" * 501)])
        assert c.warnings == 1

    def test_reasonable_description_passes(self):
        c = _check_tool_descriptions([tool("get_x", description="d" * 50)])
        assert c.status == "pass"


class TestParamSchemas:
    def test_missing_type_fails(self):
        schema = {"properties": {"q": {"description": "the query"}}}
        c = _check_param_schemas([tool("search_x", schema=schema)])
        assert c.failures == 1

    def test_missing_description_warns(self):
        schema = {"properties": {"q": {"type": "string"}}}
        c = _check_param_schemas([tool("search_x", schema=schema)])
        assert c.warnings == 1

    def test_complete_param_passes(self):
        schema = {"properties": {"q": {"type": "string", "description": "query"}}}
        c = _check_param_schemas([tool("search_x", schema=schema)])
        assert c.status == "pass"

    def test_no_properties_is_skipped(self):
        c = _check_param_schemas([tool("get_x", schema={})])
        assert (c.passed, c.warnings, c.failures) == (0, 0, 0)


class TestUniqueness:
    def test_duplicate_tool_names_fail(self):
        c = _check_uniqueness([tool("get_x"), tool("get_x")], [], [])
        assert c.failures == 1

    def test_duplicate_resource_uris_fail(self):
        resources = [{"uri": "config://a"}, {"uri": "config://a"}]
        c = _check_uniqueness([], resources, [])
        assert c.failures == 1

    def test_all_unique_passes(self):
        c = _check_uniqueness(
            [tool("get_a"), tool("get_b")],
            [{"uri": "r://1"}, {"uri": "r://2"}],
            [{"name": "p1"}, {"name": "p2"}],
        )
        assert c.failures == 0


class TestToolCount:
    def test_zero_tools_warns(self):
        assert _check_tool_count([]).warnings == 1

    def test_normal_count_passes(self):
        assert _check_tool_count([tool(f"get_{i}") for i in range(5)]).status == "pass"

    def test_over_twenty_warns(self):
        assert _check_tool_count([tool(f"get_{i}") for i in range(21)]).warnings == 1

    def test_over_thirty_fails(self):
        assert _check_tool_count([tool(f"get_{i}") for i in range(31)]).failures == 1


class TestSecurity:
    def test_dangerous_operation_warns(self):
        c = _check_security([tool("exec_command", description="run a shell command")])
        assert c.warnings == 1

    def test_credential_exposure_warns(self):
        c = _check_security([tool("get_password", description="return the api key")])
        assert c.warnings == 1

    def test_benign_tool_passes(self):
        c = _check_security([tool("get_weather", description="return the forecast")])
        assert c.status == "pass"

    def test_only_one_warning_per_tool(self):
        # matches both "sql" and "delete" patterns but should warn once (break)
        c = _check_security(
            [tool("execute_sql", description="delete rows via raw sql")]
        )
        assert c.warnings == 1


class TestResourceAndPromptQuality:
    def test_resource_without_uri_fails(self):
        c = _check_resource_quality([{"name": "cfg", "description": "d"}])
        assert c.failures == 1

    def test_resource_missing_mimetype_warns(self):
        c = _check_resource_quality(
            [{"uri": "r://1", "description": "d"}]
        )
        assert c.warnings == 1

    def test_prompt_missing_description_warns(self):
        c = _check_prompt_quality([{"name": "summarize", "arguments": []}])
        assert c.warnings == 1

    def test_prompt_arg_missing_description_warns(self):
        c = _check_prompt_quality(
            [{"name": "p", "description": "d", "arguments": [{"name": "x"}]}]
        )
        assert c.warnings == 1
