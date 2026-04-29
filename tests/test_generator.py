"""Tests for TestGenerator with mocked Anthropic API."""

from unittest.mock import MagicMock, patch

import pytest

from test_generator_agent.analyzer import CodeAnalyzer
from test_generator_agent.generator import GeneratedTest, TestGenerator, TestType


@pytest.fixture
def mock_analyzer(tmp_path: str):
    """Create an analyzer from a sample module."""
    code = '''
def add(a: int, b: int) -> int:
    return a + b
'''
    f = tmp_path / "sample.py"
    f.write_text(code)
    return CodeAnalyzer(str(f))


class TestExtractImports:
    """Tests for _extract_imports helper."""

    def test_single_import(self):
        gen = MagicMock(spec=TestGenerator)  # call real method via TestGenerator
        imports = TestGenerator._extract_imports(
            gen, "import os\nfrom pathlib import Path\nprint('hi')\n"
        )
        assert "import os" in imports
        assert "from pathlib import Path" in imports

    def test_no_imports(self):
        imports = TestGenerator._extract_imports(None, "x = 1\ny = 2\n")
        assert imports == []

    def test_many_imports(self):
        lines = ["import foo", "import bar", "import baz"]
        code = "\n".join(lines)
        imports = TestGenerator._extract_imports(None, code)
        assert len(imports) == 3


class TestCallClaude:
    """Tests that _call_claude invokes the Anthropic API correctly."""

    @patch.object(TestGenerator, "__init__", lambda *args, **kwargs: None)
    def test_calls_api_with_prompt(self):
        gen = TestGenerator()
        gen.client = MagicMock()
        gen.client.messages.create.return_value = MagicMock(
            content=[MagicMock(text="import pytest\ndef test_foo():\n    pass")]
        )
        gen.model = "claude-sonnet-4-6-20250514"
        gen.SYSTEM_PROMPT = ""

        result = gen._call_claude("test prompt")
        gen.client.messages.create.assert_called_once_with(
            model=gen.model,
            max_tokens=4096,
            system="",
            messages=[{"role": "user", "content": "test prompt"}],
        )
        assert result == "import pytest\ndef test_foo():\n    pass"


class TestGeneratedTestDataclass:
    """Tests for GeneratedTest dataclass."""

    def test_create_unit_test(self):
        t = GeneratedTest(
            test_type=TestType.UNIT,
            target_name="add",
            source_file="mymodule.py",
            test_code="def test_add():\n    pass",
            imports=["import pytest"],
        )
        assert t.test_type == TestType.UNIT
        assert t.target_name == "add"
