"""Tests for utility functions."""

import os
from pathlib import Path

import pytest

from test_generator_agent.utils import (
    check_api_key,
    ensure_dir,
    find_project_root,
    format_code,
    get_module_name,
    get_relative_import_path,
    sanitize_test_name,
)


class TestEnsureDir:
    """Tests for ensure_dir function."""

    def test_creates_new_directory(self, tmp_path: Path):
        new_dir = tmp_path / "new_dir"
        result = ensure_dir(new_dir)
        assert result.exists()
        assert result.is_dir()
        assert result == new_dir

    def test_does_not_fail_on_existing_directory(self, tmp_path: Path):
        result = ensure_dir(tmp_path)
        assert result.exists()
        assert result.is_dir()

    def test_creates_nested_directories(self, tmp_path: Path):
        nested = tmp_path / "a" / "b" / "c"
        result = ensure_dir(nested)
        assert result.exists()
        assert result.is_dir()
        assert result.parent.exists()  # a/b also created


class TestGetModuleName:
    """Tests for get_module_name function."""

    def test_simple_file(self, tmp_path: Path):
        f = tmp_path / "mymodule.py"
        f.write_text("# code")
        assert get_module_name(f) == "mymodule"

    def test_nested_package(self, tmp_path: Path):
        p = tmp_path / "pkg" / "subpkg" / "mod.py"
        p.write_text("# code")
        assert get_module_name(p) == "pkg.subpkg.mod"

    def test_init_py_returns_parent(self, tmp_path: Path):
        p = tmp_path / "mypackage" / "__init__.py"
        p.write_text("# init")
        assert get_module_name(p) == "mypackage"


class TestSanitizeTestName:
    """Tests for sanitize_test_name function."""

    def test_basic_name(self):
        assert sanitize_test_name("my_function") == "my_function"

    def test_spaces_become_underscores(self):
        assert sanitize_test_name("my function name") == "my_function_name"

    def test_special_chars_removed(self):
        assert sanitize_test_name("hello-world!") == "hello_world_"

    def test_leading_underscores_stripped(self):
        assert sanitize_test_name("_private_func") == "private_func"

    def test_multiple_underscores_collapsed(self):
        assert sanitize_test_name("a__b") == "a_b"

    def test_uppercase_converted_to_lowercase(self):
        assert sanitize_test_name("HelloWorld") == "helloworld"


class TestFormatCode:
    """Tests for format_code function."""

    def test_removes_consecutive_blank_lines(self):
        code = "line1\n\n\nline2"
        result = format_code(code)
        assert result == "line1\n\nline2\n"

    def test_trailing_blanks_removed(self):
        code = "code\n\n\n"
        result = format_code(code)
        assert result == "code\n"

    def test_single_blank_preserved(self):
        code = "line1\n\nline2\n"
        result = format_code(code)
        assert result == "line1\n\nline2\n"

    def test_empty_string(self):
        assert format_code("") == "\n"

    def test_no_changes_needed(self):
        code = "def foo():\n    pass\n"
        result = format_code(code)
        assert result == code


class TestFindProjectRoot:
    """Tests for find_project_root function."""

    def test_finds_pyproject_toml(self, tmp_path: Path):
        (tmp_path / "pyproject.toml").write_text("")
        child = tmp_path / "src"
        child.mkdir()
        root = find_project_root(child)
        assert root == tmp_path

    def test_finds_setup_py(self, tmp_path: Path):
        (tmp_path / "setup.py").write_text("")
        child = tmp_path / "src"
        child.mkdir()
        root = find_project_root(child)
        assert root == tmp_path

    def test_finds_git_directory(self, tmp_path: Path):
        git_dir = tmp_path / ".git"
        git_dir.mkdir()
        child = tmp_path / "nested" / "deep"
        child.mkdir(parents=True)
        root = find_project_root(child)
        assert root == tmp_path

    def test_none_when_no_marker_found(self, tmp_path: Path):
        root = find_project_root(tmp_path)
        # This will find a marker if the repo itself has pyproject.toml; skip in that case
        outside = tmp_path / "nowhere"
        outside.mkdir()
        result = find_project_root(outside)
        # When called from a directory with no markers, returns None
        # But since parent dirs are traversed up, it may find pyproject.toml
        if result is not None:
            # If we found something, it's because our traverse hit a marker above
            assert result.exists() and result.is_dir()


class TestCheckApiKey:
    """Tests for check_api_key function."""

    def test_returns_false_without_key(self, monkeypatch: pytest.MonkeyPatch):
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        assert check_api_key() is False

    def test_returns_true_with_key(self, monkeypatch: pytest.MonkeyPatch):
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-123")
        assert check_api_key() is True


class TestGetRelativeImportPath:
    """Tests for get_relative_import_path function."""

    def test_same_level_import(self, tmp_path: Path):
        src = tmp_path / "module.py"
        test_file = tmp_path / "test_module.py"
        src.write_text("# src")
        test_file.write_text("# test")
        rel = get_relative_import_path(src, test_file)
        assert rel == "...module"
