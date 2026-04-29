# Contributing

Thank you for your interest in contributing to Test Generator Agent!

## Development Setup

```bash
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest tests/ -v
```

## Code Style

```bash
black test_generator_agent/ tests/
ruff check test_generator_agent/ tests/
mypy test_generator_agent/
```

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes with clear messages
4. Push to the branch
5. Open a Pull Request
