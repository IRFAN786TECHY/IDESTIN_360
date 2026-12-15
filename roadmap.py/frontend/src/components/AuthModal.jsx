import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, ArrowRight, Lock, Mail, User } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function AuthModal() {
  const {
    authModalOpen,
    setAuthModalOpen,
    authModalMode,
    setAuthModalMode,
    pendingConfig,
    login,
    register,
  } = useAuth();

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setError('');
  }, [authModalMode, authModalOpen]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      if (authModalMode === 'register') {
        if (!fullName.trim()) {
          setError('Please enter your full name.');
          setLoading(false);
          return;
        }
        await register(fullName.trim(), email.trim(), password);
      } else {
        await login(email.trim(), password);
      }
    } catch (err) {
      if (import.meta.env.DEV) {
        console.log('[Pathwise Auth Error]', err);
      }
      setError(err.message || 'Authentication failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <AnimatePresence>
      {authModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setAuthModalOpen(false)}
            className="fixed inset-0 bg-black/80 backdrop-blur-sm"
          />
          <motion.div
            initial={{ opacity: 0, y: 14, scale: 0.98 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 10, scale: 0.98 }}
            transition={{ duration: 0.2 }}
            className="relative z-10 w-full max-w-md rounded-2xl border border-neutral-800 bg-[#111111] p-7 shadow-2xl"
          >
            <button
              onClick={() => setAuthModalOpen(false)}
              className="absolute right-5 top-5 rounded-lg p-1.5 text-neutral-500 hover:bg-neutral-800 hover:text-white"
              aria-label="Close"
            >
              <X className="h-4 w-4" />
            </button>

            <div className="mb-6">
              <div className="inline-flex items-center gap-2 rounded-full border border-accent/40 bg-[#181818] px-3 py-1 text-[11px] font-medium text-neutral-200">
                <span className="h-1.5 w-1.5 rounded-full bg-accent" />
                Pathwise
              </div>
              <h2 className="mt-3 font-display text-xl font-bold tracking-tight text-white">
                {authModalMode === 'register' ? 'Create Your Placement Account' : 'Welcome Back'}
              </h2>
              <p className="mt-1 text-xs text-neutral-400">
                {pendingConfig
                  ? `Sign in to save your ${pendingConfig.duration_days}-day ${pendingConfig.domain} roadmap to PostgreSQL.`
                  : 'Persist your roadmap, daily streak, interview notes, and readiness score.'}
              </p>
            </div>

            <div className="mb-5 grid grid-cols-2 rounded-xl border border-neutral-800 bg-[#0a0a0a] p-1">
              <button
                type="button"
                onClick={() => setAuthModalMode('register')}
                className={`rounded-lg py-2 text-xs font-semibold transition-colors ${
                  authModalMode === 'register'
                    ? 'bg-accent text-white shadow-[0_0_14px_var(--accent-glow)]'
                    : 'text-neutral-400 hover:text-white'
                }`}
              >
                Create Account
              </button>
              <button
                type="button"
                onClick={() => setAuthModalMode('login')}
                className={`rounded-lg py-2 text-xs font-semibold transition-colors ${
                  authModalMode === 'login'
                    ? 'bg-accent text-white shadow-[0_0_14px_var(--accent-glow)]'
                    : 'text-neutral-400 hover:text-white'
                }`}
              >
                Sign In
              </button>
            </div>

            {error && (
              <div
                role="alert"
                className="mb-4 rounded-xl border border-accent/60 bg-accent/10 px-3.5 py-2.5 text-xs font-medium text-white"
              >
                {error}
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              {authModalMode === 'register' && (
                <div>
                  <label className="mb-1.5 block text-xs font-medium text-neutral-300">Full Name</label>
                  <div className="relative">
                    <User className="pointer-events-none absolute left-3.5 top-3.5 h-4 w-4 text-neutral-500" />
                    <input
                      type="text"
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      placeholder="Aarav Sharma"
                      className="input-mono pl-10"
                      required
                    />
                  </div>
                </div>
              )}

              <div>
                <label className="mb-1.5 block text-xs font-medium text-neutral-300">Email Address</label>
                <div className="relative">
                  <Mail className="pointer-events-none absolute left-3.5 top-3.5 h-4 w-4 text-neutral-500" />
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="student@university.edu"
                    className="input-mono pl-10"
                    required
                  />
                </div>
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-medium text-neutral-300">Password</label>
                <div className="relative">
                  <Lock className="pointer-events-none absolute left-3.5 top-3.5 h-4 w-4 text-neutral-500" />
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Minimum 6 characters"
                    minLength={6}
                    className="input-mono pl-10"
                    required
                  />
                </div>
              </div>

              <button type="submit" disabled={loading} className="btn-primary w-full mt-2">
                {loading
                  ? 'Please wait...'
                  : authModalMode === 'register'
                  ? pendingConfig
                    ? 'Create Account & Generate Roadmap'
                    : 'Create Account'
                  : pendingConfig
                  ? 'Sign In & Generate Roadmap'
                  : 'Sign In'}
                {!loading && <ArrowRight className="h-4 w-4" />}
              </button>
            </form>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
}
