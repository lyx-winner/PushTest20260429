"""Tests for CodeAnalyzer."""

import ast
import textwrap
from pathlib import Path
from unittest.mock import patch

import pytest

from test_generator_agent.analyzer import CodeAnalyzer, ClassInfo, FunctionInfo, ModuleInfo


@pytest.fixture
def simple_module_path(tmp_path: Path) -> Path:
    """Create a temporary Python file for testing."""
    code = textwrap.dedent("""
        '''Module docstring.'''

        import os
        from typing import Optional

        def greet(name: str) -> str:
            '''Greet a person.'''
            return f"Hello, {name}!"

        class MyClass:
            '''A test class.'''

            def __init__(self, value: int):
                self.value = value

            def get_value(self) -> int:
                return self.value

            def _private_method(self):
                pass
    """)
    module_file = tmp_path / "sample.py"
    module_file.write_text(code)
    return module_file


class TestCodeAnalyzer:
    """Tests for CodeAnalyzer."""

    def test_analyze_module_info(self, simple_module_path: Path):
        analyzer = CodeAnalyzer(str(simple_module_path))
        module_info = analyzer.analyze()

        assert isinstance(module_info, ModuleInfo)
        assert module_info.docstring == "Module docstring."
        assert str(simple_module_path) in module_info.file_path

    def test_analyze_functions(self, simple_module_path: Path):
        analyzer = CodeAnalyzer(str(simple_module_path))
        module_info = analyzer.analyze()

        assert len(module_info.functions) == 1
        func = module_info.functions[0]
        assert func.name == "greet"
        assert func.args == ["name"]
        assert func.returns == "str"
        assert func.docstring == "Greet a person."

    def test_analyze_classes(self, simple_module_path: Path):
        analyzer = CodeAnalyzer(str(simple_module_path))
        module_info = analyzer.analyze()

        assert len(module_info.classes) == 1
        cls = module_info.classes[0]
        assert isinstance(cls, ClassInfo)
        assert cls.name == "MyClass"
        assert len(cls.methods) == 3

    def test_class_methods(self, simple_module_path: Path):
        analyzer = CodeAnalyzer(str(simple_module_path))
        module_info = analyzer.analyze()

        cls = module_info.classes[0]
        method_names = [m.name for m in cls.methods]
        assert "__init__" in method_names
        assert "get_value" in method_names
        assert "_private_method" in method_names

    def test_imports(self, simple_module_path: Path):
        analyzer = CodeAnalyzer(str(simple_module_path))
        module_info = analyzer.analyze()

        assert len(module_info.imports) == 2
        assert "import os" in module_info.imports
        assert "from typing import Optional" in module_info.imports

    def test_get_source_segment(self, simple_module_path: Path):
        analyzer = CodeAnalyzer(str(simple_module_path))
        module_info = analyzer.analyze()

        func = module_info.functions[0]
        segment = analyzer.get_source_segment(func.line_start, func.line_end)
        assert "def greet" in segment
        assert "Hello" in segment

    def test_find_python_files(self, tmp_path: Path):
        (tmp_path / "valid.py").write_text("# valid")
        (tmp_path / "another.py").write_text("# another")
        (tmp_path / "not_python.txt").write_text("# txt")

        cache_dir = tmp_path / "__pycache__"
        cache_dir.mkdir()
        (cache_dir / "cached.pyc").write_text("# cache")

        python_files = CodeAnalyzer.find_python_files(str(tmp_path))
        assert len(python_files) == 2
        assert all(f.suffix == ".py" for f in python_files)

    def test_find_python_files_excludes_dirs(self, tmp_path: Path):
        (tmp_path / "valid.py").write_text("# valid")
        venv = tmp_path / "venv"
        venv.mkdir()
        (venv / "script.py").write_text("# venv")

        python_files = CodeAnalyzer.find_python_files(str(tmp_path))
        assert len(python_files) == 1
        assert python_files[0].name == "valid.py"

    def test_async_function(self, tmp_path: Path):
        code = textwrap.dedent("""
            async def fetch_data(url: str) -> str:
                return "data"
        """)
        module_file = tmp_path / "async_module.py"
        module_file.write_text(code)

        analyzer = CodeAnalyzer(str(module_file))
        module_info = analyzer.analyze()

        assert len(module_info.functions) == 1
        assert module_info.functions[0].is_async
        assert module_info.functions[0].name == "fetch_data"

    def test_decorated_function(self, tmp_path: Path):
        code = textwrap.dedent("""
            def my_decorator(func):
                return func

            @my_decorator
            def decorated_func():
                pass
        """)
        module_file = tmp_path / "decorated_module.py"
        module_file.write_text(code)

        analyzer = CodeAnalyzer(str(module_file))
        module_info = analyzer.analyze()

        decorated = [f for f in module_info.functions if f.name == "decorated_func"][0]
        assert len(decorated.decorators) == 1

    def test_class_bases(self, tmp_path: Path):
        code = textwrap.dedent("""
            class Parent:
                pass

            class Child(Parent):
                pass
        """)
        module_file = tmp_path / "inheritance.py"
        module_file.write_text(code)

        analyzer = CodeAnalyzer(str(module_file))
        module_info = analyzer.analyze()

        child_class = [c for c in module_info.classes if c.name == "Child"][0]
        assert "Parent" in child_class.bases

    def test_module_with_no_functions(self, tmp_path: Path):
        code = "X = 42\n"
        module_file = tmp_path / "no_funcs.py"
        module_file.write_text(code)

        analyzer = CodeAnalyzer(str(module_file))
        module_info = analyzer.analyze()

        assert len(module_info.functions) == 0
        assert len(module_info.classes) == 0
