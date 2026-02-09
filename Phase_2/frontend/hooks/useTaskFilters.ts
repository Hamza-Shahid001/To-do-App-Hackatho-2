import { useState, useMemo } from 'react';
import { Todo } from '../interfaces/Todo';

export interface FilterOptions {
  status: 'all' | 'active' | 'completed';
  sortBy: 'created' | 'title' | 'dueDate';
  sortOrder: 'asc' | 'desc';
  searchQuery: string;
}

export function useTaskFilters(todos: Todo[]) {
  const [filters, setFilters] = useState<FilterOptions>({
    status: 'all',
    sortBy: 'created',
    sortOrder: 'desc',
    searchQuery: '',
  });

  const filteredTodos = useMemo(() => {
    let result = [...todos];

    // Filter by status
    if (filters.status === 'active') {
      result = result.filter((t) => !t.completed);
    } else if (filters.status === 'completed') {
      result = result.filter((t) => t.completed);
    }

    // Filter by search query
    if (filters.searchQuery) {
      const query = filters.searchQuery.toLowerCase();
      result = result.filter(
        (t) =>
          t.title.toLowerCase().includes(query) ||
          t.description?.toLowerCase().includes(query)
      );
    }

    // Sort
    result.sort((a, b) => {
      let comparison = 0;

      switch (filters.sortBy) {
        case 'title':
          comparison = a.title.localeCompare(b.title);
          break;
        case 'dueDate': {
          const aDate = a.due_date ? new Date(a.due_date).getTime() : Infinity;
          const bDate = b.due_date ? new Date(b.due_date).getTime() : Infinity;
          comparison = aDate - bDate;
          break;
        }
        case 'created':
        default:
          comparison =
            new Date(a.created_at).getTime() - new Date(b.created_at).getTime();
      }

      return filters.sortOrder === 'asc' ? comparison : -comparison;
    });

    return result;
  }, [todos, filters]);

  return { filteredTodos, filters, setFilters };
}
