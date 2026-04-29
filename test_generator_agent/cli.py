"""
CLI interface for Test Generator Agent
"""

import argparse
import sys
from pathlib import Path

from .agent import GenerationMode, TestGeneratorAgent


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser"""
    parser = argparse.ArgumentParser(
        prog="test-generator",
        description="AI-powered test generation agent using Claude API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate all tests for a file
  test-generator generate src/main.py

  # Generate only unit tests
  test-generator generate src/main.py --mode unit

  # Generate tests for entire directory
  test-generator generate src/ --output tests/

  # Analyze a file without generating tests
  test-generator analyze src/main.py

  # Set API key via environment variable
  export ANTHROPIC_API_KEY=your-key-here
"""
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Generate command
    gen_parser = subparsers.add_parser("generate", help="Generate tests for source files")
    gen_parser.add_argument(
        "source",
        type=str,
        help="Source file or directory to generate tests for"
    )
    gen_parser.add_argument(
        "--mode", "-m",
        type=str,
        choices=["unit", "integration", "both"],
        default="both",
        help="Type of tests to generate (default: both)"
    )
    gen_parser.add_argument(
        "--output", "-o",
        type=str,
        default="generated_tests",
        help="Output directory for generated tests (default: generated_tests)"
    )
    gen_parser.add_argument(
        "--api-key",
        type=str,
        help="Anthropic API key (or set ANTHROPIC_API_KEY env var)"
    )
    gen_parser.add_argument(
        "--model",
        type=str,
        default="claude-sonnet-4-6-20250514",
        help="Claude model to use (default: claude-sonnet-4-6-20250514)"
    )
    gen_parser.add_argument(
        "--include-private",
        action="store_true",
        help="Include tests for private methods (starting with _)"
    )
    gen_parser.add_argument(
        "--single-file",
        action="store_true",
        default=True,
        help="Save all tests for a source file in one test file (default: True)"
    )
    gen_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    gen_parser.add_argument(
        "--exclude-dirs",
        type=str,
        nargs="+",
        default=["venv", ".venv", "__pycache__", ".git", "node_modules", "tests", "test", "generated_tests"],
        help="Directories to exclude when processing directories"
    )

    # Analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Analyze source files without generating tests")
    analyze_parser.add_argument(
        "source",
        type=str,
        help="Source file to analyze"
    )
    analyze_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed analysis"
    )

    # Version command
    parser.add_argument("--version", action="version", version="%(prog)s 1.0.0")

    return parser


def cmd_generate(args) -> int:
    """Handle generate command"""
    source = Path(args.source)

    if not source.exists():
        print(f"Error: Source '{args.source}' does not exist", file=sys.stderr)
        return 1

    mode_map = {
        "unit": GenerationMode.UNIT,
        "integration": GenerationMode.INTEGRATION,
        "both": GenerationMode.BOTH
    }
    mode = mode_map[args.mode]

    try:
        agent = TestGeneratorAgent(
            api_key=args.api_key,
            model=args.model,
            output_dir=args.output,
            verbose=args.verbose
        )

        if source.is_file():
            print(f"Generating {args.mode} tests for: {source}")
            result = agent.generate_tests(
                str(source),
                mode=mode,
                include_private=args.include_private
            )

            if result.errors:
                for error in result.errors:
                    print(f"Error: {error}", file=sys.stderr)
                return 1

            output_file = agent.save_tests(result, single_file=args.single_file)
            print(f"Generated {len(result.tests)} test(s) -> {output_file}")

        elif source.is_dir():
            print(f"Generating {args.mode} tests for directory: {source}")
            results = agent.generate_tests_for_directory(
                str(source),
                mode=mode,
                include_private=args.include_private,
                exclude_dirs=set(args.exclude_dirs)
            )

            total_tests = 0
            for result in results:
                if result.tests:
                    output_file = agent.save_tests(result, single_file=args.single_file)
                    total_tests += len(result.tests)
                    if args.verbose:
                        print(f"  {result.source_file} -> {output_file}")

                if result.errors:
                    for error in result.errors:
                        print(f"Error: {error}", file=sys.stderr)

            print(f"Generated {total_tests} test(s) in {len(results)} file(s)")

        else:
            print(f"Error: '{args.source}' is neither a file nor a directory", file=sys.stderr)
            return 1

        return 0

    except ValueError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        return 1
    except ImportError as e:
        print(f"Dependency error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


def cmd_analyze(args) -> int:
    """Handle analyze command"""
    source = Path(args.source)

    if not source.exists():
        print(f"Error: Source '{args.source}' does not exist", file=sys.stderr)
        return 1

    if not source.is_file():
        print(f"Error: '{args.source}' is not a file", file=sys.stderr)
        return 1

    try:
        agent = TestGeneratorAgent.__new__(TestGeneratorAgent)
        module_info = agent.analyze_file(str(source))

        print(f"\nModule: {module_info.file_path}")
        print(f"Docstring: {module_info.docstring or 'None'}\n")

        print(f"Imports ({len(module_info.imports)}):")
        for imp in module_info.imports:
            print(f"  {imp}")

        print(f"\nFunctions ({len(module_info.functions)}):")
        for func in module_info.functions:
            args_str = ", ".join(func.args)
            print(f"  {func.name}({args_str}) -> {func.returns or 'Any'}")
            if args.verbose and func.docstring:
                print(f"    Docstring: {func.docstring[:50]}...")

        print(f"\nClasses ({len(module_info.classes)}):")
        for cls in module_info.classes:
            bases_str = f"({', '.join(cls.bases)})" if cls.bases else ""
            print(f"  class {cls.name}{bases_str}")
            for method in cls.methods:
                print(f"    - {method.name}({', '.join(method.args)})")
            if args.verbose and cls.docstring:
                print(f"    Docstring: {cls.docstring[:50]}...")

        return 0

    except Exception as e:
        print(f"Error analyzing file: {e}", file=sys.stderr)
        return 1


def main() -> int:
    """Main entry point"""
    parser = create_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "generate":
        return cmd_generate(args)
    elif args.command == "analyze":
        return cmd_analyze(args)

    return 0


if __name__ == "__main__":
    sys.exit(main())