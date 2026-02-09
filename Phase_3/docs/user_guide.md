# User Guide: AI Todo Chatbot

## Introduction

Welcome to the AI Todo Chatbot! This conversational interface allows you to manage your todo tasks using natural language, making task management as simple as having a conversation.

## Getting Started

### Accessing the Chatbot

The chatbot is available through the chat API endpoint. You can interact with it using:
- Web interface (if available)
- API calls
- Command-line interface (if available)

### Authentication

Before using the chatbot, you need to be authenticated. Use your existing Phase 2 credentials to log in.

## Basic Operations

### Creating Tasks

You can create tasks using natural language:

**Examples:**
- "Add a task to buy groceries"
- "Create a task: finish the quarterly report by Friday"
- "Remind me to call the dentist tomorrow"
- "I need to submit the expense report"

**What you can specify:**
- Task title (required)
- Description (optional)
- Due date (optional)

### Viewing Tasks

Ask the chatbot to show your tasks:

**Examples:**
- "Show me my tasks"
- "What do I need to do today?"
- "List all my tasks"
- "What's on my todo list?"
- "Show me incomplete tasks"
- "What tasks are completed?"

### Updating Tasks

Modify existing tasks by describing what you want to change:

**Examples:**
- "Change the title of task 3 to 'Review PR #42'"
- "Update the description of 'Buy groceries' to include milk and bread"
- "Move the deadline for task 5 to next Monday"
- "Rename the dentist task to 'Call dentist for checkup'"

### Completing Tasks

Mark tasks as complete when you finish them:

**Examples:**
- "Mark task 2 as complete"
- "I finished the grocery shopping task"
- "Complete the 'Submit report' task"
- "Mark the first task as done"

You can also mark tasks as incomplete:
- "Unmark task 3 as complete"
- "Set task 5 back to incomplete"

### Deleting Tasks

Remove tasks you no longer need:

**Examples:**
- "Delete task 4"
- "Remove the 'Call dentist' task"
- "Get rid of the grocery shopping task"
- "Delete all completed tasks"

## Advanced Features

### Multi-Turn Conversations

The chatbot remembers your conversation context:

```
You: "Show me my tasks"
Bot: "You have 3 tasks: 1. Buy groceries, 2. Call dentist, 3. Submit report"
You: "Mark the first one as complete"
Bot: "Done! I've marked 'Buy groceries' as complete."
```

### Clarifying Questions

If your request is ambiguous, the chatbot will ask for clarification:

```
You: "Delete that task"
Bot: "Which task would you like to delete? Please provide the task name or number."
You: "The dentist one"
Bot: "I've deleted 'Call dentist'."
```

## Tips for Best Results

1. **Be specific**: Include task numbers or names when referring to specific tasks
2. **Use natural language**: Don't worry about exact commands - just describe what you want
3. **Provide context**: Mention due dates, descriptions, or other details when creating tasks
4. **Ask for help**: If you're unsure, just ask "What can you do?" or "Help me with tasks"

## Common Phrases

### Creating
- "Add a task..."
- "Create a new task..."
- "I need to..."
- "Remind me to..."

### Viewing
- "Show me..."
- "List..."
- "What are my..."
- "Display..."

### Updating
- "Change..."
- "Update..."
- "Modify..."
- "Edit..."

### Completing
- "Mark as complete..."
- "I finished..."
- "Done with..."
- "Complete..."

### Deleting
- "Delete..."
- "Remove..."
- "Get rid of..."
- "Clear..."

## Troubleshooting

### "I couldn't find that task"
- Make sure you're using the correct task name or number
- Try listing your tasks first to see what's available

### "I couldn't understand that"
- Try rephrasing your request
- Be more specific about what you want to do
- Use simpler language

### "Please log in to manage your tasks"
- Your session may have expired
- Log in again using your credentials

## Privacy and Security

- All your tasks are private and only accessible to you
- Conversations are stored securely
- Your data is never shared with third parties

## Getting Help

If you need assistance:
- Ask the chatbot: "What can you help me with?"
- Refer to the API documentation for technical details
- Contact support if you encounter issues

## Examples of Complete Workflows

### Morning Planning
```
You: "What do I need to do today?"
Bot: "You have 2 tasks due today: 1. Team meeting at 10am, 2. Submit timesheet"
You: "Add a task to review the project proposal"
Bot: "Created task: 'Review the project proposal'"
```

### Task Completion
```
You: "Show my incomplete tasks"
Bot: "You have 3 incomplete tasks: [lists tasks]"
You: "I finished the first two"
Bot: "Great! I've marked both tasks as complete."
```

### Task Management
```
You: "Create a task to prepare presentation for Friday"
Bot: "Created: 'Prepare presentation' due Friday"
You: "Actually, change that to Thursday"
Bot: "Updated the due date to Thursday"
You: "Add a note: include Q4 results"
Bot: "Updated the description"
```

---

Enjoy using the AI Todo Chatbot! Let the conversation flow naturally, and the chatbot will help you stay organized.
