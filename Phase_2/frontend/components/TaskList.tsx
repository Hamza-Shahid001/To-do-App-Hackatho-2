"use client";

import { useState, useEffect, useCallback } from 'react';
import TaskItem from './TaskItem';
import TaskForm from './TaskForm';
import TaskControls from './TaskControls';
import LoadingSkeleton from './LoadingSkeleton';
import { Todo } from '../interfaces/Todo';
import { todosApi, ApiError } from '../lib/api';
import { useToast } from './ToastProvider';
import { useTaskFilters } from '../hooks/useTaskFilters';

export default function TaskList() {
  const [todos, setTodos] = useState<Todo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [draggedTaskId, setDraggedTaskId] = useState<number | null>(null);
  const { showToast } = useToast();
  const { filteredTodos, filters, setFilters } = useTaskFilters(todos);

  const fetchTodos = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const data = await todosApi.getAll();
      setTodos(data);
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
        showToast(err.message, 'error');
      } else if (err instanceof Error) {
        setError(err.message);
        showToast(err.message, 'error');
      } else {
        setError('Failed to fetch tasks. Please try again.');
        showToast('Failed to fetch tasks. Please try again.', 'error');
      }
    } finally {
      setLoading(false);
    }
  }, [showToast]);

  const handleToggleComplete = useCallback(async (taskId: number, completed: boolean) => {
    try {
      await todosApi.updateCompletion(taskId, completed);
      // Re-fetch tasks to ensure consistency
      fetchTodos();
      showToast(
        completed ? 'Task marked as completed! 🎉' : 'Task marked as pending',
        'success'
      );
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
        showToast(err.message, 'error');
      } else if (err instanceof Error) {
        setError(err.message);
        showToast(err.message, 'error');
      } else {
        setError('Failed to update task. Please try again.');
        showToast('Failed to update task. Please try again.', 'error');
      }
    }
  }, [fetchTodos, showToast]);

  const handleDelete = useCallback(async (taskId: number) => {
    try {
      await todosApi.delete(taskId);
      // Re-fetch tasks after deletion
      fetchTodos();
      showToast('Task deleted successfully', 'success');
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
        showToast(err.message, 'error');
      } else if (err instanceof Error) {
        setError(err.message);
        showToast(err.message, 'error');
      } else {
        setError('Failed to delete task. Please try again.');
        showToast('Failed to delete task. Please try again.', 'error');
      }
    }
  }, [fetchTodos, showToast]);

  const handleDragStart = useCallback((taskId: number) => {
    setDraggedTaskId(taskId);
  }, []);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
  }, []);

  const handleDrop = useCallback((e: React.DragEvent, targetTaskId: number) => {
    e.preventDefault();

    if (draggedTaskId === null || draggedTaskId === targetTaskId) {
      setDraggedTaskId(null);
      return;
    }

    // Reorder tasks locally
    const draggedIndex = todos.findIndex(t => t.id === draggedTaskId);
    const targetIndex = todos.findIndex(t => t.id === targetTaskId);

    if (draggedIndex === -1 || targetIndex === -1) {
      setDraggedTaskId(null);
      return;
    }

    const newTodos = [...todos];
    const [draggedTask] = newTodos.splice(draggedIndex, 1);
    newTodos.splice(targetIndex, 0, draggedTask);

    setTodos(newTodos);
    setDraggedTaskId(null);
    showToast('Task reordered successfully', 'success');
  }, [draggedTaskId, todos, showToast]);

  const handleDragEnd = useCallback(() => {
    setDraggedTaskId(null);
  }, []);

  useEffect(() => {
    fetchTodos();
  }, [fetchTodos]);

  if (loading) {
    return (
      <div className="container mx-auto p-4">
        <div className="animate-fadeIn bg-gradient-to-br from-white to-indigo-50 dark:from-gray-800 dark:to-indigo-950 p-8 rounded-2xl shadow-xl mb-8 border-2 border-indigo-200 dark:border-indigo-800">
          <div className="h-8 bg-gradient-to-r from-gray-200 to-gray-300 dark:from-gray-700 dark:to-gray-600 rounded-lg w-48 mb-6"></div>
          <div className="space-y-5">
            <div className="h-12 bg-gradient-to-r from-gray-200 to-gray-300 dark:from-gray-700 dark:to-gray-600 rounded-xl"></div>
            <div className="h-24 bg-gradient-to-r from-gray-200 to-gray-300 dark:from-gray-700 dark:to-gray-600 rounded-xl"></div>
            <div className="h-12 bg-gradient-to-r from-gray-200 to-gray-300 dark:from-gray-700 dark:to-gray-600 rounded-xl"></div>
          </div>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {[...Array(6)].map((_, i) => (
            <LoadingSkeleton key={i} />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col justify-center items-center min-h-[400px] animate-scaleIn">
        <div className="bg-red-50 dark:bg-red-900/20 border-2 border-red-200 dark:border-red-800 rounded-2xl p-8 max-w-md">
          <div className="flex items-center justify-center mb-4">
            <div className="p-3 bg-red-100 dark:bg-red-900/40 rounded-full">
              <svg className="w-8 h-8 text-red-600 dark:text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
          <h3 className="text-xl font-bold text-red-600 dark:text-red-400 text-center mb-2">Error Loading Tasks</h3>
          <p className="text-red-600 dark:text-red-400 text-center">{error}</p>
          <button
            onClick={fetchTodos}
            className="btn-hover mt-6 w-full py-2.5 px-4 gradient-primary text-white font-semibold rounded-lg shadow-md"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  const completedTasks = todos.filter(todo => todo.completed).length;
  const totalTasks = todos.length;
  const completionPercentage = totalTasks > 0 ? Math.round((completedTasks / totalTasks) * 100) : 0;

  return (
    <div className="container mx-auto p-4">
      <TaskForm onSuccess={fetchTodos} />

      {/* Task Controls - Filters, Sort, Search */}
      {totalTasks > 0 && (
        <TaskControls filters={filters} onFiltersChange={setFilters} />
      )}

      {/* Stats Section */}
      {totalTasks > 0 && (
        <div className="animate-fadeIn mb-8 bg-gradient-to-br from-indigo-50 to-purple-50 dark:from-indigo-950 dark:to-purple-950 rounded-2xl p-6 border-2 border-indigo-200 dark:border-indigo-800 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xl font-bold text-gray-900 dark:text-white flex items-center gap-2">
              <svg className="w-6 h-6 text-indigo-600 dark:text-indigo-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
              Progress Overview
            </h3>
            <span className="text-3xl font-bold gradient-primary bg-clip-text text-transparent">
              {completionPercentage}%
            </span>
          </div>

          <div className="relative w-full h-4 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden shadow-inner">
            <div
              className="absolute top-0 left-0 h-full gradient-success rounded-full transition-all duration-500 ease-out"
              style={{ width: `${completionPercentage}%` }}
            ></div>
          </div>

          <div className="flex justify-between mt-4 text-sm">
            <span className="text-gray-600 dark:text-gray-400 font-medium">
              {completedTasks} of {totalTasks} tasks completed
            </span>
            <span className="text-gray-600 dark:text-gray-400 font-medium">
              {totalTasks - completedTasks} remaining
            </span>
          </div>
        </div>
      )}

      <div className="flex items-center justify-between mb-6">
        <h2 className="text-3xl font-bold text-gray-900 dark:text-white flex items-center gap-3">
          <div className="p-2 gradient-primary rounded-lg shadow-lg">
            <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
          </div>
          Your Tasks
        </h2>
        <span className="px-4 py-2 bg-indigo-100 dark:bg-indigo-900 text-indigo-800 dark:text-indigo-200 rounded-full text-sm font-bold shadow-md">
          {filteredTodos.length === totalTasks
            ? `${totalTasks} ${totalTasks === 1 ? 'Task' : 'Tasks'}`
            : `Showing ${filteredTodos.length} of ${totalTasks}`}
        </span>
      </div>

      {filteredTodos.length === 0 ? (
        <div className="animate-scaleIn flex flex-col items-center justify-center py-16 px-4">
          <div className="mb-6 p-6 bg-gradient-to-br from-indigo-100 to-purple-100 dark:from-indigo-900/30 dark:to-purple-900/30 rounded-full">
            <svg className="w-24 h-24 text-indigo-400 dark:text-indigo-500 animate-bounce-slow" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <h3 className="text-2xl font-bold text-gray-700 dark:text-gray-300 mb-2">
            {totalTasks === 0 ? 'No tasks yet!' : 'No matching tasks'}
          </h3>
          <p className="text-gray-500 dark:text-gray-400 text-center max-w-md">
            {totalTasks === 0
              ? 'Start by adding your first task above. Stay organized and productive! 🚀'
              : 'Try adjusting your filters or search query to find what you\'re looking for.'}
          </p>
        </div>
      ) : (
        <>
          <p className="text-sm text-gray-500 dark:text-gray-400 mb-4 text-center flex items-center justify-center gap-2">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16V4m0 0L3 8m4-4l4 4m6 0v12m0 0l4-4m-4 4l-4-4" />
            </svg>
            Drag and drop tasks to reorder them
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {filteredTodos.map((todo, index) => (
              <div
                key={todo.id}
                style={{ animationDelay: `${index * 0.05}s` }}
                draggable
                onDragStart={() => handleDragStart(todo.id)}
                onDragOver={handleDragOver}
                onDrop={(e) => handleDrop(e, todo.id)}
                onDragEnd={handleDragEnd}
                className={`cursor-move ${draggedTaskId === todo.id ? 'opacity-50' : ''}`}
              >
                <TaskItem
                  task={todo}
                  onToggleComplete={handleToggleComplete}
                  onDelete={handleDelete}
                  onUpdate={fetchTodos}
                />
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
