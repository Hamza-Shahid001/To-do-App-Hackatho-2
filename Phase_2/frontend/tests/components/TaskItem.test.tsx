import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@/tests/utils/test-utils';
import TaskItem from '@/components/TaskItem';
import { mockTodo } from '@/tests/utils/test-utils';

describe('TaskItem Component', () => {
  const mockOnToggleComplete = vi.fn();
  const mockOnDelete = vi.fn();
  const mockOnUpdate = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render todo item with all details', () => {
    render(
      <TaskItem
        task={mockTodo}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    );

    expect(screen.getByText(mockTodo.title)).toBeInTheDocument();
    expect(screen.getByText(mockTodo.description!)).toBeInTheDocument();
    expect(screen.getByRole('checkbox')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /delete/i })).toBeInTheDocument();
  });

  it('should display completed status correctly', () => {
    const completedTodo = { ...mockTodo, completed: true };
    render(
      <TaskItem
        task={completedTodo}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    );

    expect(screen.getByText(/completed/i)).toBeInTheDocument();
    const checkbox = screen.getByRole('checkbox') as HTMLInputElement;
    expect(checkbox.checked).toBe(true);
  });

  it('should display pending status correctly', () => {
    render(
      <TaskItem
        task={mockTodo}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    );

    expect(screen.getByText(/pending/i)).toBeInTheDocument();
    const checkbox = screen.getByRole('checkbox') as HTMLInputElement;
    expect(checkbox.checked).toBe(false);
  });

  it('should call onToggleComplete when checkbox is clicked', () => {
    render(
      <TaskItem
        task={mockTodo}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    );

    const checkbox = screen.getByRole('checkbox');
    fireEvent.click(checkbox);

    expect(mockOnToggleComplete).toHaveBeenCalledWith(mockTodo.id, true);
  });

  it('should call onDelete when delete button is clicked', async () => {
    mockOnDelete.mockResolvedValueOnce(undefined);

    render(
      <TaskItem
        task={mockTodo}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    );

    // Get the delete button on the task item
    const deleteButtons = screen.getAllByRole('button', { name: /delete/i });
    const taskDeleteButton = deleteButtons.find(btn => btn.textContent?.includes('Delete') && !btn.closest('[role="dialog"]'));

    if (taskDeleteButton) {
      fireEvent.click(taskDeleteButton);
    }

    // Confirmation dialog should appear
    await waitFor(() => {
      expect(screen.getByText('Delete Task')).toBeInTheDocument();
    }, { timeout: 3000 });

    // Now get the delete button inside the dialog
    const dialogDeleteButtons = screen.getAllByRole('button', { name: /delete/i });
    const confirmDeleteButton = dialogDeleteButtons.find(btn => btn.closest('[role="dialog"]'));

    if (confirmDeleteButton) {
      fireEvent.click(confirmDeleteButton);
    }

    await waitFor(() => {
      expect(mockOnDelete).toHaveBeenCalledWith(mockTodo.id);
    }, { timeout: 3000 });
  });

  it('should display due date correctly', () => {
    render(
      <TaskItem
        task={mockTodo}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    );

    // Component displays formatted date without "Due:" label
    const dueDate = new Date(mockTodo.due_date).toLocaleDateString();
    expect(screen.getByText(dueDate)).toBeInTheDocument();
  });

  it('should handle todo without description', () => {
    const todoWithoutDesc = { ...mockTodo, description: null };
    render(
      <TaskItem
        task={todoWithoutDesc}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    );

    expect(screen.getByText(todoWithoutDesc.title)).toBeInTheDocument();
    expect(screen.queryByText(mockTodo.description!)).not.toBeInTheDocument();
  });

  it('should apply strikethrough style to completed tasks', () => {
    const completedTodo = { ...mockTodo, completed: true };
    render(
      <TaskItem
        task={completedTodo}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    );

    const title = screen.getByText(completedTodo.title);
    expect(title).toHaveClass('line-through');
  });

  it('should render edit button', () => {
    render(
      <TaskItem
        task={mockTodo}
        onToggleComplete={mockOnToggleComplete}
        onDelete={mockOnDelete}
        onUpdate={mockOnUpdate}
      />
    );

    expect(screen.getByRole('button', { name: /edit/i })).toBeInTheDocument();
  });
});
