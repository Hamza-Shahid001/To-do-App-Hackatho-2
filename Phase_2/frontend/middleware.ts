/**
 * Next.js Middleware for Protected Routes
 * Redirects unauthenticated users to sign-in page
 */

import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

// Routes that require authentication
const protectedRoutes = ['/dashboard'];

// Routes that should redirect to dashboard if already authenticated
const authRoutes = ['/signin', '/signup'];

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  // Get token from localStorage (we'll check this client-side)
  // Note: We can't access localStorage in middleware, so we'll use a cookie approach
  // or handle this client-side in the layout

  // For now, we'll create a client-side protection hook
  // This middleware can be enhanced with cookies if needed

  return NextResponse.next();
}

// Configure which routes use this middleware
export const config = {
  matcher: [
    /*
     * Match all request paths except for the ones starting with:
     * - api (API routes)
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     */
    '/((?!api|_next/static|_next/image|favicon.ico).*)',
  ],
};
