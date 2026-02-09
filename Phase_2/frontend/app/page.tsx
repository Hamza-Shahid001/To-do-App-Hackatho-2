export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-8 bg-gradient-to-br from-slate-50 via-indigo-50 to-purple-50 dark:from-slate-900 dark:via-indigo-950 dark:to-purple-950">
      {/* Hero Section */}
      <div className="animate-fadeIn text-center max-w-4xl">
        {/* Icon */}
        <div className="inline-block mb-8 animate-bounce-slow">
          <div className="p-6 gradient-primary rounded-3xl shadow-2xl">
            <svg className="w-20 h-20 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
            </svg>
          </div>
        </div>

        {/* Title */}
        <h1 className="text-6xl md:text-7xl font-extrabold mb-6 bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 dark:from-indigo-400 dark:via-purple-400 dark:to-pink-400 bg-clip-text text-transparent animate-slideIn">
          Welcome to To-Do App
        </h1>

        {/* Subtitle */}
        <p className="text-xl md:text-2xl text-gray-700 dark:text-gray-300 mb-4 animate-slideIn font-medium" style={{ animationDelay: '0.1s' }}>
          Your Ultimate Task Management Solution
        </p>

        {/* Description */}
        <p className="text-lg text-gray-600 dark:text-gray-400 mb-12 max-w-2xl mx-auto leading-relaxed animate-slideIn" style={{ animationDelay: '0.2s' }}>
          A modern, intuitive To-Do application built with Next.js and Tailwind CSS.
          Organize your tasks efficiently, track your progress, and boost your productivity.
        </p>

        {/* Features Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12 animate-scaleIn" style={{ animationDelay: '0.3s' }}>
          <div className="card-hover bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-lg border-2 border-indigo-200 dark:border-indigo-800">
            <div className="p-3 gradient-primary rounded-xl w-fit mx-auto mb-4">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
            <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-2">Fast & Efficient</h3>
            <p className="text-gray-600 dark:text-gray-400 text-sm">Lightning-fast performance with modern web technologies</p>
          </div>

          <div className="card-hover bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-lg border-2 border-purple-200 dark:border-purple-800">
            <div className="p-3 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl w-fit mx-auto mb-4">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" />
              </svg>
            </div>
            <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-2">Customizable</h3>
            <p className="text-gray-600 dark:text-gray-400 text-sm">Tailor your workflow with flexible task management</p>
          </div>

          <div className="card-hover bg-white dark:bg-gray-800 p-6 rounded-2xl shadow-lg border-2 border-green-200 dark:border-green-800">
            <div className="p-3 gradient-success rounded-xl w-fit mx-auto mb-4">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
              </svg>
            </div>
            <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-2">Secure</h3>
            <p className="text-gray-600 dark:text-gray-400 text-sm">Your data is protected with industry-standard security</p>
          </div>
        </div>

        {/* CTA Buttons */}
        <div className="flex flex-col sm:flex-row gap-4 justify-center items-center animate-scaleIn" style={{ animationDelay: '0.4s' }}>
          <a
            href="/signin"
            className="btn-hover group px-8 py-4 gradient-primary text-white rounded-xl shadow-xl text-lg font-bold flex items-center gap-2 min-w-[200px] justify-center"
          >
            <svg className="w-5 h-5 group-hover:scale-110 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h7a3 3 0 013 3v1" />
            </svg>
            Sign In
          </a>

          <a
            href="/signup"
            className="btn-hover group px-8 py-4 bg-white dark:bg-gray-800 text-indigo-600 dark:text-indigo-400 border-2 border-indigo-600 dark:border-indigo-400 rounded-xl shadow-xl text-lg font-bold flex items-center gap-2 min-w-[200px] justify-center"
          >
            <svg className="w-5 h-5 group-hover:scale-110 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z" />
            </svg>
            Sign Up
          </a>
        </div>

        {/* Footer Text */}
        <p className="mt-12 text-sm text-gray-500 dark:text-gray-500 animate-fadeIn" style={{ animationDelay: '0.5s' }}>
          Start organizing your life today. It's free to get started!
        </p>
      </div>
    </main>
  );
}
