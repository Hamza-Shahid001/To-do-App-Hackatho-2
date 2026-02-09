import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@/tests/utils/test-utils';
import EditTaskModal from '@/components/EditTaskModal';
import { Todo } from '@/interfaces/Todo';
import * as todosApi from '@/lib/api/todos';

vi.mock('@/lib/api/todos');

const mockTask: Todo = {
  id: 1,
  title: 'Test Task',
  description: 'Test Description',
  completed: false,
  due_date: '2026-02-15T00:00:00Z',
  owner_id: 1,
  created_at: '2026-02-01T00:00:00Z',
  updated_at: '2026-02-01T00:00:00Z',
};

describe('EditTaskModal Component', () => {
  const mockOnClose = vi.fn();
  const mockOnSuccess = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render TaskForm in edit mode when open', () => {
    render(
      <EditTaskModal
        isOpen={true}
        onClose={mockOnClose}
        task={mockTask}
        onSuccess={mockOnSuccess}
      />
    );

    expect(screen.getByText('Edit Task')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Test Task')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Test Description')).toBeInTheDocument();
  });

  it('should not render when isOpen is false', () => {
    render(
      <EditTaskModal
        isOpen={false}
        onClose={mockOnClose}
        task={mockTask}
        onSuccess={mockOnSuccess}
      />
    );

    expect(screen.queryByText('Edit Task')).not.toBeInTheDocument();
  });

  it('should call onSuccess and onClose after successful update', async () => {
    vi.mocked(todosApi.todosApi.update).mockResolvedValueOnce({
      ...mockTask,
      title: 'Updated Task',
    });

    render(
      <EditTaskModal
        isOpen={true}
        onClose={mockOnClose}
        task={mockTask}
        onSuccess={mockOnSuccess}
      />
    );

    const titleInput = screen.getByLabelText(/task title/i);
    fireEvent.change(titleInput, { target: { value: 'Updated Task' } });

    const submitButton = screen.getByRole('button', { name: /update task/i });
    fireEvent.click(submitButton);

    await waitFor(() => {
      expect(todosApi.todosApi.update).toHaveBeenCalledWith(
        1,
        expect.objectContaining({
          title: 'Updated Task',
        })
      );
    });

    await waitFor(() => {
      expect(mockOnSuccess).toHaveBeenCalled();
      expect(mockOnClose).toHaveBeenCalled();
    });
  });

  it('should call onClose when cancel button is clicked', () => {
    render(
      <EditTaskModal
        isOpen={true}
        onClose={mockOnClose}
        task={mockTask}
        onSuccess={mockOnSuccess}
      />
    );

    const cancelButton = screen.getByRole('button', { name: /cancel/i });
    fireEvent.click(cancelButton);

    expect(mockOnClose).toHaveBeenCalled();
    expect(mockOnSuccess).not.toHaveBeenCalled();
  });

  it('should pre-fill form with task data', () => {
    render(
      <EditTaskModal
        isOpen={true}
        onClose={mockOnClose}
        task={mockTask}
        onSuccess={mockOnSuccess}
      />
    );

    expect(screen.getByDisplayValue('Test Task')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Test Description')).toBeInTheDocument();

    // Check due date (formatted as YYYY-MM-DD)
    const dueDateInput = screen.getByLabelText(/due date/i) as HTMLInputElement;
    expect(dueDateInput.value).toBe('2026-02-15');
  });
});
