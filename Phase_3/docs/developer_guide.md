# Developer Guide: Phase 3 Implementation

## Introduction

This guide provides detailed instructions for developers working on Phase 3 of the Agentic Todo System. Phase 3 implements an AI-powered conversational interface using MCP (Model Context Protocol) and OpenAI Agents SDK.

## Prerequisites

### Required Knowledge
- Python 3.13+ programming
- FastAPI framework
- SQLModel ORM
- PostgreSQL database
- OpenAI API and Agents SDK
- MCP (Model Context Protocol)
- Async/await patterns
- Testing with pytest

### Required Tools
- Python 3.13 or higher
- UV package manager
- Git
- PostgreSQL client
- Code editor (VS Code recommended)
- Postman or similar API testing tool

## Project Setup

### 1. Clone and Navigate
```bash
cd "F:\IT Applications\AI-Driven\To-Do_App\Phase_3"
```

### 2. Create Virtual Environment
```bash
uv venv
# Activate on Windows:
.venv\Scripts\activate
# Activate on Unix/MacOS:
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
uv pip install -r requirements.txt
```

### 4. Configure Environment
```bash
cp .env.example .env
# Edit .env with your actual credentials
```

### 5. Run Database Migrations
```bash
alembic upgrade head
```

### 6. Verify Setup
```bash
python src/main.py
# Should start the server on port 8001
```

## Architecture Overview

### System Components

```
┌─────────────────────────────────────────────┐
│           User Interface Layer              │
│  (Web UI, CLI, or API Client)              │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│          Chat API (FastAPI)                 │
│  - Request validation                       │
│  - Authentication                           │
│  - Response formatting                      │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│       OpenAI Agent (Reasoning Layer)        │
│  - Natural language understanding           │
│  - Intent recognition                       │
│  - Tool selection                           │
│  - Response generation                      │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│         MCP Server (Tool Layer)             │
│  - list_tasks                               │
│  - create_task                              │
│  - get_task                                 │
│  - update_task                              │
│  - delete_task                              │
│  - toggle_task_completion                   │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│      Database Layer (PostgreSQL)            │
│  - Tasks (from Phase 2)                     │
│  - Conversations (Phase 3)                  │
│  - Conversation Messages (Phase 3)          │
└─────────────────────────────────────────────┘
```

### Key Principles

1. **Stateless Tools**: MCP tools maintain no internal state
2. **Deterministic Operations**: Same input always produces same output
3. **Clean Separation**: Clear boundaries between layers
4. **Database-Backed**: All state persisted in PostgreSQL
5. **Async Operations**: Use async/await throughout

## Development Workflow

### Following Spec-Driven Development

1. **Always Start with Specs**
   - Read the relevant spec files before coding
   - Understand requirements fully
   - Identify acceptance criteria

2. **Use AI Agents for Implementation**
   - Use Claude Code for all code generation
   - No manual coding allowed per constitution
   - Document all AI interactions

3. **Test-Driven Development**
   - Write tests first (or alongside implementation)
   - Ensure 90% code coverage
   - Run tests frequently

4. **Document as You Go**
   - Update documentation with changes
   - Create PHRs for significant work
   - Document architectural decisions

## Implementing MCP Tools

### Tool Structure

Each MCP tool should follow this pattern:

```python
from src.mcp_server.base_tool import BaseTool

class MyTool(BaseTool):
    def __init__(self, session: Session):
        super().__init__(
            name="my_tool",
            description="What this tool does"
        )
        self.session = session

    async def execute(self, **kwargs) -> Dict[str, Any]:
        # 1. Validate inputs
        self.validate_input(["required_field"], kwargs)

        # 2. Perform operation
        result = await self._do_work(kwargs)

        # 3. Return result
        return {"result": result}
```

### Tool Implementation Checklist

- [ ] Inherits from BaseTool
- [ ] Validates all inputs
- [ ] Uses async/await
- [ ] Returns consistent format
- [ ] Handles errors gracefully
- [ ] Logs operations
- [ ] Is stateless
- [ ] Is deterministic
- [ ] Has unit tests
- [ ] Has integration tests

## Working with the Database

### Accessing Phase 2 Tables

```python
from sqlmodel import Session, select
from src.database.connection import get_session

# Get a session
with Session(engine) as session:
    # Query tasks from Phase 2
    statement = select(Task).where(Task.user_id == user_id)
    tasks = session.exec(statement).all()
```

### Creating Conversations

```python
from src.conversation.manager import ConversationManager

manager = ConversationManager(session)
conversation = manager.create_conversation(user_id)
manager.add_message(conversation.id, "user", "Show my tasks")
```

## Testing Strategy

### Unit Tests

