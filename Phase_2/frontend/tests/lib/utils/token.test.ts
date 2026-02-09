import { describe, it, expect, beforeEach } from 'vitest';
import { tokenManager } from '@/lib/utils/token';

describe('Token Utilities', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  describe('getAccessToken', () => {
    it('should return access token from localStorage', () => {
      localStorage.setItem('access_token', 'test_token');
      expect(tokenManager.getAccessToken()).toBe('test_token');
    });

    it('should return null if no token exists', () => {
      expect(tokenManager.getAccessToken()).toBeNull();
    });
  });

  describe('getRefreshToken', () => {
    it('should return refresh token from localStorage', () => {
      localStorage.setItem('refresh_token', 'refresh_token');
      expect(tokenManager.getRefreshToken()).toBe('refresh_token');
    });

    it('should return null if no token exists', () => {
      expect(tokenManager.getRefreshToken()).toBeNull();
    });
  });

  describe('setTokens', () => {
    it('should store both tokens in localStorage', () => {
      tokenManager.setTokens('access_token', 'refresh_token');
      expect(localStorage.getItem('access_token')).toBe('access_token');
      expect(localStorage.getItem('refresh_token')).toBe('refresh_token');
    });
  });

  describe('clearTokens', () => {
    it('should remove both tokens from localStorage', () => {
      localStorage.setItem('access_token', 'test_token');
      localStorage.setItem('refresh_token', 'refresh_token');
      tokenManager.clearTokens();
      expect(localStorage.getItem('access_token')).toBeNull();
      expect(localStorage.getItem('refresh_token')).toBeNull();
    });
  });

  describe('isAuthenticated', () => {
    it('should return true if access token exists', () => {
      localStorage.setItem('access_token', 'test_token');
      expect(tokenManager.isAuthenticated()).toBe(true);
    });

    it('should return false if no access token exists', () => {
      expect(tokenManager.isAuthenticated()).toBe(false);
    });
  });

  describe('decodeToken', () => {
    it('should decode valid JWT token', () => {
      // JWT token with payload: { sub: "user@example.com", exp: 1234567890 }
      const token = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c2VyQGV4YW1wbGUuY29tIiwiZXhwIjoxMjM0NTY3ODkwfQ.signature';
      const decoded = tokenManager.decodeToken(token);
      expect(decoded).toHaveProperty('sub', 'user@example.com');
      expect(decoded).toHaveProperty('exp', 1234567890);
    });

    it('should return null for invalid token', () => {
      expect(tokenManager.decodeToken('invalid_token')).toBeNull();
    });

    it('should return null for empty token', () => {
      expect(tokenManager.decodeToken('')).toBeNull();
    });
  });

  describe('isTokenExpired', () => {
    it('should return true for expired token', () => {
      // Token expired in the past
      const expiredToken = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c2VyQGV4YW1wbGUuY29tIiwiZXhwIjoxMjM0NTY3ODkwfQ.signature';
      expect(tokenManager.isTokenExpired(expiredToken)).toBe(true);
    });

    it('should return false for valid token', () => {
      // Token expires in the future (year 2099)
      const futureExp = Math.floor(new Date('2099-01-01').getTime() / 1000);
      const payload = btoa(JSON.stringify({ sub: 'user@example.com', exp: futureExp }));
      const validToken = `header.${payload}.signature`;
      expect(tokenManager.isTokenExpired(validToken)).toBe(false);
    });

    it('should return true for token without exp claim', () => {
      const tokenWithoutExp = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c2VyQGV4YW1wbGUuY29tIn0.signature';
      expect(tokenManager.isTokenExpired(tokenWithoutExp)).toBe(true);
    });

    it('should return true for invalid token', () => {
      expect(tokenManager.isTokenExpired('invalid_token')).toBe(true);
    });
  });
});
