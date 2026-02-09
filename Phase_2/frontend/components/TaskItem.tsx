import { Todo } from '../interfaces/Todo';
import { useState } from 'react';
import ConfirmDialog from './ConfirmDialog';
import EditTaskModal from './EditTaskModal';

interface TaskItemProps {
  task: Todo;
  onToggleComplete: (taskId: number, completed: boolean) => void;
  onDelete: (taskId: number) => void;
  onUpdate: () => void;
}

export default function TaskItem({ task, onToggleComplete, onDelete, onUpdate }: TaskItemProps) {
  const [isDeleting, setIsDeleting] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);
  const dueDate = task.due_date ? new Date(task.due_date).toLocaleDateString() : 'No due date';

  const handleDelete = async () => {
    setIsDeleting(true);
    await onDelete(task.id);
    setShowDeleteConfirm(false);
  };

  return (
    <div className={`card-hover animate-scaleIn bg-gradient-to-br from-white to-gray-50 dark:from-gray-800 dark:to-gray-900 rounded-xl shadow-lg p-6 border-2 ${
      task.completed
        ? 'border-green-200 dark:border-green-800'
        : 'border-indigo-200 dark:border-indigo-800'
    } flex flex-col justify-between relative overflow-hidden ${isDeleting ? 'opacity-50 scale-95' : ''} transition-all duration-300`}>

      {/* Decorative gradient overlay */}
      <div className={`absolute top-0 left-0 w-full h-1 ${
        task.completed ? 'gradient-success' : 'gradient-primary'
      }`}></div>

      <div>
        <div className="flex items-start justify-between mb-3 gap-3">
          <h3 className={`text-xl font-bold flex-1 transition-all duration-300 ${
            task.completed
              ? 'line-through text-gray-400 dark:text-gray-600'
              : 'text-gray-900 dark:text-white'
          }`}>
            {task.title}
          </h3>
          <label className="relative inline-flex items-center cursor-pointer group">
            <input
              type="checkbox"
              checked={task.completed}
              onChange={() => onToggleComplete(task.id, !task.completed)}
              className="sr-only peer"
            />
            <div className="w-11 h-6 bg-gray-300 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-indigo-300 dark:peer-focus:ring-indigo-800 rounded-full peer dark:bg-gray-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-gray-600 peer-checked:bg-gradient-to-r peer-checked:from-green-400 peer-checked:to-green-600"></div>
          </label>
        </div>

        {task.description && (
          <p className="text-gray-600 dark:text-gray-400 mb-4 text-sm leading-relaxed animate-fadeIn">
            {task.description}
          </p>
        )}
      </div>

      <div className="space-y-3 mt-4">
        <div className="flex justify-between items-center text-sm">
          <span className={`px-3 py-1.5 rounded-full text-xs font-semibold shadow-sm transition-all duration-300 ${
            task.completed
              ? 'bg-gradient-to-r from-green-400 to-green-600 text-white'
              : 'bg-gradient-to-r from-yellow-400 to-orange-500 text-white'
          }`}>
            {task.completed ? '✓ Completed' : '⏳ Pending'}
          </span>
          <span className="text-gray-500 dark:text-gray-400 text-xs font-medium flex items-center gap-1">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
            {dueDate}
          </span>
        </div>

        <div className="flex gap-2">
          <button
            onClick={() => setShowEditModal(true)}
            className="btn-hover flex-1 py-2.5 px-4 gradient-primary text-white text-sm font-semibold rounded-lg focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 shadow-md flex items-center justify-center gap-2"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
            </svg>
            Edit
          </button>
          <button
            onClick={() => setShowDeleteConfirm(true)}
            disabled={isDeleting}
            className="btn-hover flex-1 py-2.5 px-4 gradient-danger text-white text-sm font-semibold rounded-lg focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500 shadow-md disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
            </svg>
            {isDeleting ? 'Deleting...' : 'Delete'}
          </button>
        </div>
      </div>

      {/* Edit Modal */}
      <EditTaskModal
        isOpen={showEditModal}
        onClose={() => setShowEditModal(false)}
        task={task}
        onSuccess={onUpdate}
      />

      {/* Delete Confirmation Dialog */}
      <ConfirmDialog
        isOpen={showDeleteConfirm}
        onClose={() => setShowDeleteConfirm(false)}
        onConfirm={handleDelete}
        title="Delete Task"
        message="Are you sure you want to delete this task? This action cannot be undone."
        confirmText="Delete"
        variant="danger"
      />
    </div>
  );
}