Test individual components in isolation:

```python
@pytest.mark.asyncio
async def test_list_tasks_tool(test_session, sample_user_id):
    tool = ListTasksTool(test_session)
    result = await tool.execute(user_id=sample_user_id)
    assert "tasks" in result
    assert "count" in result
```

### Integration Tests

Test components working together:

```python
@pytest.mark.asyncio
async def test_full_conversation_flow(test_session):
    # Create conversation
    # Send message
    # Verify tool execution
    # Check database state
    pass
```

### Running Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/test_mcp_tools.py

# With coverage
pytest --cov=src --cov-report=html

# Verbose output
pytest -v

# Stop on first failure
pytest -x
```

## Debugging

### Logging

```python
from loguru import logger

logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
```

### Common Issues

**Issue**: Database connection fails
- Check DATABASE_URL in .env
- Verify Phase 2 database is running
- Check network connectivity

**Issue**: OpenAI API errors
- Verify OPENAI_API_KEY is set
- Check API quota and limits
- Review request format

**Issue**: MCP tool errors
- Check tool input validation
- Verify database schema matches
- Review error logs

## Code Style and Standards

### Python Style
- Follow PEP 8
- Use type hints
- Write docstrings
- Keep functions focused
- Use meaningful names

### Formatting
```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Type checking
mypy src/
```

## Database Migrations

### Creating Migrations

```bash
# Auto-generate migration
alembic revision --autogenerate -m "Add conversation tables"

# Review generated migration in migrations/versions/

# Apply migration
alembic upgrade head
```

### Rolling Back

```bash
# Rollback one migration
alembic downgrade -1

# Rollback to specific revision
alembic downgrade <revision_id>
```

## API Development

### Adding New Endpoints

1. Create route in `src/api/`
2. Define request/response models
3. Implement handler logic
4. Add authentication
5. Write tests
6. Update documentation

### Testing API Endpoints

```python
def test_chat_endpoint(test_client):
    response = test_client.post(
        "/api/chat",
        json={"user_id": "test", "message": "Hello"}
    )
    assert response.status_code == 200
```

## Performance Optimization

### Database Queries
- Use indexes on frequently queried fields
- Limit result sets appropriately
- Use connection pooling
- Avoid N+1 queries

### API Response Times
- Cache frequently accessed data
- Use async operations
- Optimize tool execution
- Monitor response times

## Security Considerations

### Input Validation
- Validate all user inputs
- Sanitize data before database operations
- Use parameterized queries
- Limit input sizes

### Authentication
- Verify user identity on all requests
- Use secure token handling
- Implement rate limiting
- Log security events

## Deployment

### Pre-Deployment Checklist
- [ ] All tests passing
- [ ] Code coverage ≥ 90%
- [ ] Security audit completed
- [ ] Documentation updated
- [ ] Environment variables configured
- [ ] Database migrations ready
- [ ] Monitoring configured

### Deployment Steps

1. **Prepare Environment**
   ```bash
   # Set production environment variables
   export ENVIRONMENT=production
   export DEBUG=False
   ```

2. **Run Migrations**
   ```bash
   alembic upgrade head
   ```

3. **Start Application**
   ```bash
   uvicorn src.main:app --host 0.0.0.0 --port 8001 --workers 4
   ```

4. **Verify Deployment**
   ```bash
   curl http://localhost:8001/health
   ```

## Troubleshooting Guide

### Development Issues

**Problem**: Import errors
- Solution: Check PYTHONPATH, verify package structure

**Problem**: Tests failing
- Solution: Check test database, verify fixtures

**Problem**: Slow performance
- Solution: Profile code, optimize queries, add indexes

### Production Issues

**Problem**: High error rate
- Solution: Check logs, verify database connectivity

**Problem**: Slow responses
- Solution: Monitor database, check OpenAI API latency

**Problem**: Memory issues
- Solution: Check for memory leaks, optimize caching

## Best Practices

1. **Always write tests first**
2. **Keep functions small and focused**
3. **Use type hints everywhere**
4. **Log important operations**
5. **Handle errors gracefully**
6. **Document complex logic**
7. **Review code before committing**
8. **Follow the constitution**

## Resources

- **OpenAI Agents SDK**: [Documentation link]
- **MCP SDK**: [Documentation link]
- **FastAPI**: https://fastapi.tiangolo.com/
- **SQLModel**: https://sqlmodel.tiangolo.com/
- **pytest**: https://docs.pytest.org/

## Getting Help

- Review specification documents
- Check existing code examples
- Consult API documentation
- Ask in team channels
- Create issues for bugs

---

Remember: This project follows strict spec-driven development. All code must be generated by AI agents and trace back to specifications. Happy coding!
