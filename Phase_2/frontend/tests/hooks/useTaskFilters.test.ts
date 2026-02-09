import { describe, it, expect } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import { useTaskFilters } from '@/hooks/useTaskFilters';
import { Todo } from '@/interfaces/Todo';

const mockTodos: Todo[] = [
  {
    id: 1,
    title: 'Buy groceries',
    description: 'Milk, eggs, bread',
    completed: false,
    due_date: '2026-02-15T00:00:00Z',
    owner_id: 1,
    created_at: '2026-02-01T00:00:00Z',
    updated_at: '2026-02-01T00:00:00Z',
  },
  {
    id: 2,
    title: 'Finish project',
    description: 'Complete the frontend',
    completed: true,
    due_date: '2026-02-10T00:00:00Z',
    owner_id: 1,
    created_at: '2026-02-02T00:00:00Z',
    updated_at: '2026-02-02T00:00:00Z',
  },
  {
    id: 3,
    title: 'Call dentist',
    description: null,
    completed: false,
    due_date: null,
    owner_id: 1,
    created_at: '2026-02-03T00:00:00Z',
    updated_at: '2026-02-03T00:00:00Z',
  },
];

describe('useTaskFilters Hook', () => {
  it('should return all todos by default', () => {
    const { result } = renderHook(() => useTaskFilters(mockTodos));

    expect(result.current.filteredTodos).toHaveLength(3);
    expect(result.current.filters.status).toBe('all');
    expect(result.current.filters.sortBy).toBe('created');
    expect(result.current.filters.sortOrder).toBe('desc');
  });

  it('should filter by active status', () => {
    const { result } = renderHook(() => useTaskFilters(mockTodos));

    act(() => {
      result.current.setFilters({ ...result.current.filters, status: 'active' });
    });

    expect(result.current.filteredTodos).toHaveLength(2);
    expect(result.current.filteredTodos.every((t) => !t.completed)).toBe(true);
  });

  it('should filter by completed status', () => {
    const { result } = renderHook(() => useTaskFilters(mockTodos));

    act(() => {
      result.current.setFilters({ ...result.current.filters, status: 'completed' });
    });

    expect(result.current.filteredTodos).toHaveLength(1);
    expect(result.current.filteredTodos[0].completed).toBe(true);
  });

  it('should filter by search query in title', () => {
    const { result } = renderHook(() => useTaskFilters(mockTodos));

    act(() => {
      result.current.setFilters({ ...result.current.filters, searchQuery: 'groceries' });
    });

    expect(result.current.filteredTodos).toHaveLength(1);
    expect(result.current.filteredTodos[0].title).toBe('Buy groceries');
  });

  it('should filter by search query in description', () => {
    const { result } = renderHook(() => useTaskFilters(mockTodos));

    act(() => {
      result.current.setFilters({ ...result.current.filters, searchQuery: 'frontend' });
    });

    expect(result.current.filteredTodos).toHaveLength(1);
    expect(result.current.filteredTodos[0].title).toBe('Finish project');
  });

  it('should be case insensitive in search', () => {
    const { result } = renderHook(() => useTaskFilters(mockTodos));

    act(() => {
      result.current.setFilters({ ...result.current.filters, searchQuery: 'GROCERIES' });
    });

    expect(result.current.filteredTodos).toHaveLength(1);
    expect(result.current.filteredTodos[0].title).toBe('Buy groceries');
  });

  it('should sort by title ascending', () => {
    const { result } = renderHook(() => useTaskFilters(mockTodos));

    act(() => {
      result.current.setFilters({
        ...result.current.filters,
        sortBy: 'title',
        sortOrder: 'asc',
      });
    });

    expect(result.current.filteredTodos[0].title).toBe('Buy groceries');
    expect(result.current.filteredTodos[1].title).toBe('Call dentist');
    expect(result.current.filteredTodos[2].title).toBe('Finish project');
  });

  it('should sort by title descending', () => {
    const { result } = renderHook(() => useTaskFilters(mockTodos));

    act(() => {
      result.current.setFilters({
        ...result.current.filters,
        sortBy: 'title',
        sortOrder: 'desc',
      });
    });

    expect(result.current.filteredTodos[0].title).toBe('Finish project');
    expect(result.current.filteredTodos[1].title).toBe('Call dentist');
    expect(result.current.filteredTodos[2].title).toBe('Buy groceries');
  });

  it('should sort by due date ascending', () => {
    const { result } = renderHook(() => useTaskFilters(mockTodos));

    act(() => {
      result.current.setFilters({
        ...result.current.filters,
        sortBy: 'dueDate',
        sortOrder: 'asc',
      });
    });

    // Tasks with due dates come first, then tasks without (Infinity)
    expect(result.current.filteredTodos[0].title).toBe('Finish project'); // 2026-02-10
    expect(result.current.filteredTodos[1].title).toBe('Buy groceries'); // 2026-02-15
    expect(result.current.filteredTodos[2].title).toBe('Call dentist'); // null (Infinity)
  });

  it('should sort by created date descending', () => {
    const { result } = renderHook(() => useTaskFilters(mockTodos));

    act(() => {
      result.current.setFilters({
        ...result.current.filters,
        sortBy: 'created',
        sortOrder: 'desc',
      });
    });

    expect(result.current.filteredTodos[0].id).toBe(3); // Latest
    expect(result.current.filteredTodos[1].id).toBe(2);
    expect(result.current.filteredTodos[2].id).toBe(1); // Oldest
  });

  it('should combine multiple filters', () => {
    const { result } = renderHook(() => useTaskFilters(mockTodos));

    act(() => {
      result.current.setFilters({
        status: 'active',
        sortBy: 'title',
        sortOrder: 'asc',
        searchQuery: '',
      });
    });

    expect(result.current.filteredTodos).toHaveLength(2);
    expect(result.current.filteredTodos[0].title).toBe('Buy groceries');
    expect(result.current.filteredTodos[1].title).toBe('Call dentist');
  });

  it('should return empty array when no matches', () => {
    const { result } = renderHook(() => useTaskFilters(mockTodos));

    act(() => {
      result.current.setFilters({
        ...result.current.filters,
        searchQuery: 'nonexistent',
      });
    });

    expect(result.current.filteredTodos).toHaveLength(0);
  });

  it('should handle empty todos array', () => {
    const { result } = renderHook(() => useTaskFilters([]));

    expect(result.current.filteredTodos).toHaveLength(0);
  });
});
