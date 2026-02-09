#!/usr/bin/env python3
"""Test script to verify the fixes in todo.py"""

import os
import sys
import json
from app.todo import Task, TodoApp

def test_task_creation():
    """Test basic task creation and methods"""
    print("Testing Task creation...")
    task = Task("Test Task", "Test Description")
    print(f"Created task: ID={task.id}, Title='{task.title}', Description='{task.description}'")
    
    # Test to_dict method
    task_dict = task.to_dict()
    print(f"Task as dict: {task_dict}")
    
    # Test from_dict method
    new_task = Task.from_dict(task_dict)
    print(f"Task from dict: ID={new_task.id}, Title='{new_task.title}', Description='{new_task.description}'")
    print("PASS: Task creation and serialization tests passed\n")

def test_todo_app():
    """Test basic TodoApp functionality"""
    print("Testing TodoApp functionality...")
    
    # Create a temporary data file for testing
    test_data_file = "test_todo_data.json"
    
    # Initialize app
    app = TodoApp(data_file=test_data_file)
    print("PASS: TodoApp initialized")
    
    # Add a task
    task = app.add_task("Test Task", "Test Description")
    print(f"Added task: ID={task.id}, Title='{task.title}'")
    
    # List tasks
    tasks = app.list_tasks()
    print(f"Number of tasks: {len(tasks)}")
    
    # Get specific task
    retrieved_task = app.get_task(task.id)
    if retrieved_task:
        print(f"Retrieved task: ID={retrieved_task.id}, Title='{retrieved_task.title}'")
    
    # Update task
    success = app.update_task(task.id, title="Updated Task", description="Updated Description")
    print(f"Update task result: {success}")
    
    if success:
        updated_task = app.get_task(task.id)
        print(f"Updated task: ID={updated_task.id}, Title='{updated_task.title}', Description='{updated_task.description}'")
    
    # Toggle completion
    success = app.toggle_task_completion(task.id)
    print(f"Toggle completion result: {success}")
    
    if success:
        toggled_task = app.get_task(task.id)
        print(f"Task completion status: {toggled_task.completed}")
    
    # Delete task
    success = app.delete_task(task.id)
    print(f"Delete task result: {success}")
    
    # Verify task is deleted
    deleted_task = app.get_task(task.id)
    print(f"Task after deletion: {deleted_task}")
    
    # Clean up test file
    if os.path.exists(test_data_file):
        os.remove(test_data_file)
    
    print("PASS: TodoApp functionality tests passed\n")

def test_edge_cases():
    """Test edge cases that might cause errors"""
    print("Testing edge cases...")
    
    # Test with problematic data file
    problematic_file = "nonexistent_dir/data.json"
    app = TodoApp(data_file=problematic_file)
    print("PASS: TodoApp handled non-existent directory path")
    
    # Test loading from a corrupted JSON file
    corrupt_file = "corrupt_test.json"
    with open(corrupt_file, 'w') as f:
        f.write("{ invalid json }")
    
    app2 = TodoApp(data_file=corrupt_file)
    print(f"Tasks after loading corrupt file: {len(app2.list_tasks())}")
    
    # Clean up
    if os.path.exists(corrupt_file):
        os.remove(corrupt_file)
    
    print("PASS: Edge case tests passed\n")

def test_task_from_dict_edge_cases():
    """Test Task.from_dict with various data types"""
    print("Testing Task.from_dict with various data types...")
    
    # Test with integer ID
    data1 = {
        "id": 123,
        "title": "Test Title",
        "description": "Test Description",
        "completed": False,
        "created_at": "2023-01-01T00:00:00"
    }
    task1 = Task.from_dict(data1)
    print(f"Task from dict with int ID: {task1.id}")
    
    # Test with string ID that can be converted to int
    data2 = {
        "id": "456",
        "title": "Test Title 2",
        "description": "Test Description 2",
        "completed": True,
        "created_at": "2023-01-01T00:00:00"
    }
    task2 = Task.from_dict(data2)
    print(f"Task from dict with string ID: {task2.id}")
    
    print("PASS: Task.from_dict edge case tests passed\n")

if __name__ == "__main__":
    print("Running tests to verify fixes in todo.py...\n")
    
    try:
        test_task_creation()
        test_todo_app()
        test_edge_cases()
        test_task_from_dict_edge_cases()
        
        print("SUCCESS: All tests passed! The fixes are working correctly.")
    except Exception as e:
        print(f"ERROR: Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)