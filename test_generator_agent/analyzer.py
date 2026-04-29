"""
Code Analyzer - Analyzes source code to extract testable components
"""

import ast
import os
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path


@dataclass
class FunctionInfo:
    """Information about a function"""
    name: str
    args: list[str]
    returns: Optional[str]
    docstring: Optional[str]
    line_start: int
    line_end: int
    is_async: bool = False
    decorators: list[str] = field(default_factory=list)


@dataclass
class ClassInfo:
    """Information about a class"""
    name: str
    bases: list[str]
    docstring: Optional[str]
    methods: list[FunctionInfo]
    line_start: int
    line_end: int
    decorators: list[str] = field(default_factory=list)


@dataclass
class ModuleInfo:
    """Information about a module"""
    file_path: str
    imports: list[str]
    functions: list[FunctionInfo]
    classes: list[ClassInfo]
    docstring: Optional[str] = None


class CodeAnalyzer:
    """Analyzes Python source code to extract testable components"""

    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self.source_code = ""
        self.tree: Optional[ast.AST] = None

    def analyze(self) -> ModuleInfo:
        """Analyze the source file and return module information"""
        with open(self.file_path, "r", encoding="utf-8") as f:
            self.source_code = f.read()

        self.tree = ast.parse(self.source_code)
        return self._extract_module_info()

    def _extract_module_info(self) -> ModuleInfo:
        """Extract all information from the AST"""
        imports = []
        functions = []
        classes = []

        module_docstring = ast.get_docstring(self.tree)

        for node in ast.iter_child_nodes(self.tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                imports.append(self._get_import_string(node))
            elif isinstance(node, ast.FunctionDef):
                functions.append(self._extract_function_info(node))
            elif isinstance(node, ast.AsyncFunctionDef):
                functions.append(self._extract_function_info(node, is_async=True))
            elif isinstance(node, ast.ClassDef):
                classes.append(self._extract_class_info(node))

        return ModuleInfo(
            file_path=str(self.file_path),
            imports=imports,
            functions=functions,
            classes=classes,
            docstring=module_docstring
        )

    def _get_import_string(self, node: ast.AST) -> str:
        """Convert import node to string"""
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
            return f"import {', '.join(names)}"
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            names = [alias.name for alias in node.names]
            return f"from {module} import {', '.join(names)}"
        return ""

    def _extract_function_info(self, node: ast.FunctionDef | ast.AsyncFunctionDef, is_async: bool = False) -> FunctionInfo:
        """Extract function information from AST node"""
        args = [arg.arg for arg in node.args.args]

        returns = None
        if node.returns:
            returns = ast.unparse(node.returns) if hasattr(ast, 'unparse') else None

        docstring = ast.get_docstring(node)
        decorators = [ast.unparse(d) if hasattr(ast, 'unparse') else d.attr if isinstance(d, ast.Attribute) else d.id for d in node.decorator_list]

        return FunctionInfo(
            name=node.name,
            args=args,
            returns=returns,
            docstring=docstring,
            line_start=node.lineno,
            line_end=node.end_lineno or node.lineno,
            is_async=is_async,
            decorators=decorators
        )

    def _extract_class_info(self, node: ast.ClassDef) -> ClassInfo:
        """Extract class information from AST node"""
        bases = []
        for base in node.bases:
            if isinstance(base, ast.Name):
                bases.append(base.id)
            elif isinstance(base, ast.Attribute):
                bases.append(ast.unparse(base) if hasattr(ast, 'unparse') else base.attr)

        methods = []
        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                methods.append(self._extract_function_info(item))
            elif isinstance(item, ast.AsyncFunctionDef):
                methods.append(self._extract_function_info(item, is_async=True))

        docstring = ast.get_docstring(node)
        decorators = [ast.unparse(d) if hasattr(ast, 'unparse') else d.attr if isinstance(d, ast.Attribute) else d.id for d in node.decorator_list]

        return ClassInfo(
            name=node.name,
            bases=bases,
            docstring=docstring,
            methods=methods,
            line_start=node.lineno,
            line_end=node.end_lineno or node.lineno,
            decorators=decorators
        )

    def get_source_segment(self, line_start: int, line_end: int) -> str:
        """Get source code segment by line numbers"""
        lines = self.source_code.splitlines()
        return "\n".join(lines[line_start - 1:line_end])

    @staticmethod
    def find_python_files(directory: str, exclude_dirs: Optional[set[str]] = None) -> list[Path]:
        """Find all Python files in a directory"""
        exclude_dirs = exclude_dirs or {"venv", ".venv", "__pycache__", ".git", "node_modules", "tests", "test", "generated_tests"}
        python_files = []

        for root, dirs, files in os.walk(directory):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            for file in files:
                if file.endswith(".py"):
                    python_files.append(Path(root) / file)

        return sorted(python_files)