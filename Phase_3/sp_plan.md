# Phase 3: AI Todo Chatbot (MCP-Based) - Implementation Plan

## Input
Phase 3 specification from `Phase_3/sp_specify.md`

## Objective
Build a natural language interface for the todo system using OpenAI Agents SDK and MCP (Model Context Protocol) server, enabling users to manage tasks through conversational AI while maintaining stateless, deterministic operations.

---

## 1. Scope and Dependencies

### In Scope
- MCP server implementation with 6 stateless tools for todo operations
- OpenAI Agents SDK integration for natural language understanding
- Conversation context persistence in database
- Integration with existing Phase 2 backend and database
- Natural language support for all 5 core todo operations
- Multi-turn conversation handling with context awareness

### Out of Scope
- Voice interface (text-only in Phase 3)
- Advanced task features (tags, priorities, categories)
- Task sharing or collaboration
- Mobile app interface
- External calendar integration
- Task reminders/notifications
- File attachments
- Analytics or reporting

### External Dependencies
- **OpenAI Agents SDK**: For AI reasoning and natural language processing
- **Official MCP SDK**: For implementing stateless tool server
- **Phase 2 Infrastructure**: Existing FastAPI backend, SQLModel ORM, Neon PostgreSQL database
- **Authentication System**: From Phase 2 (Better Auth)

### Internal Dependencies
- Phase 2 must be complete and operational
- Database schema from Phase 2 must be stable
- Task model and API endpoints from Phase 2 must be accessible

---

## 2. Key Decisions and Rationale

### Decision 1: MCP Architecture Pattern
**Options Considered**:
1. Direct database access from AI agent
2. REST API calls from AI agent
3. MCP server with stateless tools (chosen)

**Trade-offs**:
- Option 1: Fast but violates separation of concerns, hard to test
- Option 2: Standard but adds HTTP overhead, less efficient
- Option 3: Clean separation, testable, follows MCP best practices

**Rationale**: MCP provides a clean abstraction layer between AI reasoning and data operations. Tools are stateless, deterministic, and easily testable. This aligns with the constitution's requirement for clean architecture and deterministic behavior.

**ADR Candidate**: Yes - significant architectural decision affecting system design

### Decision 2: Conversation State Management
**Options Considered**:
1. In-memory session storage
2. Database-backed conversation history (chosen)
3. Stateless (no conversation memory)

**Trade-offs**:
- Option 1: Fast but not persistent, lost on restart
- Option 2: Persistent, scalable, but adds database complexity
- Option 3: Simple but poor user experience for multi-turn conversations

**Rationale**: Database-backed storage ensures conversation continuity across sessions and server restarts. Aligns with Phase 2's persistent storage approach and enables better user experience.

**ADR Candidate**: Yes - affects user experience and system architecture

### Decision 3: AI Framework Selection
**Options Considered**:
1. OpenAI Agents SDK (chosen)
2. LangChain
3. Custom implementation

**Trade-offs**:
- Option 1: Official, well-supported, optimized for tool use
- Option 2: More flexible but heavier, more complex
- Option 3: Full control but high development cost

**Rationale**: OpenAI Agents SDK is specifically designed for agentic workflows with tool calling. It's lightweight, well-documented, and aligns with the spec requirement.

**ADR Candidate**: Yes - core technology choice

### Decision 4: Tool Granularity
**Options Considered**:
1. Single "manage_task" tool with operation parameter
2. Six separate tools for each operation (chosen)
3. Hybrid approach with grouped operations

**Trade-offs**:
- Option 1: Simpler but less clear intent, harder for AI to reason
- Option 2: Clear intent, easier for AI, more maintainable
- Option 3: Balanced but adds complexity

**Rationale**: Separate tools provide clear intent for each operation, making it easier for the AI agent to select the right tool and for developers to maintain and test each operation independently.

**ADR Candidate**: No - implementation detail

---

## 3. Interfaces and API Contracts

### 3.1 MCP Tool Interfaces

#### Tool: list_tasks
```python
Input:
  - user_id: str (required)
  - filter: str (optional, values: "all" | "complete" | "incomplete", default: "all")

Output:
  - tasks: List[Task]
  - count: int

Errors:
  - 401: Unauthorized (invalid user_id)
  - 500: Database error
```

