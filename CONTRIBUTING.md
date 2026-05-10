# Contributing to DeviceLens

Thank you for your interest in contributing to DeviceLens! 🎉

## Development Setup

```bash
# Clone the repository
git clone https://github.com/gitstq/DeviceLens.git
cd DeviceLens

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=devicelens
```

## How to Contribute

### Reporting Bugs
1. Open an Issue with the bug report template
2. Include your OS, Python version, and DeviceLens version
3. Provide steps to reproduce the issue
4. Attach any relevant logs or screenshots

### Submitting Pull Requests
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass (`pytest tests/ -v`)
6. Commit with conventional commits (`feat:`, `fix:`, `docs:`, etc.)
7. Push to your fork (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Commit Message Convention
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation changes
- `refactor:` Code refactoring
- `test:` Test additions/changes
- `chore:` Build/tooling changes

## Code Style
- Follow PEP 8
- Use type hints where possible
- Add docstrings to all public functions and classes
- Keep functions focused and small

## License
By contributing, you agree that your contributions will be licensed under the MIT License.
