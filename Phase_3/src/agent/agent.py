"""
OpenAI Agent Implementation

Handles natural language understanding and tool orchestration using OpenAI SDK.
"""

from typing import Dict, Any, List, Optional
from loguru import logger
from openai import AsyncOpenAI
import json

from src.agent.prompts import SYSTEM_PROMPT
from src.config import settings


class TodoAgent:
    """AI agent for natural language todo management using OpenAI"""

    def __init__(self, mcp_server):
        """
        Initialize the todo agent

        Args:
            mcp_server: MCP server instance with registered tools
        """
        self.system_prompt = SYSTEM_PROMPT
        self.mcp_server = mcp_server
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

        # Define tools in OpenAI format
        self.tools = self._create_tool_definitions()

        logger.info(f"TodoAgent initialized with model {self.model}")

    def _create_tool_definitions(self) -> List[Dict[str, Any]]:
        """
        Create OpenAI tool definitions for all MCP tools

        Returns:
            List of tool definitions in OpenAI format
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "List all tasks for a user with optional filtering by completion status",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "integer",
                                "description": "The user's ID"
                            },
                            "filter": {
                                "type": "string",
                                "enum": ["all", "complete", "incomplete"],
                                "description": "Filter tasks by completion status",
                                "default": "all"
                            }
                        },
                        "required": ["user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "create_task",
                    "description": "Create a new task for a user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "integer",
                                "description": "The user's ID"
                            },
                            "title": {
                                "type": "string",
                                "description": "The task title (required, max 200 characters)"
                            },
                            "description": {
                                "type": "string",
                                "description": "Optional task description (max 1000 characters)"
                            },
                            "due_date": {
                                "type": "string",
                                "description": "Optional due date in ISO 8601 format (YYYY-MM-DD)"
                            }
                        },
                        "required": ["user_id", "title"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_task",
                    "description": "Get details of a specific task by ID",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "integer",
                                "description": "The user's ID"
                            },
                            "task_id": {
                                "type": "integer",
                                "description": "The task ID to retrieve"
                            }
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_task",
                    "description": "Update fields of an existing task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "integer",
                                "description": "The user's ID"
                            },
                            "task_id": {
                                "type": "integer",
                                "description": "The task ID to update"
                            },
                            "title": {
                                "type": "string",
                                "description": "New task title"
                            },
                            "description": {
                                "type": "string",
                                "description": "New task description"
                            },
                            "due_date": {
                                "type": "string",
                                "description": "New due date in ISO 8601 format"
                            }
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_task",
                    "description": "Delete a task by ID",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "integer",
                                "description": "The user's ID"
                            },
                            "task_id": {
                                "type": "integer",
                                "description": "The task ID to delete"
                            }
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "toggle_task_completion",
                    "description": "Toggle the completion status of a task (complete <-> incomplete)",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "integer",
                                "description": "The user's ID"
                            },
                            "task_id": {
                                "type": "integer",
                                "description": "The task ID to toggle"
                            }
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            }
        ]

    async def process_message(
        self,
        user_id: int,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
    ) -> Dict[str, Any]:
        """
        Process user message using OpenAI agent

        Args:
            user_id: User identifier
            message: User's message
            conversation_history: Previous conversation messages

        Returns:
            Dict containing response and actions taken
        """
        logger.info(f"Processing message from user {user_id}: {message}")

        try:
            # Build messages for OpenAI
            messages = [{"role": "system", "content": self.system_prompt}]

            # Add conversation history if available
            if conversation_history:
                for msg in conversation_history[-10:]:  # Last 10 messages for context
                    messages.append({
                        "role": msg.get("role", "user"),
                        "content": msg.get("content", "")
                    })

            # Add current user message
            messages.append({"role": "user", "content": message})

            # Call OpenAI with tools
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.tools,
                tool_choice="auto",
                temperature=settings.OPENAI_TEMPERATURE,
                max_tokens=settings.OPENAI_MAX_TOKENS,
            )

            assistant_message = response.choices[0].message
            actions_taken = []
            tool_results = []

            # Handle tool calls if any
            if assistant_message.tool_calls:
                logger.info(f"Agent requested {len(assistant_message.tool_calls)} tool calls")

                for tool_call in assistant_message.tool_calls:
                    tool_name = tool_call.function.name
                    tool_args = json.loads(tool_call.function.arguments)

                    logger.info(f"Calling tool: {tool_name} with args: {tool_args}")

                    try:
                        # Execute MCP tool
                        result = await self.mcp_server.execute_tool(tool_name, **tool_args)
                        actions_taken.append(tool_name)
                        tool_results.append({
                            "tool": tool_name,
                            "result": result
                        })

                        # Add tool result to messages for final response
                        messages.append({
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [tool_call.model_dump()]
                        })
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(result)
                        })

                    except Exception as e:
                        logger.error(f"Tool execution failed: {e}")
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps({"error": str(e)})
                        })

                # Get final response after tool execution
                final_response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=settings.OPENAI_TEMPERATURE,
                    max_tokens=settings.OPENAI_MAX_TOKENS,
                )

                response_text = final_response.choices[0].message.content
            else:
                # No tool calls, use direct response
                response_text = assistant_message.content

            return {
                "response": response_text,
                "actions_taken": actions_taken,
                "tool_results": tool_results,
            }

        except Exception as e:
            logger.error(f"Error processing message with OpenAI: {e}")
            return {
                "response": f"I encountered an error processing your request: {str(e)}",
                "actions_taken": [],
                "tool_results": [],
            }

    def format_task_list(self, tasks: List[Dict[str, Any]]) -> str:
        """
        Format task list for display

        Args:
            tasks: List of task dictionaries

        Returns:
            Formatted string representation of tasks
        """
        if not tasks:
            return "You don't have any tasks yet."

        formatted = "Here are your tasks:\n"
        for i, task in enumerate(tasks, 1):
            status = "✓" if task.get("completed") else "○"
            title = task.get("title", "Untitled")
            formatted += f"{i}. {status} {title}\n"

        return formatted.strip()
