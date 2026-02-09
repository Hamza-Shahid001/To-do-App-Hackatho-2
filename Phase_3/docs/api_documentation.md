# API Documentation

## Overview

The Phase 3 Chat API provides a conversational interface for managing todo tasks using natural language. The API is built with FastAPI and integrates OpenAI Agents SDK with MCP tools.

## Base URL

```
http://localhost:8001/api
```

## Authentication

All API requests require authentication. Include the user's authentication token in the request headers:

```
Authorization: Bearer <token>
```

## Endpoints

### POST /chat

Process a chat message and return AI-generated response.

**Request Body:**

```json
{
  "user_id": "string",
  "message": "string",
  "conversation_id": "string (optional)"
}
```

**Parameters:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| user_id | string | Yes | Unique identifier for the user |
| message | string | Yes | User's message in natural language |
| conversation_id | string | No | ID to continue existing conversation |

**Response:**

```json
{
  "response": "string",
  "conversation_id": "string",
  "actions_taken": ["string"]
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| response | string | AI-generated response to user's message |
| conversation_id | string | Conversation ID for tracking context |
| actions_taken | array | List of actions performed (e.g., "created_task", "listed_tasks") |

**Example Request:**

```bash
curl -X POST http://localhost:8001/api/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{
    "user_id": "user123",
    "message": "Add a task to buy groceries tomorrow"
  }'
```

**Example Response:**

```json
{
  "response": "I've created a task: 'Buy groceries' with a due date of tomorrow. Is there anything else you'd like to add?",
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
  "actions_taken": ["create_task"]
}
```

**Status Codes:**

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Bad Request (invalid input) |
| 401 | Unauthorized (invalid or missing token) |
| 500 | Internal Server Error |

### GET /

Health check endpoint.

**Response:**

```json
{
  "status": "healthy",
  "service": "Todo Chatbot API",
  "version": "1.0.0",
  "phase": 3
}
```

### GET /health

Simple health check.

**Response:**

```json
{
  "status": "ok"
}
```

## MCP Tools

The chat API uses the following MCP tools internally:

### list_tasks

List all tasks for a user with optional filtering.

**Parameters:**
- `user_id` (string, required)
- `filter` (string, optional): "all", "complete", or "incomplete"

**Returns:**
- `tasks` (array): List of task objects
- `count` (integer): Number of tasks returned

### create_task

Create a new task.

**Parameters:**
- `user_id` (string, required)
- `title` (string, required, max 200 chars)
- `description` (string, optional, max 1000 chars)
- `due_date` (string, optional, ISO 8601 format)

**Returns:**
- `task` (object): Created task object

### get_task

Get a specific task by ID.

**Parameters:**
- `user_id` (string, required)
- `task_id` (integer, required)

**Returns:**
- `task` (object): Task object

### update_task

Update task fields.

**Parameters:**
- `user_id` (string, required)
- `task_id` (integer, required)
- `title` (string, optional)
- `description` (string, optional)
- `due_date` (string, optional)

**Returns:**
- `task` (object): Updated task object

### delete_task

Delete a task.

**Parameters:**
- `user_id` (string, required)
- `task_id` (integer, required)

**Returns:**
- `success` (boolean)
- `message` (string)

### toggle_task_completion

Toggle task completion status.

**Parameters:**
- `user_id` (string, required)
- `task_id` (integer, required)

**Returns:**
- `task` (object): Updated task object
- `new_status` (boolean): New completion status

## Natural Language Examples

### Creating Tasks

```
User: "Add a task to buy groceries"
User: "Create a task: finish the quarterly report by Friday"
User: "Remind me to call the dentist tomorrow"
```

### Viewing Tasks

```
User: "Show me my tasks"
User: "What do I need to do today?"
User: "List all incomplete tasks"
```

### Updating Tasks

```
User: "Change the title of task 3 to 'Review PR #42'"
User: "Update the description of 'Buy groceries'"
User: "Move the deadline for task 5 to next Monday"
```

### Completing Tasks

```
User: "Mark task 2 as complete"
User: "I finished the grocery shopping task"
User: "Complete the 'Submit report' task"
```

### Deleting Tasks

```
User: "Delete task 4"
User: "Remove the 'Call dentist' task"
User: "Get rid of all completed tasks"
```

## Error Responses

### 400 Bad Request

```json
{
  "detail": "Missing required field: message"
}
```

### 401 Unauthorized

```json
{
  "detail": "Invalid or missing authentication token"
}
```

### 404 Not Found

```json
{
  "detail": "Task not found"
}
```

### 500 Internal Server Error

```json
{
  "detail": "Internal server error"
}
```

## Rate Limiting

- **Limit**: 100 requests per user per minute
- **Response Header**: `X-RateLimit-Remaining`
- **Status Code**: 429 Too Many Requests

## Conversation Context

The API maintains conversation context across multiple messages:

1. First message creates a new conversation
2. Subsequent messages with the same `conversation_id` continue the conversation
3. Context includes up to 50 previous messages
4. Conversations are stored for 90 days

## Best Practices

1. **Include conversation_id**: For multi-turn conversations, always include the conversation_id from previous responses
2. **Be specific**: More specific requests lead to better results
3. **Handle errors gracefully**: Check status codes and handle errors appropriately
4. **Use natural language**: Don't worry about exact command syntax
5. **Provide context**: Reference previous messages when relevant

## SDK Examples

### Python

```python
import httpx

async def chat(user_id: str, message: str, conversation_id: str = None):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8001/api/chat",
            json={
                "user_id": user_id,
                "message": message,
                "conversation_id": conversation_id
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        return response.json()

# Usage
result = await chat("user123", "Show me my tasks")
print(result["response"])
```

### JavaScript

```javascript
async function chat(userId, message, conversationId = null) {
  const response = await fetch('http://localhost:8001/api/chat', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({
      user_id: userId,
      message: message,
      conversation_id: conversationId
    })
  });
  return await response.json();
}

// Usage
const result = await chat('user123', 'Show me my tasks');
console.log(result.response);
```

## Webhooks (Future)

Webhook support for real-time notifications is planned for future releases.

## Support

For issues or questions:
- Check the user guide: `docs/user_guide.md`
- Check the developer guide: `docs/developer_guide.md`
- Create an issue in the project repository

## Changelog

### Version 1.0.0 (2026-02-08)
- Initial release
- Chat endpoint with natural language processing
- 6 MCP tools for todo operations
- Conversation context management
- Integration with Phase 2 backend
