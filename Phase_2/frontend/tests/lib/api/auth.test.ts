import { describe, it, expect, beforeEach, vi } from 'vitest';
import { authApi } from '@/lib/api/auth';
import { apiClient } from '@/lib/api/client';
import { tokenManager } from '@/lib/utils/token';

vi.mock('@/lib/api/client');
vi.mock('@/lib/utils/token');

describe('Auth API Service', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('login', () => {
    it('should login and store tokens', async () => {
      const mockResponse = {
        access_token: 'access_token',
        refresh_token: 'refresh_token',
        token_type: 'bearer',
      };

      vi.mocked(apiClient.postForm).mockResolvedValueOnce(mockResponse);
      vi.mocked(tokenManager.setTokens).mockImplementation(() => {});

      const result = await authApi.login({
        email: 'test@example.com',
        password: 'TestPass123!',
      });

      expect(apiClient.postForm).toHaveBeenCalledWith('/token', {
        username: 'test@example.com',
        password: 'TestPass123!',
      });

      expect(tokenManager.setTokens).toHaveBeenCalledWith(
        'access_token',
        'refresh_token'
      );

      expect(result).toEqual(mockResponse);
    });
  });

  describe('register', () => {
    it('should register new user', async () => {
      const mockUser = {
        id: 1,
        username: 'testuser',
        email: 'test@example.com',
        is_active: true,
        created_at: '2026-01-01T00:00:00Z',
      };

      vi.mocked(apiClient.post).mockResolvedValueOnce(mockUser);

      const result = await authApi.register({
        username: 'testuser',
        email: 'test@example.com',
        password: 'TestPass123!',
      });

      expect(apiClient.post).toHaveBeenCalledWith('/register', {
        username: 'testuser',
        email: 'test@example.com',
        password: 'TestPass123!',
      });

      expect(result).toEqual(mockUser);
    });
  });

  describe('logout', () => {
    it('should clear tokens on logout', async () => {
      vi.mocked(tokenManager.clearTokens).mockImplementation(() => {});

      await authApi.logout();

      expect(tokenManager.clearTokens).toHaveBeenCalled();
    });
  });

  describe('refreshToken', () => {
    it('should refresh access token', async () => {
      const mockResponse = {
        access_token: 'new_access_token',
        refresh_token: 'new_refresh_token',
        token_type: 'bearer',
      };

      vi.mocked(tokenManager.getRefreshToken).mockReturnValue('refresh_token');
      vi.mocked(apiClient.post).mockResolvedValueOnce(mockResponse);
      vi.mocked(tokenManager.setTokens).mockImplementation(() => {});

      const result = await authApi.refreshToken();

      expect(apiClient.post).toHaveBeenCalledWith('/refresh', {
        refresh_token: 'refresh_token',
      });

      expect(tokenManager.setTokens).toHaveBeenCalledWith(
        'new_access_token',
        'new_refresh_token'
      );

      expect(result).toEqual(mockResponse);
    });

    it('should throw error if no refresh token', async () => {
      vi.mocked(tokenManager.getRefreshToken).mockReturnValue(null);

      await expect(authApi.refreshToken()).rejects.toThrow('No refresh token available');
    });
  });

  describe('verifyToken', () => {
    it('should verify token', async () => {
      const mockResponse = { valid: true };

      vi.mocked(apiClient.get).mockResolvedValueOnce(mockResponse);

      const result = await authApi.verifyToken();

      expect(apiClient.get).toHaveBeenCalledWith('/verify');
      expect(result).toEqual(mockResponse);
    });
  });

  describe('changePassword', () => {
    it('should change password', async () => {
      const mockResponse = { message: 'Password changed successfully' };

      vi.mocked(apiClient.post).mockResolvedValueOnce(mockResponse);

      const result = await authApi.changePassword({
        current_password: 'OldPass123!',
        new_password: 'NewPass123!',
      });

      expect(apiClient.post).toHaveBeenCalledWith('/change-password', {
        current_password: 'OldPass123!',
        new_password: 'NewPass123!',
      });

      expect(result).toEqual(mockResponse);
    });
  });

  describe('isAuthenticated', () => {
    it('should return true if authenticated', () => {
      vi.mocked(tokenManager.isAuthenticated).mockReturnValue(true);

      expect(authApi.isAuthenticated()).toBe(true);
    });

    it('should return false if not authenticated', () => {
      vi.mocked(tokenManager.isAuthenticated).mockReturnValue(false);

      expect(authApi.isAuthenticated()).toBe(false);
    });
  });
});
