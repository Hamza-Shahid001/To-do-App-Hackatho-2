import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@/tests/utils/test-utils';
import SignUpPage from '@/app/signup/page';
import * as authApi from '@/lib/api/auth';

vi.mock('@/lib/api/auth');

describe('SignUp Page', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should render sign-up form', async () => {
    render(<SignUpPage />);

    // Use actual heading text from the page
    expect(await screen.findByRole('heading', { name: /create account/i })).toBeInTheDocument();
    expect(screen.getByLabelText(/username/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/email/i)).toBeInTheDocument();
    expect(screen.getAllByLabelText(/password/i)).toHaveLength(2);
    // Button text is "Create Account" not "Sign Up"
    expect(screen.getByRole('button', { name: /create account/i })).toBeInTheDocument();
  });

  it('should render link to sign-in page', () => {
    render(<SignUpPage />);

    const signInLink = screen.getByRole('link', { name: /sign in/i });
    expect(signInLink).toBeInTheDocument();
    expect(signInLink).toHaveAttribute('href', '/signin');
  });

  it('should handle successful registration', async () => {
    vi.mocked(authApi.authApi.register).mockResolvedValueOnce({
      id: 1,
      username: 'testuser',
      email: 'test@example.com',
      is_active: true,
      created_at: '2026-01-01T00:00:00Z',
      updated_at: '2026-01-01T00:00:00Z',
    });

    render(<SignUpPage />);

    // Wait for form to render
    const usernameInput = await screen.findByLabelText(/username/i);
    const emailInput = screen.getByLabelText(/email/i);
    const passwordInputs = screen.getAllByLabelText(/password/i);
    const submitButton = screen.getByRole('button', { name: /create account/i });

    fireEvent.change(usernameInput, { target: { value: 'testuser' } });
    fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
    fireEvent.change(passwordInputs[0], { target: { value: 'TestPass123!' } });
    fireEvent.change(passwordInputs[1], { target: { value: 'TestPass123!' } });
    fireEvent.click(submitButton);

    await waitFor(() => {
      expect(authApi.authApi.register).toHaveBeenCalledWith({
        username: 'testuser',
        email: 'test@example.com',
        password: 'TestPass123!',
      });
    }, { timeout: 2000 });
  });

  it('should show error when passwords do not match', async () => {
    render(<SignUpPage />);

    // Wait for form to render
    const usernameInput = await screen.findByLabelText(/username/i);
    const emailInput = screen.getByLabelText(/email/i);
    const passwordInputs = screen.getAllByLabelText(/password/i);
    const submitButton = screen.getByRole('button', { name: /create account/i });

    fireEvent.change(usernameInput, { target: { value: 'testuser' } });
    fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
    fireEvent.change(passwordInputs[0], { target: { value: 'TestPass123!' } });
    fireEvent.change(passwordInputs[1], { target: { value: 'DifferentPass123!' } });
    fireEvent.click(submitButton);

    await waitFor(() => {
      expect(screen.getByText(/passwords do not match/i)).toBeInTheDocument();
    }, { timeout: 2000 });

    expect(authApi.authApi.register).not.toHaveBeenCalled();
  });

  it('should show loading state during registration', async () => {
    vi.mocked(authApi.authApi.register).mockImplementationOnce(
      () => new Promise((resolve) => setTimeout(resolve, 100))
    );

    render(<SignUpPage />);

    // Wait for form to render
    const usernameInput = await screen.findByLabelText(/username/i);
    const emailInput = screen.getByLabelText(/email/i);
    const passwordInputs = screen.getAllByLabelText(/password/i);
    const submitButton = screen.getByRole('button', { name: /create account/i });

    fireEvent.change(usernameInput, { target: { value: 'testuser' } });
    fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
    fireEvent.change(passwordInputs[0], { target: { value: 'TestPass123!' } });
    fireEvent.change(passwordInputs[1], { target: { value: 'TestPass123!' } });
    fireEvent.click(submitButton);

    // Button text changes to "Creating Account..." when loading
    await waitFor(() => {
      expect(screen.getByText(/creating account/i)).toBeInTheDocument();
    }, { timeout: 2000 });
    expect(submitButton).toBeDisabled();
  });

  it('should display error message on registration failure', async () => {
    const errorMessage = 'Email already exists';
    vi.mocked(authApi.authApi.register).mockRejectedValueOnce(
      new Error(errorMessage)
    );

    render(<SignUpPage />);

    // Wait for form to render
    const usernameInput = await screen.findByLabelText(/username/i);
    const emailInput = screen.getByLabelText(/email/i);
    const passwordInputs = screen.getAllByLabelText(/password/i);
    const submitButton = screen.getByRole('button', { name: /create account/i });

    fireEvent.change(usernameInput, { target: { value: 'testuser' } });
    fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
    fireEvent.change(passwordInputs[0], { target: { value: 'TestPass123!' } });
    fireEvent.change(passwordInputs[1], { target: { value: 'TestPass123!' } });
    fireEvent.click(submitButton);

    // Error may appear in toast - check for any occurrence
    await waitFor(() => {
      const errorElements = screen.queryAllByText(errorMessage);
      expect(errorElements.length).toBeGreaterThan(0);
    }, { timeout: 3000 });
  });

  it('should require all fields', () => {
    render(<SignUpPage />);

    const usernameInput = screen.getByLabelText(/username/i) as HTMLInputElement;
    const emailInput = screen.getByLabelText(/email/i) as HTMLInputElement;
    const passwordInputs = screen.getAllByLabelText(/password/i);

    expect(usernameInput.required).toBe(true);
    expect(emailInput.required).toBe(true);
    expect((passwordInputs[0] as HTMLInputElement).required).toBe(true);
    expect((passwordInputs[1] as HTMLInputElement).required).toBe(true);
  });
});
