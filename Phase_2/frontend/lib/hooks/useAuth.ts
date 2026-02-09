/**
 * useAuth Hook
 * Custom hook for authentication state and protected routes
 */

'use client';

import { useEffect, useState } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { authApi } from '../api';

export function useAuth(requireAuth: boolean = false) {
  const [isAuthenticated, setIsAuthenticated] = useState<boolean | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    const checkAuth = () => {
      const authenticated = authApi.isAuthenticated();
      setIsAuthenticated(authenticated);
      setIsLoading(false);

      // Redirect if authentication is required but user is not authenticated
      if (requireAuth && !authenticated) {
        router.push('/signin');
      }

      // Redirect to dashboard if user is authenticated and on auth pages
      if (authenticated && (pathname === '/signin' || pathname === '/signup')) {
        router.push('/dashboard');
      }
    };

    checkAuth();
  }, [requireAuth, router, pathname]);

  return {
    isAuthenticated,
    isLoading,
  };
}

/**
 * useRequireAuth Hook
 * Shorthand for requiring authentication
 */
export function useRequireAuth() {
  return useAuth(true);
}
