"""Tool-level regressions for work_item_properties helpers.

Specifically guards the deserialize-then-construct ordering for the `options`
parameter on create_work_item_property — FastMCP can hand us a JSON-encoded
string instead of a list, and the previous implementation iterated the string
(yielding characters) before the deserializer ran, raising TypeError inside the
list comprehension.
"""

import pytest

from plane_mcp.tools.work_item_properties import _process_property_options


class TestProcessPropertyOptions:
    def test_none_returns_none(self):
        assert _process_property_options(None) is None

    def test_empty_list_returns_none(self):
        assert _process_property_options([]) is None

    def test_native_list_of_dicts_constructs_options(self):
        result = _process_property_options([{"name": "high"}, {"name": "low"}])
        assert result is not None
        assert len(result) == 2
        assert result[0].name == "high"
        assert result[1].name == "low"

    def test_json_string_list_is_deserialized_first(self):
        """Regression: FastMCP can send '[{"name":"high"}]' as a string. The
        helper must deserialize before iterating, otherwise CreateWorkItemPropertyOption(**'[')
        raises TypeError on the first character."""
        result = _process_property_options('[{"name": "high"}, {"name": "low"}]')
        assert result is not None
        assert len(result) == 2
        assert result[0].name == "high"
        assert result[1].name == "low"

    def test_json_string_empty_list_returns_none(self):
        assert _process_property_options("[]") is None

    def test_invalid_json_string_does_not_silently_iterate_chars(self):
        """A non-list JSON value falls through deserialize_list_param unchanged
        and would then hit the list comprehension. Make sure we don't accidentally
        iterate a string and produce garbage option objects."""
        with pytest.raises((TypeError, ValueError)):
            _process_property_options("not-a-json-list")
