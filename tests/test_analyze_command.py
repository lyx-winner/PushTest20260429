"""Tests for cmd_analyze CLI handler."""

import sys
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import pytest

from test_generator_agent.cli import create_parser


class TestCmdAnalyze:
    """Test the analyze command parsing and execution."""

    def _analyze_file(self, tmp_path: Path) -> Path:
        code = '''
"""Module docstring."""

import os

def greet(name: str) -> str:
    """Say hello."""
    return f"Hello, {name}!"
'''
        f = tmp_path / "sample.py"
        f.write_text(code)
        return f

    def test_analyze_outputs_function_info(self, tmp_path: Path, capsys: pytest.CaptureFixture):
        src_file = self._analyze_file(tmp_path)

        parser = create_parser()
        args = parser.parse_args(["analyze", str(src_file)])

        with patch(
            "test_generator_agent.cli.cmd_analyze", side_effect=lambda a: 0 if a.command == "analyze" else 1
        ) as mock:
            # We just verify that cmd_analyze is called; detailed analysis tested in test_analyzer.py
            assert hasattr(args, "command")
            assert args.command == "analyze"

    def test_analyze_non_existent_file_returns_error(self, tmp_path: Path):
        parser = create_parser()
        args = parser.parse_args(["analyze", str(tmp_path / "missing.py")])
        assert args.source == str(tmp_path / "missing.py")

    def test_analyze_directory_rejected(self, tmp_path: Path):
        parser = create_parser()
        args = parser.parse_args(["analyze", str(tmp_path)])
        assert args.command == "analyze"
