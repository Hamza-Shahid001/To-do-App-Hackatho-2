"use client";

import { useState, FormEvent, useEffect } from 'react';
import { todosApi, ApiError } from '../lib/api';
import { useToast } from './ToastProvider';
import { Todo } from '../interfaces/Todo';

interface TaskFormProps {
  mode?: 'create' | 'edit';
  initialData?: Todo;
  onSuccess: () => void; // Callback to refresh task list after success
  onCancel?: () => void; // Callback for cancel button (edit mode only)
}

export default function TaskForm({
  mode = 'create',
  initialData,
  onSuccess,
  onCancel
}: TaskFormProps) {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [dueDate, setDueDate] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const { showToast } = useToast();

  // Initialize form with existing data in edit mode
  useEffect(() => {
    if (mode === 'edit' && initialData) {
      setTitle(initialData.title);
      setDescription(initialData.description || '');
      if (initialData.due_date) {
        // Convert ISO datetime to date input format (YYYY-MM-DD)
        const date = new Date(initialData.due_date);
        setDueDate(date.toISOString().split('T')[0]);
      }
    }
  }, [mode, initialData]);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setLoading(true);
    setError(null);
    setSuccess(false);

    try {
      if (mode === 'edit' && initialData) {
        // Update existing task
        await todosApi.update(initialData.id, {
          title,
          description: description || null,
          due_date: dueDate ? new Date(dueDate).toISOString() : null,
        });

        // Show success animation and toast
        setSuccess(true);
        showToast('Task updated successfully! ✨', 'success');

        // Trigger refresh
        onSuccess();

        // Reset success state after animation
        setTimeout(() => setSuccess(false), 2000);
      } else {
        // Create new task
        await todosApi.create({
          title,
          description: description || null,
          due_date: dueDate ? new Date(dueDate).toISOString() : null,
        });

        // Show success animation and toast
        setSuccess(true);
        showToast('Task created successfully! 🎉', 'success');

        // Clear form and trigger a refresh of the task list
        setTitle('');
        setDescription('');
        setDueDate('');
        onSuccess();

        // Reset success state after animation
        setTimeout(() => setSuccess(false), 2000);
      }
    } catch (err) {
      const errorMessage = mode === 'edit'
        ? 'Failed to update task. Please try again.'
        : 'Failed to create task. Please try again.';

      if (err instanceof ApiError) {
        setError(err.message);
        showToast(err.message, 'error');
      } else if (err instanceof Error) {
        setError(err.message);
        showToast(err.message, 'error');
      } else {
        setError(errorMessage);
        showToast(errorMessage, 'error');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="animate-fadeIn bg-gradient-to-br from-white to-indigo-50 dark:from-gray-800 dark:to-indigo-950 p-8 rounded-2xl shadow-xl mb-8 border-2 border-indigo-200 dark:border-indigo-800">
      <div className="flex items-center gap-3 mb-6">
        <div className="p-3 gradient-primary rounded-xl shadow-lg">
          <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            {mode === 'edit' ? (
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
            ) : (
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            )}
          </svg>
        </div>
        <h2 className="text-3xl font-bold text-gray-900 dark:text-white">
          {mode === 'edit' ? 'Edit Task' : 'Add New Task'}
        </h2>
      </div>

      <form onSubmit={handleSubmit} className="space-y-5">
        <div className="animate-slideIn">
          <label htmlFor="title" className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2 flex items-center gap-2">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z" />
            </svg>
            Task Title
          </label>
          <input
            type="text"
            id="title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
            placeholder="Enter your task title..."
            className="block w-full px-4 py-3 border-2 border-gray-300 dark:border-gray-600 rounded-xl shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-base bg-white dark:bg-gray-700 dark:text-white transition-all duration-200 hover:border-indigo-300"
          />
        </div>

        <div className="animate-slideIn" style={{ animationDelay: '0.1s' }}>
          <label htmlFor="description" className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2 flex items-center gap-2">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h7" />
            </svg>
            Description <span className="text-xs text-gray-500">(Optional)</span>
          </label>
          <textarea
            id="description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={3}
            placeholder="Add more details about your task..."
            className="block w-full px-4 py-3 border-2 border-gray-300 dark:border-gray-600 rounded-xl shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-base bg-white dark:bg-gray-700 dark:text-white transition-all duration-200 hover:border-indigo-300 resize-none"
          ></textarea>
        </div>

        <div className="animate-slideIn" style={{ animationDelay: '0.2s' }}>
          <label htmlFor="dueDate" className="block text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2 flex items-center gap-2">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
            Due Date <span className="text-xs text-gray-500">(Optional)</span>
          </label>
          <input
            type="date"
            id="dueDate"
            value={dueDate}
            onChange={(e) => setDueDate(e.target.value)}
            className="block w-full px-4 py-3 border-2 border-gray-300 dark:border-gray-600 rounded-xl shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-base bg-white dark:bg-gray-700 dark:text-white transition-all duration-200 hover:border-indigo-300"
          />
        </div>

        <div className="flex gap-3">
          {mode === 'edit' && onCancel && (
            <button
              type="button"
              onClick={onCancel}
              disabled={loading}
              className="flex-1 flex justify-center items-center gap-2 py-3.5 px-6 border-2 border-gray-300 dark:border-gray-600 rounded-xl shadow-lg text-base font-bold text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 focus:outline-none focus:ring-4 focus:ring-gray-300 disabled:opacity-50 disabled:cursor-not-allowed transition-all animate-slideIn"
              style={{ animationDelay: '0.3s' }}
            >
              Cancel
            </button>
          )}
          <button
            type="submit"
            disabled={loading}
            className={`btn-hover ${mode === 'edit' ? 'flex-1' : 'w-full'} flex justify-center items-center gap-2 py-3.5 px-6 border-none rounded-xl shadow-lg text-base font-bold text-white gradient-primary focus:outline-none focus:ring-4 focus:ring-indigo-300 disabled:opacity-50 disabled:cursor-not-allowed animate-slideIn`}
            style={{ animationDelay: '0.3s' }}
          >
            {loading ? (
              <>
                <div className="spinner w-5 h-5 border-2"></div>
                {mode === 'edit' ? 'Updating Task...' : 'Adding Task...'}
              </>
            ) : success ? (
              <>
                <svg className="w-5 h-5 animate-scaleIn" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
                {mode === 'edit' ? 'Task Updated!' : 'Task Added!'}
              </>
            ) : (
              <>
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  {mode === 'edit' ? (
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  ) : (
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                  )}
                </svg>
                {mode === 'edit' ? 'Update Task' : 'Add Task'}
              </>
            )}
          </button>
        </div>

        {error && (
          <div className="animate-scaleIn mt-3 p-4 bg-red-50 dark:bg-red-900/20 border-2 border-red-200 dark:border-red-800 rounded-xl">
            <p className="text-sm text-red-600 dark:text-red-400 text-center font-medium flex items-center justify-center gap-2">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              {error}
            </p>
          </div>
        )}
      </form>
    </div>
  );
}
