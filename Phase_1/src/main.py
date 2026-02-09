from app.todo import Task, TodoApp
from typing import List


def print_help():
    """Print help information."""
    print("\nTo-Do App Help:")
    print("This is a menu-driven application to manage your to-do tasks.")
    print("\nMenu Options:")
    print("  1. Add a new task           - Create a new to-do item")
    print("  2. View all tasks          - Display all your tasks in a list")
    print("  3. Update a task           - Modify the title or description of a task")
    print("  4. Edit task completion    - Mark a task as complete/incomplete")
    print("  5. Delete a task           - Remove a task from your list")
    print("  6. View task details       - See detailed information about a specific task")
    print("  7. Help                    - Show this help message")
    print("  8. Exit                    - Quit the application")
    print("\nTips:")
    print("- Each task has a unique ID that you'll need for updating, completing, or deleting")
    print("- You can find the task ID in the 'View all tasks' list")
    print("- Completed tasks are marked with ✓, pending tasks with ○")


def print_tasks(tasks: List[Task]):
    """Print a formatted list of tasks."""
    if not tasks:
        print("\nNo tasks found. Add some tasks!")
        return

    print(f"\n{'ID':<4} | {'Status':<8} | {'Title':<20} | Description")
    print("-" * 60)
    for task in tasks:
        status = "✓" if task.completed else "○"
        title = task.title[:17] + "..." if len(task.title) > 20 else task.title
        desc = task.description[:20] + "..." if len(task.description) > 20 else task.description
        print(f"{task.id:<4} | {status:<8} | {title:<20} | {desc}")


def print_task_details(task: Task):
    """Print detailed information about a specific task."""
    print(f"\nTask Details:")
    print(f"  ID: {task.id}")
    print(f"  Title: {task.title}")
    print(f"  Description: {task.description}")
    print(f"  Status: {'Completed' if task.completed else 'Pending'}")
    print(f"  Created: {task.created_at}")


def display_menu():
    """Display the main menu options."""
    print("\n" + "="*40)
    print("         TO-DO APPLICATION")
    print("="*40)
    print("What would you like to do?")
    print("1. Add a new task")
    print("2. View all tasks")
    print("3. Update a task")
    print("4. Edit task completion status")
    print("5. Delete a task")
    print("6. View task details")
    print("7. Help")
    print("8. Exit")
    print("="*40)


def get_task_details():
    """Get task details from user input."""
    title = input("Enter task title: ").strip()
    if not title:
        print("Task title cannot be empty!")
        return None, None

    description = input("Enter task description (optional): ").strip()
    return title, description


def get_task_id():
    """Get task ID from user input."""
    task_id = input("Enter task ID: ").strip()
    if not task_id:
        print("Task ID cannot be empty!")
        return None
    try:
        return int(task_id)
    except ValueError:
        print("Task ID must be a number!")
        return None


def main():
    """Main function for the to-do application."""
    print("Welcome to the To-Do App!")

    app = TodoApp()

    while True:
        try:
            display_menu()
            choice = input("\nEnter your choice (1-8): ").strip()

            if choice == "1":
                # Add a new task
                title, description = get_task_details()
                if title:
                    task = app.add_task(title, description)
                    print(f"\n✓ Task added successfully!")
                    print(f"Title: {task.title}")
                    print(f"ID: {task.id}")

            elif choice == "2":
                # View all tasks
                tasks = app.list_tasks()
                print_tasks(tasks)

            elif choice == "3":
                # Update a task
                task_id = get_task_id()
                if task_id:
                    task = app.get_task(task_id)
                    if task:
                        print(f"\nCurrent task: {task.title}")
                        new_title = input(f"Enter new title (current: '{task.title}'): ").strip()
                        new_desc = input(f"Enter new description (current: '{task.description}'): ").strip()

                        # Use current values if user doesn't provide new ones
                        updated_title = new_title if new_title else task.title
                        updated_desc = new_desc if new_desc else task.description

                        if app.update_task(task_id, title=updated_title, description=updated_desc):
                            print(f"\n✓ Task {task_id} updated successfully!")
                        else:
                            print(f"\n✗ Failed to update task {task_id}")
                    else:
                        print(f"\n✗ Task with ID {task_id} not found.")

            elif choice == "4":
                # Edit task completion status
                task_id = get_task_id()
                if task_id:
                    task = app.get_task(task_id)
                    if task:
                        current_status = "completed" if task.completed else "pending"
                        new_status = "pending" if task.completed else "completed"

                        confirm = input(f"Task is currently {current_status}. Change to {new_status}? (y/n): ").strip().lower()
                        if confirm in ['y', 'yes']:
                            if app.toggle_task_completion(task_id):
                                print(f"\n✓ Task {task_id} marked as {new_status}!")
                            else:
                                print(f"\n✗ Failed to update task {task_id}")
                        else:
                            print("Operation cancelled.")
                    else:
                        print(f"\n✗ Task with ID {task_id} not found.")

            elif choice == "5":
                # Delete a task
                task_id = get_task_id()
                if task_id:
                    task = app.get_task(task_id)
                    if task:
                        confirm = input(f"Are you sure you want to delete task '{task.title}'? (y/n): ").strip().lower()
                        if confirm in ['y', 'yes']:
                            if app.delete_task(task_id):
                                print(f"\n✓ Task {task_id} deleted successfully!")
                            else:
                                print(f"\n✗ Failed to delete task {task_id}")
                        else:
                            print("Operation cancelled.")
                    else:
                        print(f"\n✗ Task with ID {task_id} not found.")

            elif choice == "6":
                # View task details
                task_id = get_task_id()
                if task_id:
                    task = app.get_task(task_id)
                    if task:
                        print_task_details(task)
                    else:
                        print(f"\n✗ Task with ID {task_id} not found.")

            elif choice == "7":
                # Help
                print_help()

            elif choice == "8":
                # Exit
                print("\nThank you for using the To-Do App!")
                print("Goodbye! 👋")
                break

            else:
                print(f"\n✗ Invalid choice. Please enter a number between 1-8.")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except EOFError:
            print("\n\nGoodbye!")
            break


if __name__ == "__main__":
    main()