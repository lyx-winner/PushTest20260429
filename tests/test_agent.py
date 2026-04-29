"""Tests for TestGeneratorAgent save and orchestration."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from test_generator_agent.agent import GenerationMode, GenerationResult, TestGeneratorAgent


@pytest.fixture
def fake_result(tmp_path: Path) -> GenerationResult:
    """Create a GenerationResult with dummy GeneratedTest objects."""
    mock_test = MagicMock()
    mock_test.imports = ["import pytest"]
    mock_test.test_code = "def test_example():\n    pass"
    mock_test.target_name = "example"

    return GenerationResult(
        source_file=str(tmp_path / "src" / "mymodule.py"),
        tests=[mock_test],
        output_file=None,
    )


class TestGenerationResultDefaults:
    """Test GenerationResult defaults via __post_init__."""

    def test_errors_defaults_to_empty_list(self):
        r = GenerationResult(source_file="x.py", tests=[])
        assert r.errors == []

    def test_output_file_defaults_to_none(self):
        r = GenerationResult(source_file="x.py", tests=[])
        assert r.output_file is None


class TestSaveSingleFile:
    """Test _save_single_file method."""

    def test_saves_to_default_location(self, tmp_path: Path, fake_result: GenerationResult):
        agent = TestGeneratorAgent.__new__(TestGeneratorAgent)
        agent.output_dir = tmp_path / "out"

        result = agent.save_tests(fake_result)
        expected = agent.output_dir / "test_mymodule.py"

        assert Path(result) == expected
        assert expected.read_text(encoding="utf-8")
        assert "Generated tests by Test Generator Agent" in expected.read_text(encoding="utf-8")
        assert "def test_example" in expected.read_text(encoding="utf-8")

    def test_save_with_custom_path(self, tmp_path: Path, fake_result: GenerationResult):
        agent = TestGeneratorAgent.__new__(TestGeneratorAgent)
        agent.output_dir = tmp_path / "out"

        out_path = str(tmp_path / "custom" / "my_test.py")
        result = agent.save_tests(fake_result, output_path=out_path)
        assert Path(result).name == "my_test.py"

    def test_empty_result_returns_empty_string(self, tmp_path: Path):
        agent = TestGeneratorAgent.__new__(TestGeneratorAgent)
        agent.output_dir = tmp_path
        r = GenerationResult(source_file="nope.py", tests=[])
        assert agent.save_tests(r) == ""


class TestBuildTestFileContent:
    """Test _build_test_file_content helper."""

    def test_multiple_tests_combined(self, tmp_path: Path, fake_result: GenerationResult):
        # Add a second test
        mock_test2 = MagicMock()
        mock_test2.imports = ["from typing import List"]
        mock_test2.test_code = "def test_second():\n    pass"
        mock_test2.target_name = "second"
        fake_result.tests.append(mock_test2)

        agent = TestGeneratorAgent.__new__(TestGeneratorAgent)
        content = agent._build_test_file_content(fake_result.tests)

        assert "Generated tests by Test Generator Agent" in content
        assert "def test_example" in content
        assert "def test_second" in content
        assert "import pytest" in content
        assert "from typing import List" in content

    def test_no_imports(self, tmp_path: Path):
        mock_test = MagicMock()
        mock_test.imports = []
        mock_test.test_code = "def test_foo():\n    pass"
        mock_test.target_name = "foo"

        agent = TestGeneratorAgent.__new__(TestGeneratorAgent)
        content = agent._build_test_file_content([mock_test])
        assert "def test_foo" in content
        assert '"""\n' in content  # header still present


class TestGenerationMode:
    """Verify GenerationMode enum values."""

    def test_unit_value(self):
        assert GenerationMode.UNIT.value == "unit"

    def test_integration_value(self):
        assert GenerationMode.INTEGRATION.value == "integration"

    def test_both_value(self):
        assert GenerationMode.BOTH.value == "both"
