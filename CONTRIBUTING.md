# Contributing to Knowledge Graph Construction System

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## 🚀 Getting Started

1. **Fork the repository**
2. **Clone your fork**
   ```bash
   git clone https://github.com/YOUR_USERNAME/AgentGoogleADK.git
   cd AgentGoogleADK/L10
   ```
3. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

## 📋 Development Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # If available
   ```

2. **Set up pre-commit hooks** (if configured)
   ```bash
   pre-commit install
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

## 🎯 Code Style

- Follow **PEP 8** guidelines
- Use **type hints** for function parameters and return values
- Write **docstrings** for all public functions and classes
- Keep functions focused and under 50 lines when possible
- Use meaningful variable and function names

### Example

```python
def process_user_goal(
    goal: Dict[str, str],
    validate: bool = True
) -> Optional[Dict[str, Any]]:
    """
    Process and validate user goal.
    
    Args:
        goal: Dictionary containing 'kind_of_graph' and 'description'
        validate: Whether to validate the goal format
        
    Returns:
        Processed goal dictionary or None if invalid
    """
    # Implementation here
    pass
```

## 🧪 Testing

- Write tests for new features
- Ensure all existing tests pass
- Aim for >80% code coverage

```bash
# Run tests
pytest tests/

# Run with coverage
pytest --cov=. tests/

# Run specific test
pytest tests/test_user_intent_agent.py
```

## 📝 Commit Messages

Use clear, descriptive commit messages following this format:

```
<type>: <subject>

<body>

<footer>
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Example
```
feat: Add schema validation to SchemaProposalAgent

Implement validation logic that checks:
- Node uniqueness constraints
- Relationship consistency
- Schema completeness

Closes #123
```

## 🔄 Pull Request Process

1. **Update documentation** if needed
2. **Add tests** for new functionality
3. **Update CHANGELOG.md** with your changes
4. **Ensure CI passes** all checks
5. **Request review** from maintainers

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
Describe testing performed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] All tests pass
```

## 🐛 Bug Reports

When reporting bugs, please include:

1. **Description** of the bug
2. **Steps to reproduce**
3. **Expected behavior**
4. **Actual behavior**
5. **Environment details** (OS, Python version, etc.)
6. **Error messages** and stack traces

## 💡 Feature Requests

For feature requests, please include:

1. **Problem description** - What problem does this solve?
2. **Proposed solution** - How should it work?
3. **Alternatives considered** - What other approaches did you think about?
4. **Additional context** - Any other relevant information

## 📚 Documentation

- Update README.md for user-facing changes
- Update docstrings for code changes
- Add examples for new features
- Update API documentation if applicable

## 🏗️ Project Structure

```
L10/
├── agents/              # Agent implementations
├── tools.py            # Tool definitions
├── helper.py           # Utility functions
├── neo4j_for_adk.py   # Neo4j integration
├── main.py            # Main entry point
├── tests/             # Test files
└── docs/              # Documentation
```

## 🤝 Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Assume good intentions

## ❓ Questions?

- Open an issue for questions
- Check existing issues and documentation first
- Be specific and provide context

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing! 🎉