#### Tool: create_task
```python
Input:
  - user_id: str (required)
  - title: str (required, max 200 chars)
  - description: str (optional, max 1000 chars)
  - due_date: str (optional, ISO 8601 format)

Output:
  - task: Task (created task object)

Errors:
  - 400: Invalid input (missing title, invalid date format)
  - 401: Unauthorized
  - 500: Database error
```

#### Tool: get_task
```python
Input:
  - user_id: str (required)
  - task_id: int (required)

Output:
  - task: Task

Errors:
  - 404: Task not found
  - 401: Unauthorized (task belongs to different user)
  - 500: Database error
```

#### Tool: update_task
```python
Input:
  - user_id: str (required)
  - task_id: int (required)
  - title: str (optional)
  - description: str (optional)
  - due_date: str (optional)

Output:
  - task: Task (updated task object)

Errors:
  - 404: Task not found
  - 401: Unauthorized
  - 400: Invalid input
  - 500: Database error
```

#### Tool: delete_task
```python
Input:
  - user_id: str (required)
  - task_id: int (required)

Output:
  - success: bool
  - message: str

Errors:
  - 404: Task not found
  - 401: Unauthorized
  - 500: Database error
```

#### Tool: toggle_task_completion
```python
Input:
  - user_id: str (required)
  - task_id: int (required)

Output:
  - task: Task (with updated completion status)
  - new_status: bool

Errors:
  - 404: Task not found
  - 401: Unauthorized
  - 500: Database error
```

### 3.2 Conversation API Interface

```python
POST /api/chat
Input:
  - user_id: str (required)
  - message: str (required)
  - conversation_id: str (optional, for continuing conversations)

Output:
  - response: str (AI-generated response)
  - conversation_id: str (for tracking conversation)
  - actions_taken: List[str] (summary of MCP tool calls)

Errors:
  - 400: Invalid input
  - 401: Unauthorized
  - 500: Server error
```

### 3.3 Error Taxonomy

| Status Code | Category | Description | User Message |
|-------------|----------|-------------|--------------|
| 400 | Validation | Invalid input format | "I couldn't understand that. Please check your input." |
| 401 | Authorization | User not authenticated | "Please log in to manage your tasks." |
| 404 | Not Found | Task doesn't exist | "I couldn't find that task." |
| 500 | Server Error | Database or system error | "Something went wrong. Please try again." |

---

## 4. Non-Functional Requirements and Budgets

### 4.1 Performance
- **Latency**:
  - p95 response time: < 3 seconds for simple queries
  - p95 response time: < 5 seconds for complex operations
  - MCP tool execution: < 500ms per tool call
- **Throughput**: Support 100 concurrent conversations
- **Resource Caps**:
  - Max 10 MCP tool calls per conversation turn
  - Max conversation history: 50 messages per conversation

### 4.2 Reliability
- **SLO**: 99% uptime for MCP server
- **Error Budget**: 1% of requests can fail
- **Degradation Strategy**:
  - If OpenAI API unavailable, return helpful error message
  - If database unavailable, queue operations for retry
- **Data Consistency**: All MCP tools use database transactions

### 4.3 Security
- **Authentication**: Verify user_id in all MCP tool calls
- **Authorization**: Users can only access their own tasks
- **Input Sanitization**: Validate and sanitize all user inputs
- **SQL Injection Prevention**: Use parameterized queries via SQLModel
- **Secrets Management**: Store API keys in environment variables
- **Audit Logging**: Log all task modifications with user_id and timestamp

### 4.4 Cost
- **OpenAI API**: Estimated $0.01-0.05 per conversation
- **Database**: Included in Phase 2 Neon PostgreSQL plan
- **Compute**: Minimal additional cost for MCP server

---

## 5. Data Management and Migration

### 5.1 Source of Truth
- **Tasks**: Existing `tasks` table in PostgreSQL (from Phase 2)
- **Conversations**: New `conversations` table (to be created)
- **Conversation Messages**: New `conversation_messages` table (to be created)

