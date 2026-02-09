import { ReactElement } from 'react';
import { render, RenderOptions } from '@testing-library/react';
import { ToastProvider } from '@/components/ToastProvider';

// Wrapper component with all necessary providers
function AllProviders({ children }: { children: React.ReactNode }) {
  return (
    <ToastProvider>
      {children}
    </ToastProvider>
  );
}

// Custom render function that includes all providers
const customRender = (
  ui: ReactElement,
  options?: Omit<RenderOptions, 'wrapper'>
) => render(ui, { wrapper: AllProviders, ...options });

export * from '@testing-library/react';
export { customRender as render };

// Mock data helpers
export const mockTodo = {
  id: 1,
  title: 'Test Todo',
  description: 'Test Description',
  completed: false,
  due_date: '2026-12-31T00:00:00Z',
  owner_id: 1,
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
};

export const mockUser = {
  id: 1,
  username: 'testuser',
  email: 'test@example.com',
  is_active: true,
  created_at: '2026-01-01T00:00:00Z',
};

export const mockTokenResponse = {
  access_token: 'mock_access_token',
  refresh_token: 'mock_refresh_token',
  token_type: 'bearer',
};

// Helper to mock successful API responses
export const mockFetchSuccess = (data: any) => {
  (global.fetch as any).mockResolvedValueOnce({
    ok: true,
    status: 200,
    json: async () => data,
  });
};

// Helper to mock API errors
export const mockFetchError = (status: number, message: string) => {
  (global.fetch as any).mockResolvedValueOnce({
    ok: false,
    status,
    json: async () => ({ detail: message }),
  });
};

// Helper to clear all mocks
export const clearAllMocks = () => {
  (global.fetch as any).mockClear();
  localStorage.clear();
};
