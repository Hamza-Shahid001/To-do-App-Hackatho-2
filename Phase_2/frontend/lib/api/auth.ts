/**
 * Authentication API Service
 * Handles all authentication-related API calls
 */

import { apiClient } from './client';
import { tokenManager } from '../utils/token';

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface User {
  id: number;
  username: string;
  email: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface PasswordChangeRequest {
  current_password: string;
  new_password: string;
}

export interface MessageResponse {
  message: string;
}

export const authApi = {
  /**
   * Login user and store tokens
   */
  async login(credentials: LoginRequest): Promise<TokenResponse> {
    const response = await apiClient.postForm<TokenResponse>('/token', {
      username: credentials.email, // FastAPI OAuth2 expects 'username'
      password: credentials.password,
    });

    // Store both tokens
    tokenManager.setTokens(response.access_token, response.refresh_token);

    return response;
  },

  /**
   * Register new user
   */
  async register(data: RegisterRequest): Promise<User> {
    return apiClient.post<User>('/register', data);
  },

  /**
   * Logout user (clear tokens)
   */
  async logout(): Promise<void> {
    try {
      // Call backend logout endpoint (optional, for logging purposes)
      await apiClient.post<MessageResponse>('/logout');
    } catch (error) {
      // Ignore errors, clear tokens anyway
      console.error('Logout error:', error);
    } finally {
      // Always clear tokens
      tokenManager.clearTokens();
    }
  },

  /**
   * Verify current token and get user info
   */
  async verifyToken(): Promise<User> {
    return apiClient.get<User>('/verify');
  },

  /**
   * Change user password
   */
  async changePassword(data: PasswordChangeRequest): Promise<MessageResponse> {
    return apiClient.post<MessageResponse>('/change-password', data);
  },

  /**
   * Refresh access token
   */
  async refreshToken(): Promise<TokenResponse> {
    const refreshToken = tokenManager.getRefreshToken();

    if (!refreshToken) {
      throw new Error('No refresh token available');
    }

    const response = await apiClient.post<TokenResponse>('/refresh', {
      refresh_token: refreshToken,
    });

    // Update tokens
    tokenManager.setTokens(response.access_token, response.refresh_token);

    return response;
  },

  /**
   * Check if user is authenticated
   */
  isAuthenticated(): boolean {
    return tokenManager.isAuthenticated();
  },

  /**
   * Get current user from token (client-side only, not verified)
   */
  getCurrentUserFromToken(): any {
    const token = tokenManager.getAccessToken();
    if (!token) return null;
    return tokenManager.decodeToken(token);
  },
};
