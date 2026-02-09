"use client";

import TaskList from '../../components/TaskList';
import { useRequireAuth } from '../../lib/hooks/useAuth';

export default function DashboardPage() {
  const { isLoading } = useRequireAuth();

  if (isLoading) {
    return (
      <div className="flex flex-col justify-center items-center min-h-screen animate-fadeIn">
        <div className="spinner mb-6"></div>
        <p className="text-2xl font-semibold text-gray-700 dark:text-gray-300">Loading your workspace...</p>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">Please wait a moment</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-indigo-50 to-purple-50 dark:from-slate-900 dark:via-indigo-950 dark:to-purple-950">
      <div className="container mx-auto p-4 py-8">
        {/* Hero Section */}
        <div className="animate-fadeIn text-center mb-12">
          <div className="inline-block mb-4">
            <div className="p-4 gradient-primary rounded-2xl shadow-2xl animate-bounce-slow">
              <svg className="w-12 h-12 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
              </svg>
            </div>
          </div>
          <h1 className="text-5xl md:text-6xl font-extrabold mb-4 bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 dark:from-indigo-400 dark:via-purple-400 dark:to-pink-400 bg-clip-text text-transparent">
            Your Dashboard
          </h1>
          <p className="text-lg text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
            Manage your tasks efficiently and stay productive 🚀
          </p>
        </div>

        <TaskList />
      </div>
    </div>
  );
}
