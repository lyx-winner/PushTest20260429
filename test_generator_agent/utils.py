"""
Utility functions for Test Generator Agent
"""

import os
import re
from pathlib import Path
from typing import Optional


def ensure_dir(path: str | Path) -> Path:
    """Ensure directory exists, create if needed"""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def get_module_name(file_path: str | Path) -> str:
    """Convert file path to Python module name"""
    path = Path(file_path)
    parts = list(path.parts)

    if parts[-1] == "__init__.py":
        parts = parts[:-1]
    else:
        parts[-1] = parts[-1].replace(".py", "")

    return ".".join(parts)


def sanitize_test_name(name: str) -> str:
    """Convert a name to valid test function name"""
    sanitized = re.sub(r"[^a-zA-Z0-9_]", "_", name)
    sanitized = re.sub(r"_+", "_", sanitized)
    sanitized = sanitized.strip("_")
    return sanitized.lower()


def find_project_root(start_path: str | Path) -> Optional[Path]:
    """Find project root by looking for common markers"""
    markers = ["pyproject.toml", "setup.py", "setup.cfg", ".git", "requirements.txt"]
    path = Path(start_path).resolve()

    while path != path.parent:
        for marker in markers:
            if (path / marker).exists():
                return path
        path = path.parent

    return None


def get_relative_import_path(source_file: str | Path, test_file: str | Path) -> str:
    """Calculate relative import path from test file to source file"""
    source = Path(source_file).resolve()
    test = Path(test_file).resolve()

    source_parts = list(source.parts)
    test_parts = list(test.parts)

    common = 0
    for s, t in zip(source_parts, test_parts):
        if s == t:
            common += 1
        else:
            break

    up_levels = len(test_parts) - common - 1
    rel_path = source_parts[common:]

    import_path = "." * (up_levels + 1) + ".".join(rel_path[:-1]) + "." + rel_path[-1].replace(".py", "")
    return import_path


def format_code(code: str) -> str:
    """Basic code formatting (remove extra blank lines, etc.)"""
    lines = code.splitlines()
    formatted = []
    prev_blank = False

    for line in lines:
        is_blank = not line.strip()
        if is_blank and prev_blank:
            continue
        formatted.append(line)
        prev_blank = is_blank

    while formatted and not formatted[-1].strip():
        formatted.pop()

    return "\n".join(formatted) + "\n"


def check_api_key() -> bool:
    """Check if API key is configured"""
    return bool(os.environ.get("ANTHROPIC_API_KEY"))