import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@/tests/utils/test-utils';
import TaskControls from '@/components/TaskControls';
import { FilterOptions } from '@/hooks/useTaskFilters';

describe('TaskControls Component', () => {
  const mockOnFiltersChange = vi.fn();
  const defaultFilters: FilterOptions = {
    status: 'all',
    sortBy: 'created',
    sortOrder: 'desc',
    searchQuery: '',
  };

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render all filter buttons', () => {
    render(
      <TaskControls filters={defaultFilters} onFiltersChange={mockOnFiltersChange} />
    );

    expect(screen.getByRole('button', { name: /^all$/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /^active$/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /^completed$/i })).toBeInTheDocument();
  });

  it('should highlight active filter button', () => {
    render(
      <TaskControls filters={defaultFilters} onFiltersChange={mockOnFiltersChange} />
    );

    const allButton = screen.getByRole('button', { name: /^all$/i });
    expect(allButton).toHaveClass('gradient-primary');
  });

  it('should call onFiltersChange when filter button is clicked', () => {
    render(
      <TaskControls filters={defaultFilters} onFiltersChange={mockOnFiltersChange} />
    );

    const activeButton = screen.getByRole('button', { name: /^active$/i });
    fireEvent.click(activeButton);

    expect(mockOnFiltersChange).toHaveBeenCalledWith({
      ...defaultFilters,
      status: 'active',
    });
  });

  it('should render sort dropdown with options', () => {
    render(
      <TaskControls filters={defaultFilters} onFiltersChange={mockOnFiltersChange} />
    );

    const sortSelect = screen.getByRole('combobox');
    expect(sortSelect).toBeInTheDocument();

    // Check options
    expect(screen.getByRole('option', { name: /created date/i })).toBeInTheDocument();
    expect(screen.getByRole('option', { name: /^title$/i })).toBeInTheDocument();
    expect(screen.getByRole('option', { name: /due date/i })).toBeInTheDocument();
  });

  it('should call onFiltersChange when sort option is changed', () => {
    render(
      <TaskControls filters={defaultFilters} onFiltersChange={mockOnFiltersChange} />
    );

    const sortSelect = screen.getByRole('combobox');
    fireEvent.change(sortSelect, { target: { value: 'title' } });

    expect(mockOnFiltersChange).toHaveBeenCalledWith({
      ...defaultFilters,
      sortBy: 'title',
    });
  });

  it('should toggle sort order when order button is clicked', () => {
    render(
      <TaskControls filters={defaultFilters} onFiltersChange={mockOnFiltersChange} />
    );

    const orderButton = screen.getByRole('button', { name: /descending/i });
    fireEvent.click(orderButton);

    expect(mockOnFiltersChange).toHaveBeenCalledWith({
      ...defaultFilters,
      sortOrder: 'asc',
    });
  });

  it('should render search input', () => {
    render(
      <TaskControls filters={defaultFilters} onFiltersChange={mockOnFiltersChange} />
    );

    const searchInput = screen.getByPlaceholderText(/search tasks/i);
    expect(searchInput).toBeInTheDocument();
  });

  it('should debounce search input', async () => {
    vi.useFakeTimers();

    render(
      <TaskControls filters={defaultFilters} onFiltersChange={mockOnFiltersChange} />
    );

    const searchInput = screen.getByPlaceholderText(/search tasks/i);
    fireEvent.change(searchInput, { target: { value: 'test query' } });

    // Should not call immediately
    expect(mockOnFiltersChange).not.toHaveBeenCalled();

    // Fast-forward time by 300ms (debounce delay)
    vi.advanceTimersByTime(300);

    // Run all pending timers
    await vi.runAllTimersAsync();

    expect(mockOnFiltersChange).toHaveBeenCalledWith({
      ...defaultFilters,
      searchQuery: 'test query',
    });

    vi.useRealTimers();
  });

  it('should show ascending icon when sort order is asc', () => {
    const ascFilters = { ...defaultFilters, sortOrder: 'asc' as const };

    render(
      <TaskControls filters={ascFilters} onFiltersChange={mockOnFiltersChange} />
    );

    const orderButton = screen.getByRole('button', { name: /ascending/i });
    expect(orderButton).toBeInTheDocument();
  });

  it('should update search input value', () => {
    const filtersWithSearch = { ...defaultFilters, searchQuery: 'existing query' };

    render(
      <TaskControls filters={filtersWithSearch} onFiltersChange={mockOnFiltersChange} />
    );

    const searchInput = screen.getByPlaceholderText(/search tasks/i) as HTMLInputElement;
    expect(searchInput.value).toBe('existing query');
  });
});
