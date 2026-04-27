"""Unit tests for agent_council.core.parsers."""

import pytest
from agent_council.core.parsers import extract_blocks, parse_validator_json


class TestExtractBlocks:
    def test_extracts_python_and_requirements(self):
        text = (
            "Some prose.\n"
            "```requirements\nnumpy\npandas\n```\n"
            "More prose.\n"
            "```python\nprint('hello')\n```"
        )
        code, reqs, has_code = extract_blocks(text)
        assert has_code is True
        assert "print('hello')" in code
        assert "numpy" in reqs
        assert "pandas" in reqs

    def test_no_python_block_returns_full_text(self):
        text = "Just some prose without code."
        code, reqs, has_code = extract_blocks(text)
        assert has_code is False
        assert code == text
        assert reqs == ""

    def test_requirements_without_python(self):
        text = "```requirements\nrequests\n```\nNo code here."
        _, reqs, has_code = extract_blocks(text)
        assert has_code is False
        assert "requests" in reqs

    def test_empty_string(self):
        code, reqs, has_code = extract_blocks("")
        assert has_code is False
        assert code == ""
        assert reqs == ""


class TestParseValidatorJson:
    def test_parses_plain_json(self):
        text = '{"approved": true, "critique": "Looks good"}'
        result = parse_validator_json(text)
        assert result["approved"] is True
        assert result["critique"] == "Looks good"

    def test_parses_fenced_json(self):
        text = '```json\n{"approved": false, "critique": "Missing tests"}\n```'
        result = parse_validator_json(text)
        assert result["approved"] is False

    def test_json_embedded_in_prose(self):
        text = 'Sure! Here is my review: {"approved": true, "critique": "LGTM"} Hope that helps.'
        result = parse_validator_json(text)
        assert result["approved"] is True

    def test_invalid_json_returns_fallback(self):
        text = "This is not JSON at all."
        result = parse_validator_json(text)
        assert result["approved"] is False
        assert "not JSON" in result["critique"]

    def test_approved_false_on_malformed(self):
        text = "{ broken json }"
        result = parse_validator_json(text)
        assert result["approved"] is False
