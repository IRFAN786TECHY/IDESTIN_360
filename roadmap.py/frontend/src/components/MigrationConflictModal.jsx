import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { GitMerge, Layers, RefreshCw, ShieldCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function MigrationConflictModal() {
  const { migrationConflict, resolveMigrationConflict } = useAuth();
  const [resolving, setResolving] = useState(false);
  const [error, setError] = useState('');

  if (!migrationConflict) return null;

  const { existing_roadmap: existing, guest_roadmap_summary: guest } = migrationConflict;

  const handleResolve = async (strategy) => {
    setError('');
    setResolving(true);
    try {
      await resolveMigrationConflict(strategy);
    } catch (err) {
      setError(err.message || 'Failed to sync your guest progress. Please try again.');
    } finally {
      setResolving(false);
    }
  };

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4" role="dialog" aria-modal="true">
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm"
        />

        <motion.div
          initial={{ opacity: 0, y: 12, scale: 0.98 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          className="relative z-10 w-full max-w-lg rounded-3xl border border-[#C5CCD3] bg-[#F1F3F5] p-7 shadow-2xl"
        >
          <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-2xl border border-[#C5CCD3] bg-[#DCE6F2]">
            <GitMerge className="h-5 w-5 text-[#0A0A0A]" />
          </div>

          <h2 className="font-display text-xl font-bold text-[#0A0A0A]">
            Existing Saved Roadmap Found
          </h2>
          <p className="mt-2 text-xs leading-relaxed text-slate-700">
            Your account already has a saved roadmap, and you also created a guest roadmap in this browser. Choose how you want to combine them—completed days and quiz scores are always preserved.
          </p>

          <div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2">
            {existing && (
              <div className="rounded-2xl border border-[#C5CCD3] bg-[#E6E9ED] p-4">
                <div className="text-[10px] font-semibold uppercase tracking-widest text-[#5B6670]">
                  Account Roadmap
                </div>
                <div className="mt-1 text-sm font-bold text-[#0A0A0A]">{existing.domain}</div>
                <div className="mt-1 text-xs text-[#5B6670]">
                  {existing.duration_days} Days · {existing.skill_level}
                </div>
                <div className="mt-2 text-xs font-medium text-[#0A0A0A]">
                  {existing.completed_days}/{existing.duration_days} completed
                </div>
              </div>
            )}

            {guest && (
              <div className="rounded-2xl border border-[#0A0A0A] bg-[#DCE6F2] p-4">
                <div className="text-[10px] font-semibold uppercase tracking-widest text-[#5B6670]">
                  Guest Roadmap (This Browser)
                </div>
                <div className="mt-1 text-sm font-bold text-[#0A0A0A]">{guest.domain}</div>
                <div className="mt-1 text-xs text-[#5B6670]">
                  {guest.duration_days} Days · {guest.skill_level}
                </div>
                <div className="mt-2 text-xs font-medium text-[#0A0A0A]">
                  {guest.completed_days}/{guest.duration_days} completed
                </div>
              </div>
            )}
          </div>

          {error && (
            <div className="mt-4 rounded-xl border border-red-400 bg-red-50 px-3.5 py-2.5 text-xs text-red-900">
              {error}
            </div>
          )}

          <div className="mt-6 space-y-2.5">
            <button
              type="button"
              disabled={resolving}
              onClick={() => handleResolve('keep_both')}
              className="btn-primary w-full justify-start px-4 py-3 text-xs"
            >
              <Layers className="h-4 w-4 shrink-0" />
              <div className="text-left">
                <div className="font-bold">Keep Both Roadmaps</div>
                <div className="text-[10px] font-normal text-neutral-300">
                  Save the guest roadmap alongside your existing roadmaps and merge all progress
                </div>
              </div>
            </button>

            <button
              type="button"
              disabled={resolving}
              onClick={() => handleResolve('replace')}
              className="btn-secondary w-full justify-start px-4 py-3 text-xs"
            >
              <RefreshCw className="h-4 w-4 shrink-0" />
              <div className="text-left">
                <div className="font-semibold">Replace Active Roadmap</div>
                <div className="text-[10px] text-[#5B6670]">
                  Make the guest roadmap active (merges completed days if on the same track)
                </div>
              </div>
            </button>

            <button
              type="button"
              disabled={resolving}
              onClick={() => handleResolve('merge_progress_only')}
              className="btn-secondary w-full justify-start px-4 py-3 text-xs"
            >
              <ShieldCheck className="h-4 w-4 shrink-0" />
              <div className="text-left">
                <div className="font-semibold">Keep Existing Roadmap &amp; Merge Quiz/Practice Progress</div>
                <div className="text-[10px] text-[#5B6670]">
                  Discard the guest roadmap layout while saving your quiz scores &amp; practice
                </div>
              </div>
            </button>
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}
