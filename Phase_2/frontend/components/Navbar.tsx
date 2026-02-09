"use client";

import { useRouter } from 'next/navigation';
import { authApi } from '../lib/api';
import { useState } from 'react';
import { useToast } from './ToastProvider';

const Navbar = () => {
  const router = useRouter();
  const [isLoggingOut, setIsLoggingOut] = useState(false);
  const { showToast } = useToast();

  const handleLogout = async () => {
    setIsLoggingOut(true);
    try {
      await authApi.logout();
      showToast('Logged out successfully', 'success');
      router.push('/signin');
    } catch (error) {
      // Even if logout fails on backend, clear local tokens and redirect
      showToast('Logged out successfully', 'success');
      router.push('/signin');
    } finally {
      setIsLoggingOut(false);
    }
  };

  return (
    <nav className="bg-gradient-to-r from-gray-900 via-indigo-900 to-purple-900 text-white shadow-2xl sticky top-0 z-50 backdrop-blur-sm">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        {/* Logo/Brand */}
        <div className="flex items-center gap-3 animate-slideIn">
          <div className="p-2 bg-white/10 rounded-lg backdrop-blur-md shadow-lg">
            <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
            </svg>
          </div>
          <h1 className="text-2xl font-extrabold tracking-tight">
            <span className="bg-gradient-to-r from-white to-indigo-200 bg-clip-text text-transparent">
              To-Do App
            </span>
          </h1>
        </div>

        {/* Navigation Links */}
        <div className="flex items-center gap-3 animate-slideIn" style={{ animationDelay: '0.1s' }}>
          <a
            href="/dashboard"
            className="group flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-semibold bg-white/10 hover:bg-white/20 backdrop-blur-md transition-all duration-200 hover:scale-105 shadow-md"
          >
            <svg className="w-4 h-4 group-hover:rotate-12 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
            </svg>
            Dashboard
          </a>

          <button
            onClick={handleLogout}
            disabled={isLoggingOut}
            className="group flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-semibold bg-red-500/90 hover:bg-red-600 backdrop-blur-md transition-all duration-200 hover:scale-105 shadow-md disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100"
          >
            {isLoggingOut ? (
              <>
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                Logging out...
              </>
            ) : (
              <>
                <svg className="w-4 h-4 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                </svg>
                Logout
              </>
            )}
          </button>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
