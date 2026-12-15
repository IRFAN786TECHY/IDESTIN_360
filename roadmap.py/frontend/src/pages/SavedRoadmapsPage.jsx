import React from 'react';
import { Check, Layers, Plus, ArrowRight } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useRouter } from '../context/RouterContext';
import RegisteredOnlyGuard from '../components/RegisteredOnlyGuard';

export default function SavedRoadmapsPage({ onNavigate }) {
  const { user, allRoadmaps, activateRoadmap } = useAuth();
  const { navigate } = useRouter();

  if (!user) {
    return (
      <RegisteredOnlyGuard
        title="Saved Roadmaps Require an Account"
        description="As a guest, your current roadmap is saved in this browser. Create a free account or sign in to store and switch between multiple roadmaps across devices."
        onBack={() => onNavigate('overview')}
      />
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 border-b border-[#C5CCD3] pb-6 sm:flex-row sm:items-center">
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-widest text-slate-700">
            Account Library
          </div>
          <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-[#0A0A0A]">
            Saved Roadmaps ({allRoadmaps.length})
          </h1>
          <p className="mt-1 text-xs text-slate-600">
            Switch between your saved placement tracks without losing any progress.
          </p>
        </div>
        <button
          type="button"
          onClick={() => navigate('/#generator')}
          className="btn-primary text-xs self-start sm:self-auto"
        >
          <Plus className="h-3.5 w-3.5" />
          Generate New Roadmap
        </button>
      </div>

      {allRoadmaps.length === 0 ? (
        <div className="card-mono p-10 text-center">
          <Layers className="mx-auto h-8 w-8 text-[#5B6670]" />
          <p className="mt-3 text-sm font-semibold text-[#0A0A0A]">No saved roadmaps yet</p>
          <p className="mt-1 text-xs text-[#5B6670]">
            Generate your first personalized roadmap to start tracking daily progress.
          </p>
          <button
            type="button"
            onClick={() => navigate('/#generator')}
            className="btn-primary mt-5 text-xs"
          >
            Create Roadmap <ArrowRight className="h-3.5 w-3.5" />
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {allRoadmaps.map((rm) => {
            const pct = rm.duration_days ? Math.round((rm.completed_days / rm.duration_days) * 100) : 0;
            return (
              <div
                key={rm.id}
                className={`rounded-2xl border p-5 transition-all ${
                  rm.is_active
                    ? 'border-[#0A0A0A] bg-[#F1F3F5] shadow-sm'
                    : 'border-[#C5CCD3] bg-[#F1F3F5] hover:border-[#0A0A0A]'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-display text-sm font-bold text-[#0A0A0A]">{rm.domain}</span>
                  {rm.is_active && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-[#0A0A0A] px-2.5 py-0.5 text-[10px] font-bold text-white">
                      <Check className="h-3 w-3" /> Active
                    </span>
                  )}
                </div>

                <div className="mt-2 text-xs text-[#5B6670]">
                  {rm.duration_days} Days · {rm.skill_level} · {rm.daily_hours}/day{rm.degree ? ` · ${rm.degree}` : ''}
                </div>

                <div className="mt-4">
                  <div className="mb-1.5 flex items-center justify-between text-[11px] text-slate-700">
                    <span>Progress</span>
                    <span>
                      {rm.completed_days}/{rm.duration_days} days ({pct}%)
                    </span>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-[#D9DEE3] border border-[#C5CCD3]">
                    <div className="h-full rounded-full bg-[#0A0A0A]" style={{ width: `${pct}%` }} />
                  </div>
                </div>

                <div className="mt-5 flex items-center justify-between border-t border-[#C5CCD3] pt-3">
                  <span className="text-[11px] text-[#5B6670]">
                    {new Date(rm.created_at).toLocaleDateString()}
                  </span>
                  {rm.is_active ? (
                    <button
                      type="button"
                      onClick={() => onNavigate('roadmap')}
                      className="text-xs font-semibold text-[#0A0A0A] underline-offset-4 hover:underline"
                    >
                      Open Track →
                    </button>
                  ) : (
                    <button
                      type="button"
                      onClick={async () => {
                        await activateRoadmap(rm.id);
                        onNavigate('overview');
                      }}
                      className="rounded-lg bg-[#0A0A0A] px-3 py-1.5 text-[11px] font-bold text-white hover:bg-neutral-800"
                    >
                      Activate
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
