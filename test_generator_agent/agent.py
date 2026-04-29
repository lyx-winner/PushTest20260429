"""
Test Generator Agent - Main agent orchestrator
"""

import os
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Optional

from .analyzer import CodeAnalyzer, ModuleInfo
from .generator import GeneratedTest, TestGenerator, TestType


class GenerationMode(Enum):
    UNIT = "unit"
    INTEGRATION = "integration"
    BOTH = "both"


@dataclass
class GenerationResult:
    """Result of test generation"""
    source_file: str
    tests: list[GeneratedTest]
    output_file: Optional[str] = None
    errors: list[str] = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []


class TestGeneratorAgent:
    """Main agent that orchestrates code analysis and test generation"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "claude-sonnet-4-6-20250514",
        output_dir: str = "tests",
        verbose: bool = False
    ):
        self.generator = TestGenerator(api_key=api_key, model=model)
        self.output_dir = Path(output_dir)
        self.verbose = verbose

    def analyze_file(self, file_path: str) -> ModuleInfo:
        """Analyze a single Python file"""
        analyzer = CodeAnalyzer(file_path)
        return analyzer.analyze()

    def generate_tests(
        self,
        file_path: str,
        mode: GenerationMode = GenerationMode.BOTH,
        include_private: bool = False
    ) -> GenerationResult:
        """Generate tests for a single file"""
        result = GenerationResult(source_file=file_path, tests=[], errors=[])

        try:
            analyzer = CodeAnalyzer(file_path)
            module_info = analyzer.analyze()
            source_code = analyzer.source_code

            if mode in (GenerationMode.UNIT, GenerationMode.BOTH):
                result.tests.extend(self._generate_unit_tests(module_info, source_code, include_private))

            if mode in (GenerationMode.INTEGRATION, GenerationMode.BOTH):
                result.tests.append(self.generator.generate_integration_test(module_info, source_code))

        except Exception as e:
            result.errors.append(f"Error processing {file_path}: {str(e)}")

        return result

    def generate_tests_for_directory(
        self,
        directory: str,
        mode: GenerationMode = GenerationMode.BOTH,
        include_private: bool = False,
        exclude_dirs: Optional[set[str]] = None
    ) -> list[GenerationResult]:
        """Generate tests for all Python files in a directory"""
        results = []
        python_files = CodeAnalyzer.find_python_files(directory, exclude_dirs)

        for file_path in python_files:
            if self.verbose:
                print(f"Processing: {file_path}")

            result = self.generate_tests(str(file_path), mode, include_private)
            results.append(result)

        return results

    def save_tests(
        self,
        result: GenerationResult,
        output_path: Optional[str] = None,
        single_file: bool = True
    ) -> str:
        """Save generated tests to file(s)"""
        self.output_dir.mkdir(parents=True, exist_ok=True)

        if not result.tests:
            return ""

        if single_file or output_path:
            return self._save_single_file(result, output_path)
        else:
            return self._save_multiple_files(result)

    def _generate_unit_tests(
        self,
        module_info: ModuleInfo,
        source_code: str,
        include_private: bool
    ) -> list[GeneratedTest]:
        """Generate unit tests for functions and classes"""
        tests = []

        for func in module_info.functions:
            if not include_private and func.name.startswith("_"):
                continue

            test = self.generator.generate_unit_test(module_info, func, source_code)
            tests.append(test)

        for cls in module_info.classes:
            class_tests = self.generator.generate_class_unit_tests(module_info, cls, source_code)
            tests.extend(class_tests)

        return tests

    def _save_single_file(self, result: GenerationResult, output_path: Optional[str]) -> str:
        """Save all tests to a single file"""
        source_path = Path(result.source_file)
        test_filename = f"test_{source_path.stem}.py"

        if output_path:
            output_file = Path(output_path)
        else:
            output_file = self.output_dir / test_filename

        content = self._build_test_file_content(result.tests)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, "w", encoding="utf-8") as f:
            f.write(content)

        result.output_file = str(output_file)
        return str(output_file)

    def _save_multiple_files(self, result: GenerationResult) -> str:
        """Save tests to multiple files"""
        saved_files = []

        for i, test in enumerate(result.tests):
            source_path = Path(result.source_file)
            test_filename = f"test_{source_path.stem}_{test.target_name.replace('.', '_')}.py"
            output_file = self.output_dir / test_filename

            content = self._build_test_file_content([test])
            output_file.parent.mkdir(parents=True, exist_ok=True)

            with open(output_file, "w", encoding="utf-8") as f:
                f.write(content)

            saved_files.append(str(output_file))

        result.output_file = saved_files[0] if saved_files else None
        return saved_files[0] if saved_files else ""

    def _build_test_file_content(self, tests: list[GeneratedTest]) -> str:
        """Build complete test file content"""
        all_imports = set()
        test_bodies = []

        for test in tests:
            for imp in test.imports:
                all_imports.add(imp)
            test_bodies.append(test.test_code)

        if all_imports:
            import_section = "\n".join(sorted(all_imports)) + "\n\n"
        else:
            import_section = ""

        test_section = "\n\n".join(test_bodies)

        return f'"""\nGenerated tests by Test Generator Agent\n"""\n\n{import_section}{test_section}\n'