# Contributing to MAVLink GPS Bridge

Thank you for your interest in contributing to MAVLink GPS Bridge! This document provides guidelines and instructions for contributing.

## Code of Conduct

Please read and follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## How to Contribute

### Reporting Issues

- Check if the issue already exists in the [issue tracker](https://github.com/Gozgur/mavlink_gps_bridge/issues)
- Include a clear description of the problem
- Provide steps to reproduce the issue
- Include relevant logs and error messages
- Specify your environment (OS, ROS2 version, Python version)

### Suggesting Features

- Open an issue with the "enhancement" label
- Clearly describe the feature and its use case
- Explain why this feature would be useful

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests and ensure they pass
5. Commit your changes with meaningful commit messages
6. Push to your fork
7. Open a Pull Request

## Development Setup

### Prerequisites

- Python 3.8+
- ROS2 Humble or newer
- Git

### Local Development

1. Clone the repository:
```bash
git clone https://github.com/Gozgur/mavlink_gps_bridge.git
cd mavlink_gps_bridge
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

4. Install pre-commit hooks:
```bash
pre-commit install
```

## Development Workflow

### Code Style

We use several tools to maintain code quality:

- **Black**: Code formatting
- **isort**: Import sorting
- **Flake8**: Linting
- **MyPy**: Type checking
- **Bandit**: Security scanning

Run all checks:
```bash
make lint
```

### Testing

Write tests for new features and bug fixes. Run tests with:

```bash
# Run all tests
make test

# Run with coverage
make coverage

# Run specific test
pytest tests/test_mavlink_gps_node.py::TestMavlinkGPSNode::test_node_initialization
```

### Pre-commit Hooks

Pre-commit hooks run automatically before each commit. To run manually:

```bash
pre-commit run --all-files
```

### Commit Messages

Follow the conventional commits specification:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes (formatting, etc.)
- `refactor:` Code refactoring
- `test:` Test additions or changes
- `chore:` Maintenance tasks
- `ci:` CI/CD changes

Examples:
```
feat: add support for TCP connections
fix: handle disconnection gracefully
docs: update installation instructions
```

## Testing Guidelines

### Unit Tests

- Test individual functions and methods
- Mock external dependencies
- Aim for >80% code coverage

### Integration Tests

- Test component interactions
- Use realistic test data
- Test error conditions

### Test Structure

```python
def test_descriptive_name():
    """Test description."""
    # Arrange
    expected = "expected_value"
    
    # Act
    result = function_under_test()
    
    # Assert
    assert result == expected
```

## Documentation

- Update README for user-facing changes
- Add docstrings to all public functions
- Include type hints
- Update CHANGELOG.md

### Docstring Format

```python
def function_name(param1: str, param2: int) -> bool:
    """Brief description of function.
    
    Longer description if needed.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When invalid input
    """
```

## Makefile Commands

```bash
make help        # Show all commands
make install     # Install dependencies
make lint        # Run all linters
make format      # Format code
make test        # Run tests
make coverage    # Run tests with coverage
make clean       # Clean build artifacts
make build       # Build package
```

## Release Process

1. Update version in `setup.py` and `package.xml`
2. Update CHANGELOG.md
3. Create a pull request
4. After merge, create a tag: `git tag v0.1.0`
5. Push tag: `git push origin v0.1.0`
6. GitHub Actions will create a release

## ROS2 Specific Guidelines

### Package Structure

```
mavlink_gps_bridge/
├── mavlink_gps_bridge/    # Python package
├── launch/                 # Launch files
├── config/                 # Configuration files
├── tests/                  # Test files
├── resource/              # ROS2 resource marker
└── package.xml            # ROS2 package manifest
```

### ROS2 Best Practices

- Use parameter files for configuration
- Implement proper lifecycle management
- Handle node shutdown gracefully
- Use appropriate QoS profiles
- Follow ROS2 naming conventions

## Getting Help

- Check the [documentation](README.md)
- Look for similar [issues](https://github.com/Gozgur/mavlink_gps_bridge/issues)
- Ask in [discussions](https://github.com/Gozgur/mavlink_gps_bridge/discussions)
- Contact maintainers

## Recognition

Contributors will be recognized in:
- GitHub contributors page
- CHANGELOG.md for significant contributions
- Special mentions for major features

Thank you for contributing!