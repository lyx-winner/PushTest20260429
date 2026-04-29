"""Tests for CLI module."""

import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from test_generator_agent.cli import create_parser, main


class TestCreateParser:
    """Tests for argparse parser creation."""

    def test_default_help(self):
        parser = create_parser()
        # Help should not raise
        parser.parse_args(["--help"])  # noqa: B017 - we intentionally call --help here to test it exits

    def test_version_flag(self):
        parser = create_parser()
        with pytest.raises(SystemExit) as exc:
            parser.parse_args(["--version"])
        assert exc.value.code == 0

    def test_generate_command_required_argument(self):
        parser = create_parser()
        args = parser.parse_args(["generate", "src/main.py"])
        assert args.source == "src/main.py"
        assert args.mode == "both"
        assert args.output == "generated_tests"
        assert args.include_private is False
        assert args.verbose is False

    def test_generate_with_flags(self):
        parser = create_parser()
        args = parser.parse_args([
            "generate", "src/main.py", "--mode", "unit",
            "--output", "tests/", "--verbose", "--include-private"
        ])
        assert args.mode == "unit"
        assert args.output == "tests/"
        assert args.verbose
        assert args.include_private

    def test_analyze_command(self):
        parser = create_parser()
        args = parser.parse_args(["analyze", "src/main.py"])
        assert args.command == "analyze"
        assert args.source == "src/main.py"

    def test_analyze_with_verbose(self):
        parser = create_parser()
        args = parser.parse_args(["analyze", "src/main.py", "-v"])
        assert args.verbose

    def test_no_command_shows_help(self):
        parser = create_parser()
        args = parser.parse_args([])
        assert args.command is None

    def test_exclude_dirs_in_generate(self):
        parser = create_parser()
        args = parser.parse_args(["generate", "src/", "--exclude-dirs", "venv", ".git"])
        assert args.exclude_dirs == ["venv", ".git"]


class TestMain:
    """Tests for main() entry point."""

    def test_no_args_returns_zero(self):
        with patch.object(sys, "argv", ["test-generator"]):
            result = main()
        assert result == 0

    def test_generate_command_delegated(self):
        with patch(
            "test_generator_agent.cli.cmd_generate", return_value=0
        ) as mock_cmd:
            with patch.object(sys, "argv", ["test-generator", "generate", "test.py"]):
                result = main()
        mock_cmd.assert_called_once()
        assert result == 0

    def test_analyze_command_delegated(self):
        with patch(
            "test_generator_agent.cli.cmd_analyze", return_value=0
        ) as mock_cmd:
            with patch.object(sys, "argv", ["test-generator", "analyze", "test.py"]):
                result = main()
        mock_cmd.assert_called_once()
        assert result == 0

    def test_nonexistent_source_file(self, tmp_path: Path):
        with patch.object(sys, "argv", ["test-generator", "generate", "/nonexistent/path.py"]):
            result = main()
        assert result == 1
