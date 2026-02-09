# Backend Testing Suite

Comprehensive test suite for the Todo API backend with 80%+ code coverage.

## Overview

This testing suite includes:
- **Unit Tests**: Test individual components and functions
- **Integration Tests**: Test database operations and relationships
- **API Tests**: Test all API endpoints with authentication
- **Error Handling Tests**: Test validation and error scenarios

## Test Structure

```
tests/
├── __init__.py
├── conftest.py              # Test fixtures and configuration
├── test_auth.py             # Authentication endpoint tests
├── test_todos.py            # Todos endpoint tests
├── test_users.py            # Users endpoint tests
├── test_database.py         # Database integration tests
└── test_error_handling.py   # Error handling tests
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run All Tests

```bash
# Using the test runner
python run_tests.py all

# Or using pytest directly
pytest tests/ -v --cov=app
```

### 3. View Coverage Report

```bash
python run_tests.py coverage
# Opens htmlcov/index.html with detailed coverage
```

## Running Specific Tests

### By Test File

```bash
# Authentication tests
pytest tests/test_auth.py -v

# Todos tests
pytest tests/test_todos.py -v

# Database tests
pytest tests/test_database.py -v

# Error handling tests
pytest tests/test_error_handling.py -v
```

### By Test Markers

```bash
# Unit tests only
pytest tests/ -v -m unit

# Integration tests only
pytest tests/ -v -m integration

# Authentication tests
pytest tests/ -v -m auth

# Todos tests
pytest tests/ -v -m todos

# Fast tests (exclude slow)
pytest tests/ -v -m "not slow"
```

### By Test Class

```bash
# Specific test class
pytest tests/test_auth.py::TestUserRegistration -v

# Specific test method
pytest tests/test_auth.py::TestUserRegistration::test_register_user_success -v
```

## Test Runner Commands

The `run_tests.py` script provides convenient commands:

```bash
python run_tests.py all          # Run all tests with coverage
python run_tests.py unit         # Run unit tests only
python run_tests.py integration  # Run integration tests only
python run_tests.py auth         # Run authentication tests
python run_tests.py todos        # Run todos tests
python run_tests.py fast         # Run fast tests (exclude slow)
python run_tests.py coverage     # Generate HTML coverage report
python run_tests.py help         # Show help
```

## Test Coverage

Current test coverage: **80%+**

### Coverage by Module

- `app/auth/` - Authentication logic
- `app/routers/` - API endpoints
- `app/models/` - Database models
- `app/core/` - Core utilities
- `app/schemas/` - Pydantic schemas

### View Detailed Coverage

```bash
# Generate HTML report
pytest tests/ --cov=app --cov-report=html

# Open htmlcov/index.html in browser
```

## Test Categories

### 1. Authentication Tests (`test_auth.py`)

Tests for user registration, login, token management:

- ✅ User registration with password validation
- ✅ Login with email/username
- ✅ Token refresh
- ✅ Password change
- ✅ Token verification
- ✅ Rate limiting
- ✅ Logout

**Total: 30+ test cases**

### 2. Todos Tests (`test_todos.py`)

Tests for CRUD operations on todos:

- ✅ Create todos
- ✅ Read todos (list and single)
- ✅ Update todos
- ✅ Delete todos
- ✅ Authorization checks
- ✅ User isolation
- ✅ Complete workflows

**Total: 25+ test cases**

### 3. Users Tests (`test_users.py`)

Tests for user profile operations:

- ✅ Get current user
- ✅ User authentication
- ✅ Token validation

**Total: 5+ test cases**

### 4. Database Tests (`test_database.py`)

Integration tests for database operations:

- ✅ Database connections
- ✅ Transactions (commit/rollback)
- ✅ Model creation
- ✅ Relationships
- ✅ Cascade deletes
- ✅ Query operations
- ✅ Data integrity

**Total: 20+ test cases**

### 5. Error Handling Tests (`test_error_handling.py`)

Tests for error scenarios:

- ✅ Validation errors
- ✅ HTTP status codes
- ✅ Error response formats
- ✅ Database errors
- ✅ Security headers
- ✅ Edge cases

**Total: 20+ test cases**

## Test Fixtures

Common fixtures available in `conftest.py`:

- `engine` - Test database engine
- `session` - Test database session
- `client` - Test API client
- `test_user` - Pre-created test user
- `test_user_2` - Second test user
- `inactive_user` - Inactive test user
- `auth_token` - Authentication token
- `auth_headers` - Authorization headers
- `test_todo` - Pre-created test todo
- `test_todos` - Multiple test todos

## Writing New Tests

### Example Test

```python
import pytest
from fastapi.testclient import TestClient

@pytest.mark.todos
def test_create_todo(client: TestClient, auth_headers: dict):
    """Test creating a new todo."""
    response = client.post(
        "/api/v1/todos/",
        headers=auth_headers,
        json={
            "title": "New Todo",
            "description": "Test description"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New Todo"
```

### Test Markers

Use markers to categorize tests:

```python
@pytest.mark.unit          # Unit test
@pytest.mark.integration   # Integration test
@pytest.mark.auth          # Authentication test
@pytest.mark.todos         # Todos test
@pytest.mark.slow          # Slow test
```

## Continuous Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: pytest tests/ --cov=app --cov-report=xml
      - uses: codecov/codecov-action@v2
```

## Troubleshooting

### Tests Failing

1. **Database errors**: Ensure test database is clean
   ```bash
   # Tests use in-memory SQLite, should auto-clean
   ```

2. **Import errors**: Ensure all dependencies installed
   ```bash
   pip install -r requirements.txt
   ```

3. **Rate limiting**: Tests reset rate limiter automatically
   ```python
   # See conftest.py reset_rate_limiter fixture
   ```

### Coverage Not 80%

Check which files are not covered:

```bash
pytest tests/ --cov=app --cov-report=term-missing
```

Add tests for uncovered lines.

## Best Practices

1. **Use Fixtures**: Leverage existing fixtures for common setup
2. **Test Isolation**: Each test should be independent
3. **Clear Names**: Use descriptive test names
4. **Arrange-Act-Assert**: Follow AAA pattern
5. **Test Edge Cases**: Include boundary conditions
6. **Mock External Services**: Don't call real APIs in tests
7. **Fast Tests**: Keep tests fast (< 1s each)

## Performance

- **Total Tests**: 100+ test cases
- **Execution Time**: ~10-15 seconds
- **Coverage**: 80%+
- **Database**: In-memory SQLite (fast)

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [Coverage.py](https://coverage.readthedocs.io/)

## Contributing

When adding new features:

1. Write tests first (TDD)
2. Ensure tests pass
3. Maintain 80%+ coverage
4. Update this README if needed

## License

Same as main project.
