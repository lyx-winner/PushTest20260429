"""
Test Generator - Generates test code using Claude API
"""

import os
from dataclasses import dataclass
from enum import Enum
from typing import Optional

try:
    import anthropic
except ImportError:
    anthropic = None

from .analyzer import ClassInfo, FunctionInfo, ModuleInfo


class TestType(Enum):
    UNIT = "unit"
    INTEGRATION = "integration"


@dataclass
class GeneratedTest:
    """Container for generated test code"""
    test_type: TestType
    target_name: str
    source_file: str
    test_code: str
    imports: list[str]


class TestGenerator:
    """Generates tests using Claude API"""

    SYSTEM_PROMPT = """You are an expert test engineer specializing in Python testing.
Your task is to generate comprehensive, well-structured test code.

Guidelines:
1. Use pytest framework conventions
2. Include edge cases and boundary conditions
3. Use parametrize for testing multiple inputs
4. Mock external dependencies appropriately
5. Include descriptive test names and docstrings
6. Follow AAA pattern (Arrange, Act, Assert)
7. Ensure tests are isolated and independent
8. Handle both happy path and error cases"""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-sonnet-4-6-20250514"):
        if anthropic is None:
            raise ImportError("anthropic package is required. Install with: pip install anthropic")

        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("API key is required. Set ANTHROPIC_API_KEY environment variable or pass api_key parameter")

        self.model = model
        self.client = anthropic.Anthropic(api_key=self.api_key)

    def generate_unit_test(self, module_info: ModuleInfo, function: FunctionInfo, source_code: str) -> GeneratedTest:
        """Generate unit test for a function"""
        prompt = self._build_unit_test_prompt(module_info, function, source_code)
        response = self._call_claude(prompt)
        return GeneratedTest(
            test_type=TestType.UNIT,
            target_name=function.name,
            source_file=module_info.file_path,
            test_code=response,
            imports=self._extract_imports(response)
        )

    def generate_class_unit_tests(self, module_info: ModuleInfo, class_info: ClassInfo, source_code: str) -> list[GeneratedTest]:
        """Generate unit tests for all methods in a class"""
        tests = []
        class_source = source_code.splitlines()[class_info.line_start - 1:class_info.line_end]

        for method in class_info.methods:
            if method.name.startswith("_") and not method.name.startswith("__"):
                continue

            prompt = self._build_method_test_prompt(module_info, class_info, method, "\n".join(class_source))
            response = self._call_claude(prompt)
            tests.append(GeneratedTest(
                test_type=TestType.UNIT,
                target_name=f"{class_info.name}.{method.name}",
                source_file=module_info.file_path,
                test_code=response,
                imports=self._extract_imports(response)
            ))

        return tests

    def generate_integration_test(self, module_info: ModuleInfo, source_code: str) -> GeneratedTest:
        """Generate integration tests for a module"""
        prompt = self._build_integration_test_prompt(module_info, source_code)
        response = self._call_claude(prompt)
        return GeneratedTest(
            test_type=TestType.INTEGRATION,
            target_name=module_info.file_path,
            source_file=module_info.file_path,
            test_code=response,
            imports=self._extract_imports(response)
        )

    def _build_unit_test_prompt(self, module_info: ModuleInfo, function: FunctionInfo, source_code: str) -> str:
        """Build prompt for unit test generation"""
        return f"""Generate comprehensive pytest unit tests for the following function.

Module: {module_info.file_path}
Function: {function.name}
Arguments: {', '.join(function.args)}
Returns: {function.returns or 'Unknown'}
Docstring: {function.docstring or 'None'}

Source Code:
```python
{source_code}
```

Requirements:
1. Test all edge cases and boundary conditions
2. Use pytest.mark.parametrize for testing multiple inputs
3. Mock any external dependencies
4. Include tests for error handling
5. Follow descriptive naming convention: test_<function>_<scenario>

Generate only the test code, no explanations needed."""

    def _build_method_test_prompt(self, module_info: ModuleInfo, class_info: ClassInfo, method: FunctionInfo, class_source: str) -> str:
        """Build prompt for class method test generation"""
        return f"""Generate comprehensive pytest unit tests for the following class method.

Module: {module_info.file_path}
Class: {class_info.name}
Method: {method.name}
Arguments: {', '.join(method.args)}
Returns: {method.returns or 'Unknown'}
Docstring: {method.docstring or 'None'}

Class Source:
```python
{class_source}
```

Requirements:
1. Create fixtures for class instantiation
2. Test all method behaviors including edge cases
3. Use pytest.mark.parametrize where appropriate
4. Mock external dependencies
5. Include tests for error handling
6. Follow naming: test_<Class>_<method>_<scenario>

Generate only the test code, no explanations needed."""

    def _build_integration_test_prompt(self, module_info: ModuleInfo, source_code: str) -> str:
        """Build prompt for integration test generation"""
        functions_summary = "\n".join([
            f"- {f.name}({', '.join(f.args)})" for f in module_info.functions
        ])
        classes_summary = "\n".join([
            f"- {c.name}: methods={[m.name for m in c.methods]}"
            for c in module_info.classes
        ])

        return f"""Generate comprehensive pytest integration tests for the following module.

Module: {module_info.file_path}

Functions:
{functions_summary}

Classes:
{classes_summary}

Source Code:
```python
{source_code}
```

Requirements:
1. Test interactions between components
2. Use realistic test data
3. Test end-to-end workflows
4. Include setup and teardown fixtures
5. Test error propagation
6. Mock only external services (databases, APIs)
7. Follow naming: test_integration_<workflow>

Generate only the test code, no explanations needed."""

    def _call_claude(self, prompt: str) -> str:
        """Call Claude API with prompt"""
        message = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=self.SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text

    def _extract_imports(self, code: str) -> list[str]:
        """Extract import statements from generated code"""
        imports = []
        for line in code.splitlines():
            stripped = line.strip()
            if stripped.startswith("import ") or stripped.startswith("from "):
                imports.append(stripped)
        return imports