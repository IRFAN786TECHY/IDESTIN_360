import React, { useState } from 'react';
import { Mail, ArrowRight, CheckCircle2 } from 'lucide-react';
import AuthLayout from '../components/AuthLayout';
import { api } from '../api/client';
import { useRouter } from '../context/RouterContext';

const EMAIL_RE = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/;

export default function ForgotPasswordPage() {
  const { navigate } = useRouter();

  const [email, setEmail] = useState('');
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (!EMAIL_RE.test(email.trim())) {
      setError('Please enter a valid email address.');
      return;
    }

    setSubmitting(true);
    try {
      const res = await api.forgotPassword({ email: email.trim() });
      setResult(res);
    } catch (err) {
      setError(err.message || 'Unable to process reset request right now.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthLayout
      title="Reset Password"
      subtitle="Enter your registered email address to request password reset instructions."
    >
      {result ? (
        <div className="space-y-5">
          <div className="rounded-2xl border border-[#C5CCD3] bg-[#E6E9ED] p-5 text-xs leading-relaxed text-[#0A0A0A]">
            <div className="mb-2 flex items-center gap-2 font-semibold text-[#0A0A0A]">
              <CheckCircle2 className="h-4 w-4 text-[#0A0A0A]" />
              Request Processed
            </div>
            <p>{result.message}</p>
          </div>
          <button
            type="button"
            onClick={() => navigate('/signin')}
            className="btn-primary w-full text-xs"
          >
            Return to Sign In
          </button>
        </div>
      ) : (
        <form onSubmit={handleSubmit} noValidate className="space-y-4">
          {error && (
            <div
              role="alert"
              className="rounded-xl border border-red-400 bg-red-50 px-4 py-3 text-xs font-medium text-red-900"
            >
              {error}
            </div>
          )}

          <div>
            <label htmlFor="forgot-email" className="mb-1.5 block text-xs font-medium text-[#0A0A0A]">
              Email Address
            </label>
            <div className="relative">
              <Mail className="pointer-events-none absolute left-3.5 top-3.5 h-4 w-4 text-[#5B6670]" />
              <input
                id="forgot-email"
                type="email"
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="student@university.edu"
                className="input-mono pl-10"
                required
              />
            </div>
          </div>

          <button type="submit" disabled={submitting} className="btn-primary w-full">
            {submitting ? 'Submitting...' : 'Send Reset Instructions'}
            {!submitting && <ArrowRight className="h-4 w-4" />}
          </button>

          <div className="pt-2 text-center text-xs text-slate-600">
            Remembered your password?{' '}
            <button
              type="button"
              onClick={() => navigate('/signin')}
              className="font-semibold text-[#0A0A0A] underline-offset-4 hover:underline"
            >
              Sign In
            </button>
          </div>
        </form>
      )}
    </AuthLayout>
  );
}
