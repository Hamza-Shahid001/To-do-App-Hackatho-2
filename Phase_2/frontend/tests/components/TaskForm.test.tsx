import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@/tests/utils/test-utils';
import TaskForm from '@/components/TaskForm';
import { Todo } from '@/interfaces/Todo';
import * as todosApi from '@/lib/api/todos';

vi.mock('@/lib/api/todos');

const mockTask: Todo = {
  id: 1,
  title: 'Existing Task',
  description: 'Existing Description',
  completed: false,
  due_date: '2026-02-15T00:00:00Z',
  owner_id: 1,
  created_at: '2026-02-01T00:00:00Z',
  updated_at: '2026-02-01T00:00:00Z',
};

describe('TaskForm Component', () => {
  const mockOnSuccess = vi.fn();
  const mockOnCancel = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Create Mode', () => {
    it('should render form with all fields in create mode', () => {
      render(<TaskForm onSuccess={mockOnSuccess} />);

      expect(screen.getByText('Add New Task')).toBeInTheDocument();
      expect(screen.getByLabelText(/title/i)).toBeInTheDocument();
      expect(screen.getByLabelText(/description/i)).toBeInTheDocument();
      expect(screen.getByLabelText(/due date/i)).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /add task/i })).toBeInTheDocument();
    });

    it('should handle form submission successfully in create mode', async () => {
      const mockTodo = {
        id: 1,
        title: 'New Task',
        description: 'Task description',
        completed: false,
        due_date: '2026-12-31T00:00:00Z',
        owner_id: 1,
        created_at: '2026-01-01T00:00:00Z',
        updated_at: '2026-01-01T00:00:00Z',
      };

      vi.mocked(todosApi.todosApi.create).mockResolvedValueOnce(mockTodo);

      render(<TaskForm onSuccess={mockOnSuccess} />);

      const titleInput = screen.getByLabelText(/title/i);
      const descriptionInput = screen.getByLabelText(/description/i);
      const submitButton = screen.getByRole('button', { name: /add task/i });

      fireEvent.change(titleInput, { target: { value: 'New Task' } });
      fireEvent.change(descriptionInput, { target: { value: 'Task description' } });
      fireEvent.click(submitButton);

      await waitFor(() => {
        expect(todosApi.todosApi.create).toHaveBeenCalledWith({
          title: 'New Task',
          description: 'Task description',
          due_date: null,
        });
        expect(mockOnSuccess).toHaveBeenCalled();
      });

      // Form should be cleared in create mode
      expect(titleInput).toHaveValue('');
      expect(descriptionInput).toHaveValue('');
    });

    it('should show loading state during submission in create mode', async () => {
      vi.mocked(todosApi.todosApi.create).mockImplementationOnce(
        () => new Promise((resolve) => setTimeout(resolve, 100))
      );

      render(<TaskForm onSuccess={mockOnSuccess} />);

      const titleInput = screen.getByLabelText(/title/i);
      const submitButton = screen.getByRole('button', { name: /add task/i });

      fireEvent.change(titleInput, { target: { value: 'New Task' } });
      fireEvent.click(submitButton);

      expect(screen.getByText(/adding task/i)).toBeInTheDocument();
      expect(submitButton).toBeDisabled();
    });
  });

  describe('Edit Mode', () => {
    it('should render form with all fields in edit mode', () => {
      render(
        <TaskForm
          mode="edit"
          initialData={mockTask}
          onSuccess={mockOnSuccess}
          onCancel={mockOnCancel}
        />
      );

      expect(screen.getByText('Edit Task')).toBeInTheDocument();
      expect(screen.getByDisplayValue('Existing Task')).toBeInTheDocument();
      expect(screen.getByDisplayValue('Existing Description')).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /update task/i })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /cancel/i })).toBeInTheDocument();
    });

    it('should pre-fill form with initial data in edit mode', () => {
      render(
        <TaskForm
          mode="edit"
          initialData={mockTask}
          onSuccess={mockOnSuccess}
          onCancel={mockOnCancel}
        />
      );

      const titleInput = screen.getByLabelText(/title/i) as HTMLInputElement;
      const descriptionInput = screen.getByLabelText(/description/i) as HTMLTextAreaElement;
      const dueDateInput = screen.getByLabelText(/due date/i) as HTMLInputElement;

      expect(titleInput.value).toBe('Existing Task');
      expect(descriptionInput.value).toBe('Existing Description');
      expect(dueDateInput.value).toBe('2026-02-15');
    });

    it('should call update API in edit mode', async () => {
      vi.mocked(todosApi.todosApi.update).mockResolvedValueOnce({
        ...mockTask,
        title: 'Updated Task',
      });

      render(
        <TaskForm
          mode="edit"
          initialData={mockTask}
          onSuccess={mockOnSuccess}
          onCancel={mockOnCancel}
        />
      );

      const titleInput = screen.getByLabelText(/title/i);
      const submitButton = screen.getByRole('button', { name: /update task/i });

      fireEvent.change(titleInput, { target: { value: 'Updated Task' } });
      fireEvent.click(submitButton);

      await waitFor(() => {
        expect(todosApi.todosApi.update).toHaveBeenCalledWith(
          1,
          expect.objectContaining({
            title: 'Updated Task',
          })
        );
        expect(mockOnSuccess).toHaveBeenCalled();
      });
    });

    it('should show loading state during submission in edit mode', async () => {
      vi.mocked(todosApi.todosApi.update).mockImplementationOnce(
        () => new Promise((resolve) => setTimeout(resolve, 100))
      );

      render(
        <TaskForm
          mode="edit"
          initialData={mockTask}
          onSuccess={mockOnSuccess}
          onCancel={mockOnCancel}
        />
      );

      const submitButton = screen.getByRole('button', { name: /update task/i });
      fireEvent.click(submitButton);

      expect(screen.getByText(/updating task/i)).toBeInTheDocument();
      expect(submitButton).toBeDisabled();
    });

    it('should call onCancel when cancel button is clicked', () => {
      render(
        <TaskForm
          mode="edit"
          initialData={mockTask}
          onSuccess={mockOnSuccess}
          onCancel={mockOnCancel}
        />
      );

      const cancelButton = screen.getByRole('button', { name: /cancel/i });
      fireEvent.click(cancelButton);

      expect(mockOnCancel).toHaveBeenCalled();
      expect(mockOnSuccess).not.toHaveBeenCalled();
    });

    it('should show correct success message in edit mode', async () => {
      vi.mocked(todosApi.todosApi.update).mockResolvedValueOnce(mockTask);

      render(
        <TaskForm
          mode="edit"
          initialData={mockTask}
          onSuccess={mockOnSuccess}
          onCancel={mockOnCancel}
        />
      );

      const submitButton = screen.getByRole('button', { name: /update task/i });
      fireEvent.click(submitButton);

      await waitFor(() => {
        // Use getAllByText and check that at least one exists
        const successMessages = screen.getAllByText(/task updated/i);
        expect(successMessages.length).toBeGreaterThan(0);
      });
    });
  });

  it('should display error message on submission failure', async () => {
    const errorMessage = 'Failed to create task';
    vi.mocked(todosApi.todosApi.create).mockRejectedValueOnce(
      new Error(errorMessage)
    );

    render(<TaskForm onSuccess={mockOnSuccess} />);

    const titleInput = screen.getByLabelText(/title/i);
    const submitButton = screen.getByRole('button', { name: /add task/i });

    fireEvent.change(titleInput, { target: { value: 'New Task' } });
    fireEvent.click(submitButton);

    // Error appears in both toast and inline - check for at least one
    await waitFor(() => {
      const errorMessages = screen.getAllByText(errorMessage);
      expect(errorMessages.length).toBeGreaterThan(0);
    }, { timeout: 3000 });
  });

  it('should require title field', () => {
    render(<TaskForm onSuccess={mockOnSuccess} />);

    const titleInput = screen.getByLabelText(/title/i) as HTMLInputElement;
    expect(titleInput.required).toBe(true);
  });

  it('should handle due date input', async () => {
    const mockTodo = {
      id: 1,
      title: 'Task with date',
      description: null,
      completed: false,
      due_date: '2026-12-31T00:00:00Z',
      owner_id: 1,
      created_at: '2026-01-01T00:00:00Z',
      updated_at: '2026-01-01T00:00:00Z',
    };

    vi.mocked(todosApi.todosApi.create).mockResolvedValueOnce(mockTodo);

    render(<TaskForm onSuccess={mockOnSuccess} />);

    const titleInput = screen.getByLabelText(/title/i);
    const dueDateInput = screen.getByLabelText(/due date/i);
    const submitButton = screen.getByRole('button', { name: /add task/i });

    fireEvent.change(titleInput, { target: { value: 'Task with date' } });
    fireEvent.change(dueDateInput, { target: { value: '2026-12-31' } });
    fireEvent.click(submitButton);

    await waitFor(() => {
      expect(todosApi.todosApi.create).toHaveBeenCalledWith(
        expect.objectContaining({
          title: 'Task with date',
          due_date: expect.any(String),
        })
      );
    });
  });
});
