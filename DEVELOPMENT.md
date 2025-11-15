# Development Guide

## Setting Up Development Environment

### Prerequisites

- Python 3.8 or higher
- Git
- Virtual environment tool (venv or virtualenv)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd jira-scraper-llm
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # For development tools
   ```

4. **Verify installation**
   ```bash
   python -m src.main --help
   ```

## Project Structure

```
jira-scraper-llm/
├── src/                    # Source code
│   ├── config.py          # Configuration management
│   ├── scraper.py         # Jira API client
│   ├── state_manager.py   # Progress tracking
│   ├── transformer.py     # Data transformation
│   ├── main.py           # CLI entry point
│   └── utils/            # Utility functions
├── examples/              # Usage examples
├── tests/                # Test suite
├── data/                 # Data directories
│   ├── raw/             # Raw scraped data
│   ├── processed/       # Transformed data
│   ├── state/           # State files
│   └── logs/            # Log files
├── requirements.txt      # Production dependencies
├── requirements-dev.txt  # Development dependencies
├── setup.py             # Package setup
└── README.md            # Documentation
```

## Development Workflow

### Code Style

We follow PEP 8 with some modifications:

- Line length: 100 characters
- Use type hints where appropriate
- Docstrings: Google style

**Format code:**
```bash
black src/ examples/
isort src/ examples/
```

**Lint code:**
```bash
flake8 src/ examples/
pylint src/
```

### Type Checking

```bash
mypy src/
```

### Testing

Run tests with pytest:

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/test_scraper.py -v

# Run specific test
pytest tests/test_scraper.py::test_rate_limiting -v
```

### Adding New Features

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Implement the feature**
   - Write code in `src/`
   - Add tests in `tests/`
   - Update documentation

3. **Test thoroughly**
   ```bash
   pytest tests/ -v
   flake8 src/
   mypy src/
   ```

4. **Commit and push**
   ```bash
   git add .
   git commit -m "Add feature: description"
   git push origin feature/your-feature-name
   ```

5. **Create pull request**

## Debugging

### Enable Debug Logging

```bash
python -m src.main scrape --log-level DEBUG --log-file debug.log
```

### Common Issues

1. **Rate Limiting**
   - Reduce `requests_per_second` in config
   - Increase retry delays

2. **Connection Timeouts**
   - Increase `read_timeout` in config
   - Check network connectivity

3. **State Corruption**
   - Delete `data/state/*.json`
   - Run with `--reset` flag

## Performance Profiling

```bash
# Profile scraper
python -m cProfile -o profile.stats -m src.main scrape --max-issues 100

# Analyze profile
python -m pstats profile.stats
```

## Contributing Guidelines

### Code Review Checklist

- [ ] Code follows PEP 8 style guide
- [ ] Type hints are used appropriately
- [ ] Docstrings are complete and accurate
- [ ] Tests cover new functionality
- [ ] All tests pass
- [ ] No linting errors
- [ ] Documentation is updated
- [ ] CHANGELOG is updated

### Commit Messages

Use conventional commits format:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

Examples:
```
feat(scraper): add support for custom JQL queries
fix(transformer): handle missing description field
docs(readme): update installation instructions
```

## Release Process

1. Update version in `setup.py` and `src/__init__.py`
2. Update CHANGELOG.md
3. Create git tag: `git tag -a v1.0.0 -m "Release v1.0.0"`
4. Push tag: `git push origin v1.0.0`
5. Create GitHub release

## Architecture Decisions

### Why REST API over HTML Scraping?

- **Stability**: API contracts are more stable than HTML structure
- **Efficiency**: JSON responses are smaller and easier to parse
- **Rate Limiting**: APIs have explicit rate limit headers
- **Documentation**: Well-documented endpoints and parameters

### Why JSONL Format?

- **Streaming**: Process one line at a time (memory efficient)
- **Resume**: Easy to append without loading entire file
- **Compatibility**: Standard format for LLM training pipelines

### Why State Management?

- **Resumability**: Long-running scrapes can be interrupted
- **Efficiency**: Don't re-scrape already fetched data
- **Debugging**: Track exactly where failures occur

## Resources

- [Jira REST API Documentation](https://docs.atlassian.com/software/jira/docs/api/REST/latest/)
- [Apache Jira Instance](https://issues.apache.org/jira)
- [PEP 8 Style Guide](https://pep8.org/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
