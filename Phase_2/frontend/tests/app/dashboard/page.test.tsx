import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, waitFor } from '@/tests/utils/test-utils';
import DashboardPage from '@/app/dashboard/page';
import * as useAuth from '@/lib/hooks/useAuth';

vi.mock('@/lib/hooks/useAuth');

describe('Dashboard Page', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should show loading state while checking auth', () => {
    vi.mocked(useAuth.useRequireAuth).mockReturnValue({
      isAuthenticated: null,
      isLoading: true,
    });

    render(<DashboardPage />);

    expect(screen.getByText(/loading/i)).toBeInTheDocument();
  });

  it('should render dashboard when authenticated', async () => {
    vi.mocked(useAuth.useRequireAuth).mockReturnValue({
      isAuthenticated: true,
      isLoading: false,
    });

    render(<DashboardPage />);

    await waitFor(() => {
      expect(screen.getByRole('heading', { name: /your dashboard/i })).toBeInTheDocument();
    });
  });

  it('should render TaskList component when authenticated', async () => {
    vi.mocked(useAuth.useRequireAuth).mockReturnValue({
      isAuthenticated: true,
      isLoading: false,
    });

    render(<DashboardPage />);

    await waitFor(() => {
      expect(screen.getByText(/your tasks/i)).toBeInTheDocument();
    });
  });
});
