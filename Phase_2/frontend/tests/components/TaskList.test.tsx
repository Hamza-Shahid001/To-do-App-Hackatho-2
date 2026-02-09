import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@/tests/utils/test-utils';
import TaskList from '@/components/TaskList';
import * as todosApi from '@/lib/api/todos';
import { mockTodo } from '@/tests/utils/test-utils';

vi.mock('@/lib/api/todos');

describe('TaskList Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should display loading state initially', async () => {
    vi.mocked(todosApi.todosApi.getAll).mockImplementationOnce(
      () => new Promise(() => {}) // Never resolves
    );

    const { container } = render(<TaskList />);

    // Loading state shows skeleton components, not text
    await waitFor(() => {
      const skeletons = container.querySelectorAll('.animate-pulse-slow');
      expect(skeletons.length).toBeGreaterThan(0);
    });
  });

  it('should fetch and display todos', async () => {
    const mockTodos = [
      { ...mockTodo, id: 1, title: 'Task 1' },
      { ...mockTodo, id: 2, title: 'Task 2' },
      { ...mockTodo, id: 3, title: 'Task 3' },
    ];

    vi.mocked(todosApi.todosApi.getAll).mockResolvedValueOnce(mockTodos);

    render(<TaskList />);

    await waitFor(() => {
      expect(screen.getByText('Task 1')).toBeInTheDocument();
      expect(screen.getByText('Task 2')).toBeInTheDocument();
      expect(screen.getByText('Task 3')).toBeInTheDocument();
    });
  });

  it('should display empty state when no todos', async () => {
    vi.mocked(todosApi.todosApi.getAll).mockResolvedValueOnce([]);

    render(<TaskList />);

    await waitFor(() => {
      expect(screen.getByText(/no tasks yet/i)).toBeInTheDocument();
    });
  });

  it('should display error message on fetch failure', async () => {
    const errorMessage = 'Failed to fetch tasks';
    vi.mocked(todosApi.todosApi.getAll).mockRejectedValueOnce(
      new Error(errorMessage)
    );

    render(<TaskList />);

    // Error may appear in toast notification - increase timeout
    await waitFor(() => {
      const errorElements = screen.queryAllByText(errorMessage);
      expect(errorElements.length).toBeGreaterThan(0);
    }, { timeout: 3000 });
  });

  it('should render TaskForm component', async () => {
    vi.mocked(todosApi.todosApi.getAll).mockResolvedValueOnce([]);

    render(<TaskList />);

    await waitFor(() => {
      expect(screen.getByLabelText(/title/i)).toBeInTheDocument();
    });
  });

  it('should refresh todos after task is added', async () => {
    const initialTodos = [{ ...mockTodo, id: 1, title: 'Task 1' }];
    const updatedTodos = [
      { ...mockTodo, id: 1, title: 'Task 1' },
      { ...mockTodo, id: 2, title: 'Task 2' },
    ];

    vi.mocked(todosApi.todosApi.getAll)
      .mockResolvedValueOnce(initialTodos)
      .mockResolvedValueOnce(updatedTodos);

    vi.mocked(todosApi.todosApi.create).mockResolvedValueOnce(updatedTodos[1]);

    render(<TaskList />);

    await waitFor(() => {
      expect(screen.getByText('Task 1')).toBeInTheDocument();
    });

    // Simulate adding a task
    const titleInput = screen.getByLabelText(/title/i);
    const submitButton = screen.getByRole('button', { name: /add task/i });

    fireEvent.change(titleInput, { target: { value: 'Task 2' } });
    fireEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText('Task 2')).toBeInTheDocument();
    });
  });

  it('should handle toggle completion', async () => {
    const mockTodos = [{ ...mockTodo, id: 1, completed: false }];
    vi.mocked(todosApi.todosApi.getAll)
      .mockResolvedValueOnce(mockTodos)
      .mockResolvedValueOnce([{ ...mockTodo, id: 1, completed: true }]);

    vi.mocked(todosApi.todosApi.updateCompletion).mockResolvedValueOnce({
      ...mockTodo,
      id: 1,
      completed: true,
    });

    render(<TaskList />);

    await waitFor(() => {
      expect(screen.getByText(mockTodo.title)).toBeInTheDocument();
    });

    const checkbox = screen.getByRole('checkbox');
    fireEvent.click(checkbox);

    await waitFor(() => {
      expect(todosApi.todosApi.updateCompletion).toHaveBeenCalledWith(1, true);
    });
  });

  it('should handle delete todo', async () => {
    const mockTodos = [
      { ...mockTodo, id: 1, title: 'Task 1' },
      { ...mockTodo, id: 2, title: 'Task 2' },
    ];

    vi.mocked(todosApi.todosApi.getAll)
      .mockResolvedValueOnce(mockTodos)
      .mockResolvedValueOnce([mockTodos[1]]);

    vi.mocked(todosApi.todosApi.delete).mockResolvedValueOnce({
      message: 'Deleted',
    });

    render(<TaskList />);

    await waitFor(() => {
      expect(screen.getByText('Task 1')).toBeInTheDocument();
    }, { timeout: 3000 });

    // Get all delete buttons - they should be on task items, not in dialogs
    const deleteButtons = screen.getAllByRole('button', { name: /delete/i });
    const taskDeleteButtons = deleteButtons.filter(btn => !btn.closest('[role="dialog"]'));

    // Click the first task's delete button
    fireEvent.click(taskDeleteButtons[0]);

    // Confirmation dialog should appear
    await waitFor(() => {
      expect(screen.getByText('Delete Task')).toBeInTheDocument();
    }, { timeout: 3000 });

    // Get delete buttons again, now including the one in the dialog
    const allDeleteButtons = screen.getAllByRole('button', { name: /delete/i });
    const dialogDeleteButton = allDeleteButtons.find(btn => btn.closest('[role="dialog"]'));

    if (dialogDeleteButton) {
      fireEvent.click(dialogDeleteButton);
    }

    await waitFor(() => {
      expect(todosApi.todosApi.delete).toHaveBeenCalledWith(1);
    }, { timeout: 3000 });
  });

  it('should display error on toggle failure', async () => {
    const mockTodos = [{ ...mockTodo, id: 1 }];

    // First call succeeds, second call for updateCompletion fails
    vi.mocked(todosApi.todosApi.getAll)
      .mockResolvedValueOnce(mockTodos)
      .mockResolvedValueOnce(mockTodos); // After failed update, refetch returns same data

    vi.mocked(todosApi.todosApi.updateCompletion).mockRejectedValueOnce(
      new Error('Update failed')
    );

    render(<TaskList />);

    await waitFor(() => {
      expect(screen.getByText(mockTodo.title)).toBeInTheDocument();
    }, { timeout: 3000 });

    const checkbox = screen.getByRole('checkbox');
    fireEvent.click(checkbox);

    // Wait for the API call to be made and error to be shown
    await waitFor(() => {
      expect(todosApi.todosApi.updateCompletion).toHaveBeenCalled();
    }, { timeout: 2000 });

    // Error appears in toast notification - check with getAllByText
    await waitFor(() => {
      const errorElements = screen.queryAllByText(/update failed/i);
      expect(errorElements.length).toBeGreaterThan(0);
    }, { timeout: 2000 });
  });
});