### 5.2 Schema Evolution

#### New Table: conversations
```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

#### New Table: conversation_messages
```sql
CREATE TABLE conversation_messages (
    id SERIAL PRIMARY KEY,
    conversation_id UUID NOT NULL,
    role VARCHAR(50) NOT NULL, -- 'user' or 'assistant'
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);
```

### 5.3 Migration Strategy
- Create new tables without modifying existing Phase 2 schema
- Use Alembic for database migrations
- Rollback plan: Drop new tables if needed (no impact on Phase 2)

### 5.4 Data Retention
- Conversations: Retain for 90 days
- Conversation messages: Retain for 90 days
- Tasks: Retain indefinitely (managed by Phase 2)

---

## 6. Operational Readiness

### 6.1 Observability
- **Logs**:
  - MCP tool calls with input/output
  - AI agent decisions and tool selections
  - Errors and exceptions with stack traces
  - User interactions (sanitized)
- **Metrics**:
  - Request count per endpoint
  - Response time per MCP tool
  - Error rate by error type
  - Conversation length distribution
  - OpenAI API usage and cost
- **Traces**: Distributed tracing for conversation flow through AI agent and MCP tools

### 6.2 Alerting
- **Critical Alerts**:
  - MCP server down (page on-call)
  - Database connection failures (page on-call)
  - Error rate > 5% (page on-call)
- **Warning Alerts**:
  - Response time > 5 seconds (notify team)
  - OpenAI API rate limit approaching (notify team)
  - Database connection pool exhaustion (notify team)

### 6.3 Runbooks
- **MCP Server Restart**: Steps to safely restart server
- **Database Connection Issues**: Troubleshooting guide
- **OpenAI API Failures**: Fallback procedures
- **Conversation Context Corruption**: Recovery steps

### 6.4 Deployment Strategy
- **Blue-Green Deployment**: Deploy new version alongside old, switch traffic
- **Rollback**: Keep previous version running for quick rollback
- **Feature Flags**: Enable/disable MCP tools independently
- **Backward Compatibility**: Ensure Phase 2 continues working during Phase 3 deployment

---

## 7. Risk Analysis and Mitigation

### Risk 1: Natural Language Ambiguity
- **Impact**: High (poor user experience)
- **Probability**: Medium
- **Blast Radius**: Individual conversations
- **Mitigation**:
  - Implement clarifying questions in AI agent
  - Provide examples in system prompts
  - Log ambiguous queries for improvement
- **Kill Switch**: Fallback to structured command mode

### Risk 2: OpenAI API Rate Limits
- **Impact**: Medium (service degradation)
- **Probability**: Low
- **Blast Radius**: All users during peak times
- **Mitigation**:
  - Implement request queuing
  - Monitor API usage
  - Set up alerts for approaching limits
- **Kill Switch**: Graceful degradation with error message

### Risk 3: MCP Tool Failures
- **Impact**: High (broken functionality)
- **Probability**: Low
- **Blast Radius**: Specific operations
- **Mitigation**:
  - Comprehensive unit tests for each tool
  - Database transaction rollback on errors
  - Detailed error logging
- **Kill Switch**: Disable specific tools via feature flags

---

## 8. Evaluation and Validation

### 8.1 Definition of Done
- [ ] All 6 MCP tools implemented and tested
- [ ] OpenAI Agents SDK integrated successfully
- [ ] Conversation context persists across sessions
- [ ] All 5 core todo operations work via natural language
- [ ] Integration with Phase 2 database verified
- [ ] Unit tests: 90% code coverage
- [ ] Integration tests: All conversation flows tested
- [ ] Security audit: No vulnerabilities found
- [ ] Performance tests: Meet latency requirements
- [ ] Documentation: Complete and accurate

### 8.2 Output Validation
- **Format Validation**: All MCP tool outputs match defined schemas
- **Requirements Validation**: All functional requirements from spec met
- **Safety Validation**: No SQL injection, XSS, or other vulnerabilities

### 8.3 Test Strategy
- **Unit Tests**: Each MCP tool tested independently
- **Integration Tests**: AI agent + MCP tools + database
- **End-to-End Tests**: Full conversation flows
- **Performance Tests**: Load testing with concurrent users
- **Security Tests**: Penetration testing and vulnerability scanning

---

## 9. Implementation Phases and Timeline

### Phase 1: Foundation (Week 1)
**Goal**: Set up project structure and MCP server basics

#### Day 1-2: Project Setup
- [ ] Initialize Python project structure for Phase 3
- [ ] Install dependencies (OpenAI SDK, MCP SDK, SQLModel)
- [ ] Set up development environment
- [ ] Configure connection to Phase 2 database
- [ ] Create basic MCP server skeleton

#### Day 3-4: Database Schema
- [ ] Design conversation and message tables
- [ ] Create Alembic migration scripts
- [ ] Run migrations on development database
- [ ] Create SQLModel models for new tables
- [ ] Test database connectivity

#### Day 5: MCP Server Foundation
- [ ] Implement MCP server initialization
- [ ] Set up tool registration system
- [ ] Create base tool class with common functionality
- [ ] Implement error handling framework
- [ ] Write initial tests

### Phase 2: MCP Tools Implementation (Week 2)
**Goal**: Implement all 6 stateless MCP tools

#### Day 6-7: Read Operations
- [ ] Implement `list_tasks` tool
  - Query database for user's tasks
  - Apply filtering (all/complete/incomplete)
  - Return formatted task list
- [ ] Implement `get_task` tool
  - Query specific task by ID
  - Verify user ownership
  - Return task details
- [ ] Write unit tests for read operations
- [ ] Test with Phase 2 database

#### Day 8-9: Write Operations
- [ ] Implement `create_task` tool
  - Validate input parameters
  - Insert task into database
  - Return created task
- [ ] Implement `update_task` tool
  - Validate task exists and user owns it
  - Update specified fields
  - Return updated task
- [ ] Implement `delete_task` tool
  - Verify task exists and user owns it
  - Delete from database
  - Return success confirmation
- [ ] Write unit tests for write operations

#### Day 10: Toggle Operation and Testing
- [ ] Implement `toggle_task_completion` tool
  - Get current completion status
  - Toggle status
  - Update database
  - Return updated task
- [ ] Write comprehensive unit tests for all tools
- [ ] Integration tests with database
- [ ] Performance testing for tool execution time

### Phase 3: AI Agent Integration (Week 3)
**Goal**: Integrate OpenAI Agents SDK and implement conversation logic

#### Day 11-12: OpenAI Agents Setup
- [ ] Initialize OpenAI Agents SDK
- [ ] Configure API credentials
- [ ] Define agent system prompts
- [ ] Register MCP tools with agent
- [ ] Test basic agent-tool interaction

#### Day 13-14: Natural Language Processing
- [ ] Implement intent recognition for todo operations
- [ ] Create prompt templates for each operation type
- [ ] Handle ambiguous requests with clarifying questions
- [ ] Implement response formatting
- [ ] Test with various natural language inputs

#### Day 15-16: Conversation Management
- [ ] Implement conversation context storage
- [ ] Create conversation retrieval logic
- [ ] Build multi-turn conversation handling
- [ ] Implement context-aware responses
- [ ] Test conversation continuity

### Phase 4: Integration and API (Week 4)
**Goal**: Create chat API and integrate all components

#### Day 17-18: Chat API Development
- [ ] Create FastAPI endpoint for chat
- [ ] Implement request/response handling
- [ ] Integrate AI agent with API
- [ ] Add authentication middleware
- [ ] Test API endpoints

#### Day 19-20: End-to-End Integration
- [ ] Full integration testing with Phase 2
- [ ] Test all conversation flows
- [ ] Verify data consistency across interfaces
- [ ] Performance optimization
- [ ] Security testing

#### Day 21: Documentation and Review
- [ ] Write API documentation
- [ ] Create user guide for chatbot
- [ ] Document MCP tool interfaces
- [ ] Code review and refactoring
- [ ] Prepare deployment plan

### Phase 5: Testing and Deployment (Week 5)
**Goal**: Comprehensive testing and production deployment

#### Day 22-23: Testing
- [ ] Run full test suite
- [ ] Load testing with concurrent users
- [ ] Security audit and penetration testing
- [ ] Fix any discovered issues
- [ ] Verify all acceptance criteria

#### Day 24-25: Deployment Preparation
- [ ] Set up production environment
- [ ] Configure environment variables
- [ ] Run database migrations on production
- [ ] Set up monitoring and alerting
- [ ] Create deployment runbook

#### Day 26: Production Deployment
- [ ] Deploy MCP server to production
- [ ] Deploy chat API
- [ ] Verify integration with Phase 2
- [ ] Monitor for issues
- [ ] Conduct smoke tests

#### Day 27-28: Post-Deployment
- [ ] Monitor system performance
- [ ] Gather user feedback
- [ ] Fix any production issues
- [ ] Optimize based on real usage
- [ ] Final documentation updates

---

## 10. Resources Required

### Development Team
- **Backend Developer**: Python, FastAPI, SQLModel, MCP SDK
- **AI/ML Engineer**: OpenAI Agents SDK, prompt engineering
- **Database Administrator**: PostgreSQL, schema design, migrations
- **QA Engineer**: Testing, automation, security

### Infrastructure
- Existing Phase 2 infrastructure (database, backend)
- OpenAI API access and credits
- Development and staging environments
- Monitoring and logging tools

### Tools and Services
- OpenAI Agents SDK
- Official MCP SDK
- Alembic for migrations
- pytest for testing
- Docker for containerization (optional)

---

## 11. Success Criteria

Phase 3 is considered complete when:

- [ ] All 6 MCP tools implemented and passing tests
- [ ] OpenAI Agents SDK integrated and functional
- [ ] All 5 core todo operations work via natural language
- [ ] Conversation context persists across sessions
- [ ] Multi-turn conversations work correctly
- [ ] Integration with Phase 2 is seamless
- [ ] Performance meets requirements (< 3s for simple queries)
- [ ] Security audit passes with no critical issues
- [ ] 90% code coverage with unit tests
- [ ] All integration tests passing
- [ ] Documentation complete and accurate
- [ ] Deployed to production successfully

---

## 12. Architectural Decision Records (ADRs)

The following architectural decisions should be documented as ADRs:

1. **ADR-001: MCP Architecture for AI-Data Separation**
   - Decision to use MCP server with stateless tools
   - Rationale and alternatives considered
   - Impact on system design

2. **ADR-002: Database-Backed Conversation State**
   - Decision to persist conversation history in PostgreSQL
   - Trade-offs and alternatives
   - Schema design choices

3. **ADR-003: OpenAI Agents SDK Selection**
   - Choice of AI framework
   - Comparison with alternatives
   - Integration approach

---

## 13. Next Steps

Upon completion of Phase 3:
1. Conduct user acceptance testing
2. Gather feedback on conversational interface
3. Monitor system performance and costs
4. Plan potential enhancements (voice interface, advanced features)
5. Consider additional AI capabilities (task suggestions, smart scheduling)

---

## Appendix: Example Conversation Flows

### Example 1: Create and Complete Task
```
User: "Add a task to review the quarterly report by Friday"
Bot: "I've created a task: 'Review the quarterly report' with a due date of Friday, February 14th. Is there anything else you'd like to add?"
User: "No, that's good"
Bot: "Great! You now have 4 tasks on your list."
User: "Actually, I just finished that report. Mark it as complete."
Bot: "Done! I've marked 'Review the quarterly report' as complete. Well done!"
```

### Example 2: List and Update Tasks
```
User: "What do I need to do today?"
Bot: "You have 3 tasks due today:
1. Call the dentist
2. Submit expense report
3. Review pull request #42
Would you like details on any of these?"
User: "Change the second one to 'Submit Q1 expense report'"
Bot: "Updated! The task is now 'Submit Q1 expense report'. Anything else?"
```

### Example 3: Ambiguous Request
```
User: "Delete that task"
Bot: "I'm not sure which task you'd like to delete. Could you tell me the task name or number?"
User: "The dentist one"
Bot: "I've deleted the task 'Call the dentist'. You now have 2 tasks remaining."
```
