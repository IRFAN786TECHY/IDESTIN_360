import React, { useState, useEffect } from 'react';
import { CheckCircle2, Circle, FileText, Sparkles, Save, Copy, Check } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { progressService } from '../services/progressService';

export default function ResumeBuilderPage({ domain, onProgressChange }) {
  const { user } = useAuth();
  const isAuth = Boolean(user);
  const [checklist, setChecklist] = useState([]);
  const [bullets, setBullets] = useState([]);
  const [actionVerb, setActionVerb] = useState('Architected');
  const [whatBuilt, setWhatBuilt] = useState('');
  const [techUsed, setTechUsed] = useState('');
  const [impactMetric, setImpactMetric] = useState('');
  const [copiedIdx, setCopiedIdx] = useState(null);
  const [savingBullets, setSavingBullets] = useState(false);

  useEffect(() => {
    let active = true;
    async function load() {
      const res = await progressService.getResumeChecklist(isAuth);
      if (!active) return;
      setChecklist(res.items || []);
      setBullets(res.bullets || []);
    }
    load();
    return () => {
      active = false;
    };
  }, [isAuth]);

  const handleToggleItem = async (id) => {
    await progressService.toggleResumeItem(id, isAuth);
    setChecklist((prev) => prev.map((it) => (it.id === id ? { ...it, checked: !it.checked } : it)));
    if (onProgressChange) onProgressChange();
  };

  const handleAddBullet = async (e) => {
    e.preventDefault();
    if (!whatBuilt.trim()) return;
    const text = `${actionVerb} ${whatBuilt.trim()}${techUsed.trim() ? ` using ${techUsed.trim()}` : ''}${
      impactMetric.trim() ? `, ${impactMetric.trim()}` : ''
    }.`;
    const next = [text, ...bullets];
    setSavingBullets(true);
    try {
      await progressService.saveResumeBullets(next, isAuth);
      setBullets(next);
      setWhatBuilt('');
      setTechUsed('');
      setImpactMetric('');
    } finally {
      setSavingBullets(false);
    }
  };

  const handleRemoveBullet = async (idx) => {
    const next = bullets.filter((_, i) => i !== idx);
    await progressService.saveResumeBullets(next, isAuth);
    setBullets(next);
  };

  const handleCopy = (text, idx) => {
    navigator.clipboard.writeText(text);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 1500);
  };

  const doneCount = checklist.filter((c) => c.checked).length;
  const pct = checklist.length ? Math.round((doneCount / checklist.length) * 100) : 0;

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 border-b border-[#C5CCD3] pb-6 sm:flex-row sm:items-center">
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-widest text-slate-700">
            ATS Optimization · {domain}
          </div>
          <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-[#0A0A0A]">
            Resume Preparation Checklist &amp; Bullet Builder
          </h1>
        </div>
        <div className="rounded-xl border border-[#C5CCD3] bg-[#F1F3F5] px-4 py-2 text-xs text-slate-700">
          Checklist Score: <span className="font-bold text-[#0A0A0A]">{pct}%</span> ({doneCount}/{checklist.length})
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* ATS Checklist */}
        <div className="card-mono p-6 lg:col-span-6 space-y-4">
          <div className="flex items-center gap-2">
            <FileText className="h-4 w-4 text-[#0A0A0A]" />
            <h2 className="text-sm font-semibold text-[#0A0A0A]">Resume Preparation Checklist</h2>
          </div>

          <div className="space-y-2.5">
            {checklist.map((item) => (
              <button
                key={item.id}
                onClick={() => handleToggleItem(item.id)}
                className="flex w-full items-start gap-3 rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] p-3.5 text-left transition-colors hover:border-[#0A0A0A] hover:bg-[#DDE1E6]"
              >
                {item.checked ? (
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#0A0A0A]" />
                ) : (
                  <Circle className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
                )}
                <div>
                  <div className={`text-xs font-semibold ${item.checked ? 'text-slate-700' : 'text-[#0A0A0A]'}`}>
                    {item.title}
                  </div>
                  <div className="mt-0.5 text-[11px] text-[#5B6670]">
                    {item.category} · {item.detail}
                  </div>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Impact Bullet Builder */}
        <div className="card-mono p-6 lg:col-span-6 space-y-5">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-[#0A0A0A]" />
            <h2 className="text-sm font-semibold text-[#0A0A0A]">XYZ Impact Bullet Builder</h2>
          </div>

          <form onSubmit={handleAddBullet} className="space-y-3">
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-[11px] text-[#5B6670]">Action Verb</label>
                <select
                  value={actionVerb}
                  onChange={(e) => setActionVerb(e.target.value)}
                  className="input-mono py-2 text-xs"
                >
                  {['Architected', 'Engineered', 'Optimized', 'Automated', 'Deployed', 'Reduced', 'Designed'].map(
                    (v) => (
                      <option key={v} value={v}>
                        {v}
                      </option>
                    )
                  )}
                </select>
              </div>
              <div>
                <label className="mb-1 block text-[11px] text-[#5B6670]">Tech Stack</label>
                <input
                  type="text"
                  value={techUsed}
                  onChange={(e) => setTechUsed(e.target.value)}
                  placeholder="FastAPI, React, PostgreSQL"
                  className="input-mono py-2 text-xs"
                />
              </div>
            </div>

            <div>
              <label className="mb-1 block text-[11px] text-[#5B6670]">What You Built / Solved</label>
              <input
                type="text"
                value={whatBuilt}
                onChange={(e) => setWhatBuilt(e.target.value)}
                placeholder="a real-time placement analytics API"
                className="input-mono py-2 text-xs"
                required
              />
            </div>

            <div>
              <label className="mb-1 block text-[11px] text-[#5B6670]">Quantified Outcome</label>
              <input
                type="text"
                value={impactMetric}
                onChange={(e) => setImpactMetric(e.target.value)}
                placeholder="reducing query latency by 42% across 10k rows"
                className="input-mono py-2 text-xs"
              />
            </div>

            <button type="submit" disabled={savingBullets} className="btn-primary w-full py-2.5 text-xs">
              <Save className="h-3.5 w-3.5" /> Generate &amp; Save Resume Bullet
            </button>
          </form>

          <div className="space-y-2.5 border-t border-[#C5CCD3] pt-4">
            <div className="text-[11px] font-semibold uppercase tracking-wider text-[#5B6670]">
              Saved Resume Bullets ({bullets.length})
            </div>
            {bullets.length === 0 ? (
              <p className="text-xs text-[#5B6670]">Build your first quantified resume bullet above.</p>
            ) : (
              bullets.map((b, idx) => (
                <div
                  key={idx}
                  className="flex items-start justify-between gap-3 rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] p-3 text-xs text-[#0A0A0A]"
                >
                  <span>• {b}</span>
                  <div className="flex shrink-0 gap-1.5">
                    <button
                      onClick={() => handleCopy(b, idx)}
                      className="rounded border border-[#C5CCD3] bg-[#F1F3F5] p-1 text-[#5B6670] hover:bg-[#DDE1E6] hover:text-[#0A0A0A]"
                      title="Copy"
                    >
                      {copiedIdx === idx ? <Check className="h-3 w-3" /> : <Copy className="h-3 w-3" />}
                    </button>
                    <button
                      onClick={() => handleRemoveBullet(idx)}
                      className="rounded border border-[#C5CCD3] bg-[#F1F3F5] px-1.5 py-0.5 text-[10px] text-[#5B6670] hover:bg-[#DDE1E6] hover:text-[#0A0A0A]"
                    >
                      ×
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
