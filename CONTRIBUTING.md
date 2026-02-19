# Contributing to HR Database RDF Converter

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](https://www.contributor-covenant.org/).

## How to Contribute

### Reporting Bugs

Before creating bug reports, please check existing issues. When creating a bug report, include:

- **Clear title and description**
- **Steps to reproduce** the behavior
- **Expected vs actual behavior**
- **Sample data** (if applicable)
- **Environment details** (OS, Python version, RDFLib version)

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- **Clear title and description**
- **Use case** - why is this enhancement valuable?
- **Proposed solution** - how should it work?
- **Alternatives considered**

### Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Make your changes**:
   - Write clear, commented code
   - Follow existing code style
   - Add tests for new functionality
   - Update documentation as needed
3. **Test your changes**:
   ```bash
   pytest tests/
   python src/hr_converter.py --validate
   ```
4. **Submit a pull request** with:
   - Clear description of changes
   - Reference to related issues
   - Screenshots/examples if applicable

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/hr-database-rdf-converter.git
cd hr-database-rdf-converter

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dev dependencies
pip install -r requirements.txt
pip install pytest black pylint mypy

# Run tests
pytest

# Check code style
black src/ tests/
pylint src/
```

## Code Style

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use [Black](https://github.com/psf/black) for formatting
- Maximum line length: 100 characters
- Use type hints where appropriate
- Write docstrings for all public functions/classes

### Example

```python
def convert_csv_to_rdf(csv_file: str, output_file: str) -> int:
    """
    Convert a CSV file to RDF/Turtle format.
    
    Args:
        csv_file: Path to input CSV file
        output_file: Path to output Turtle file
        
    Returns:
        Number of triples generated
        
    Raises:
        FileNotFoundError: If CSV file doesn't exist
        ValueError: If CSV format is invalid
    """
    # Implementation
    pass
```

## Testing Guidelines

- Write tests for all new features
- Maintain or improve code coverage
- Test with sample data in `examples/csv/`
- Test SHACL validation

```python
def test_convert_departments():
    converter = HRTarqlConverter()
    count = converter.process_departments('examples/csv/departments.csv')
    assert count == 8
    assert len(converter.graph) > 0
```

## Documentation

- Update README.md for user-facing changes
- Update docs/ for technical changes
- Add docstrings to all new functions/classes
- Include examples where appropriate

## Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add support for PostgreSQL export
fix: handle NULL values in foreign keys
docs: update SPARQL examples
test: add unit tests for salary conversion
refactor: simplify IRI construction logic
```

## Adding New Features

### Supporting Additional Tables

1. Create TARQL query in `tarql/`
2. Add processing method in `src/hr_converter.py`
3. Update SHACL schema in `schema/hr_database_shacl.ttl`
4. Add sample data in `examples/csv/`
5. Write tests
6. Update documentation

### Adding New Database Types

1. Create new converter class
2. Implement required interface
3. Add configuration options
4. Add tests with sample exports
5. Document export process

## Release Process

1. Update version in `setup.py`
2. Update CHANGELOG.md
3. Create GitHub release
4. Tag with version number
5. Build and publish to PyPI (maintainers only)

## Questions?

- Open a [GitHub Discussion](https://github.com/yourusername/hr-database-rdf-converter/discussions)
- Check existing [documentation](docs/)
- Review closed issues for similar questions

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
