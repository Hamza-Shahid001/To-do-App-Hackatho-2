import json
import os
from datetime import datetime
from typing import List, Dict, Optional


class Task:
    """Represents a single to-do task."""

    # Class variable to keep track of the next available ID
    _next_id = 1

    def __init__(self, title: str, description: str = "", completed: bool = False, created_at: str = None, task_id: int = None):
        if task_id is not None:
            # Ensure task_id is an integer
            task_id = int(task_id)
            self.id = task_id
            # Update the next_id if the provided ID is larger
            if task_id >= Task._next_id:
                Task._next_id = task_id + 1
        else:
            self.id = Task._next_id
            Task._next_id += 1
        self.title = title
        self.description = description
        self.completed = completed
        self.created_at = created_at or datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert the task to a dictionary for JSON serialization."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "completed": self.completed,
            "created_at": self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Task':
        """Create a Task instance from a dictionary."""
        # Ensure the ID is converted to integer
        task_id = int(data["id"]) if not isinstance(data["id"], int) else data["id"]
        task = cls(
            title=data["title"],
            description=data["description"],
            completed=data["completed"],
            created_at=data["created_at"],
            task_id=task_id
        )
        return task


class TodoApp:
    """Main to-do application class."""

    def __init__(self, data_file: str = None):
        # Use a consistent location for the data file in the project root
        import sys
        from pathlib import Path
        project_root = Path(__file__).parent.parent.parent.parent.resolve()  # Go up 4 levels to project root
        self.data_file = data_file or os.path.join(str(project_root), "todo_data.json")
        # Reset the next_id counter to 1
        Task._next_id = 1
        self.tasks: List[Task] = []
        self.load_tasks()

    def add_task(self, title: str, description: str = "") -> Task:
        """Add a new task to the list."""
        task = Task(title=title, description=description)
        self.tasks.append(task)
        self.save_tasks()
        return task
    
    def list_tasks(self) -> List[Task]:
        """Return the list of all tasks."""
        return self.tasks
    
    def get_task(self, task_id: int) -> Optional[Task]:
        """Get a specific task by ID."""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def update_task(self, task_id: int, title: str = None, description: str = None, completed: bool = None) -> bool:
        """Update an existing task."""
        task = self.get_task(task_id)
        if task:
            if title is not None:
                task.title = title
            if description is not None:
                task.description = description
            if completed is not None:
                task.completed = completed
            self.save_tasks()
            return True
        return False

    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID."""
        for i, task in enumerate(self.tasks):
            if task.id == task_id:
                del self.tasks[i]
                self.save_tasks()
                return True
        return False

    def toggle_task_completion(self, task_id: int) -> bool:
        """Toggle the completion status of a task."""
        task = self.get_task(task_id)
        if task:
            task.completed = not task.completed
            self.save_tasks()
            return True
        return False
    
    def save_tasks(self):
        """Save tasks to the data file."""
        try:
            # Create a simple backup of existing file before overwriting (overwrites previous backup)
            if os.path.exists(self.data_file):
                simple_backup_path = self.data_file + '.backup'
                import shutil
                shutil.copy2(self.data_file, simple_backup_path)

            with open(self.data_file, 'w') as f:
                json.dump([task.to_dict() for task in self.tasks], f, indent=2)
        except (IOError, OSError) as e:
            # Handle file writing errors
            print(f"Error: Could not save tasks to {self.data_file}. Reason: {str(e)}")
            return False
        return True

    
    def load_tasks(self):
        """Load tasks from the data file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)

                # Validate that data is a list
                if not isinstance(data, list):
                    print(f"Warning: Data in {self.data_file} is not in expected format. Using empty task list.")
                    self.tasks = []
                    Task._next_id = 1
                    return

                self.tasks = []
                for task_data in data:
                    try:
                        if isinstance(task_data, dict):
                            task = Task.from_dict(task_data)
                            self.tasks.append(task)
                        else:
                            print(f"Warning: Skipping invalid task data: {task_data}")
                    except (KeyError, ValueError, TypeError) as e:
                        # Skip invalid task data
                        print(f"Warning: Could not load task data {task_data}. Error: {str(e)}")
                        continue

                # Update the next_id based on the highest ID loaded
                if self.tasks:
                    max_id = max(task.id for task in self.tasks)
                    Task._next_id = max_id + 1
                else:
                    # If no tasks were loaded, reset to 1
                    Task._next_id = 1
            except json.JSONDecodeError as e:
                print(f"Error: Could not parse JSON from {self.data_file}. Reason: {str(e)}")
                # Try to load from backup if available
                backup_path = self.data_file + '.backup'
                if os.path.exists(backup_path):
                    print("Attempting to load from backup...")
                    try:
                        with open(backup_path, 'r') as f:
                            data = json.load(f)
                        if isinstance(data, list):
                            self.tasks = []
                            for task_data in data:
                                try:
                                    if isinstance(task_data, dict):
                                        task = Task.from_dict(task_data)
                                        self.tasks.append(task)
                                    else:
                                        print(f"Warning: Skipping invalid task data from backup: {task_data}")
                                except (KeyError, ValueError, TypeError) as e:
                                    print(f"Warning: Could not load task data from backup {task_data}. Error: {str(e)}")
                                    continue

                            if self.tasks:
                                max_id = max(task.id for task in self.tasks)
                                Task._next_id = max_id + 1
                            else:
                                Task._next_id = 1
                        else:
                            self.tasks = []
                            Task._next_id = 1
                    except Exception as backup_error:
                        print(f"Could not load from backup either: {str(backup_error)}")
                        self.tasks = []
                        Task._next_id = 1
                else:
                    self.tasks = []
                    Task._next_id = 1
            except (IOError, OSError) as e:
                print(f"Error: Could not read file {self.data_file}. Reason: {str(e)}")
                self.tasks = []
                Task._next_id = 1
        else:
            print(f"Data file {self.data_file} does not exist. Starting with empty task list.")
            self.tasks = []
            # If no file exists, reset to 1
            Task._next_id = 1