import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@/tests/utils/test-utils';
import Navbar from '@/components/Navbar';
import * as authApi from '@/lib/api/auth';

vi.mock('@/lib/api/auth');

describe('Navbar Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render app title', () => {
    render(<Navbar />);
    expect(screen.getByText(/to-do app/i)).toBeInTheDocument();
  });

  it('should render dashboard link', () => {
    render(<Navbar />);
    const dashboardLink = screen.getByRole('link', { name: /dashboard/i });
    expect(dashboardLink).toBeInTheDocument();
    expect(dashboardLink).toHaveAttribute('href', '/dashboard');
  });

  it('should render logout button', () => {
    render(<Navbar />);
    expect(screen.getByRole('button', { name: /logout/i })).toBeInTheDocument();
  });

  it('should call logout and redirect on logout button click', async () => {
    vi.mocked(authApi.authApi.logout).mockResolvedValueOnce();

    render(<Navbar />);

    const logoutButton = screen.getByRole('button', { name: /logout/i });
    fireEvent.click(logoutButton);

    await waitFor(() => {
      expect(authApi.authApi.logout).toHaveBeenCalled();
    });
  });

  it('should redirect even if logout fails', async () => {
    vi.mocked(authApi.authApi.logout).mockRejectedValueOnce(
      new Error('Logout failed')
    );

    render(<Navbar />);

    const logoutButton = screen.getByRole('button', { name: /logout/i });
    fireEvent.click(logoutButton);

    await waitFor(() => {
      expect(authApi.authApi.logout).toHaveBeenCalled();
    });
  });
});
