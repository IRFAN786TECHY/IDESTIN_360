import React, { useState, useEffect } from 'react';
import { FolderGit2, Layers, CheckCircle2, Sparkles } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { progressService } from '../services/progressService';

const STATUS_OPTIONS = ['Not Started', 'In Progress', 'Completed'];

export default function ProjectsPage({ domain, onProgressChange }) {
  const { user } = useAuth();
  const isAuth = Boolean(user);
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      try {
        const res = await progressService.getProjects(domain, isAuth);
        if (active) setProjects(res.items || []);
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, [domain, isAuth]);

  const handleStatusChange = async (projectId, status) => {
    await progressService.updateProjectStatus(projectId, status, isAuth);
    setProjects((prev) => prev.map((p) => (p.id === projectId ? { ...p, status } : p)));
    if (onProgressChange) onProgressChange();
  };

  if (loading) {
    return <div className="card-mono p-8 text-xs text-slate-600">Loading domain project suggestions...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 border-b border-[#C5CCD3] pb-6 sm:flex-row sm:items-center">
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-widest text-slate-700">
            Portfolio Engineering · {domain}
          </div>
          <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-[#0A0A0A]">
            Domain Project Suggestions
          </h1>
          <p className="mt-1 text-xs text-slate-700">
            High-impact capstone projects tailored for {domain} campus placements.
          </p>
        </div>
        <div className="rounded-xl border border-[#C5CCD3] bg-[#F1F3F5] px-4 py-2 text-xs text-slate-700">
          Completed:{' '}
          <span className="font-bold text-[#0A0A0A]">
            {projects.filter((p) => p.status === 'Completed').length}
          </span>{' '}
          / {projects.length}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        {projects.map((proj) => (
          <div key={proj.id} className="card-mono flex flex-col justify-between p-6">
            <div>
              <div className="flex items-start justify-between gap-3">
                <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-wider text-[#5B6670]">
                  <FolderGit2 className="h-3.5 w-3.5 text-[#0A0A0A]" />
                  <span>{proj.tier}</span>
                </div>
                {proj.status === 'Completed' && <CheckCircle2 className="h-4 w-4 text-[#0A0A0A]" />}
              </div>

              <h2 className="mt-2 font-display text-lg font-bold text-[#0A0A0A]">{proj.title}</h2>
              <p className="mt-2 text-xs leading-relaxed text-[#5B6670]">{proj.description}</p>

              {/* Tech Stack */}
              <div className="mt-4 flex flex-wrap gap-1.5">
                {(proj.tech_stack || []).map((tech) => (
                  <span
                    key={tech}
                    className="rounded-md border border-[#C5CCD3] bg-[#E6E9ED] px-2.5 py-1 text-[11px] font-medium text-[#0A0A0A]"
                  >
                    {tech}
                  </span>
                ))}
              </div>

              {/* Key Deliverables */}
              <div className="mt-4 rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] p-4">
                <div className="mb-2 flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-700">
                  <Layers className="h-3.5 w-3.5 text-[#0A0A0A]" /> Architecture &amp; Deliverables
                </div>
                <ul className="space-y-1.5">
                  {(proj.deliverables || []).map((del, i) => (
                    <li key={i} className="flex items-start gap-2 text-xs text-slate-700">
                      <span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-[#0A0A0A]" />
                      <span>{del}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Resume Impact Bullet */}
              {proj.resume_bullet && (
                <div className="mt-3 rounded-xl border border-[#C5CCD3] bg-[#DCE6F2] p-3.5">
                  <div className="mb-1 flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-wider text-slate-700">
                    <Sparkles className="h-3 w-3 text-[#0A0A0A]" /> Sample Resume Bullet
                  </div>
                  <p className="text-xs italic text-[#0A0A0A]">“{proj.resume_bullet}”</p>
                </div>
              )}
            </div>

            <div className="mt-5 flex items-center justify-between border-t border-[#C5CCD3] pt-4">
              <span className="text-[11px] font-medium text-[#5B6670]">Build Status</span>
              <div className="flex gap-1.5">
                {STATUS_OPTIONS.map((st) => (
                  <button
                    key={st}
                    onClick={() => handleStatusChange(proj.id, st)}
                    className={`rounded-lg px-2.5 py-1 text-[11px] font-semibold transition-colors ${
                      proj.status === st
                        ? 'bg-[#0A0A0A] text-white'
                        : 'border border-[#C5CCD3] bg-[#E6E9ED] text-slate-700 hover:border-[#0A0A0A] hover:bg-[#DDE1E6] hover:text-[#0A0A0A]'
                    }`}
                  >
                    {st}
                  </button>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
