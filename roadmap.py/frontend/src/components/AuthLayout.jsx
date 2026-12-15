import React from 'react';
import { ArrowLeft } from 'lucide-react';
import { useRouter } from '../context/RouterContext';
import PhoenixBackdrop from './PhoenixBackdrop';

export default function AuthLayout({ title, subtitle, decorativeTheme = false, children }) {
  const { navigate } = useRouter();

  return (
    <div
      className={`min-h-screen ${
        decorativeTheme ? 'auth-phoenix-bg' : 'bg-grid-mono'
      } text-[#0A0A0A] flex flex-col justify-between px-4 py-8 sm:px-6`}
    >
      {decorativeTheme && <PhoenixBackdrop />}

      {/* Top Bar */}
      <div className="relative z-10 mx-auto flex w-full max-w-5xl items-center justify-between">
        <button
          type="button"
          onClick={() => navigate('/')}
          className="flex items-center gap-2.5 text-left group"
        >
          <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-[#0A0A0A] bg-[#0A0A0A] text-white font-display text-[11px] font-extrabold">
            360
          </div>
          <span className="font-display text-sm font-extrabold tracking-widest text-[#0A0A0A]">
            IDESTIN 360
          </span>
        </button>

        <button
          type="button"
          onClick={() => navigate('/')}
          className="inline-flex items-center gap-1.5 rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] px-3.5 py-2 text-xs font-medium text-[#0A0A0A] transition-colors hover:border-[#0A0A0A] hover:bg-[#DDE1E6]"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Home
        </button>
      </div>

      {/* Card */}
      <main className="relative z-10 mx-auto my-10 w-full max-w-md rounded-3xl border border-[#C5CCD3] bg-[#F1F3F5] p-7 shadow-2xl sm:p-9">
        <div className="mb-6">
          <h1 className="font-display text-2xl font-bold tracking-tight text-[#0A0A0A]">{title}</h1>
          {subtitle && <p className="mt-1.5 text-xs leading-relaxed text-[#5B6670]">{subtitle}</p>}
        </div>
        {children}
      </main>

      <footer className="relative z-10 mx-auto w-full max-w-5xl text-center text-[11px] text-slate-700">
        Guest progress on this device is automatically preserved and synced when you sign in.
      </footer>
    </div>
  );
}
