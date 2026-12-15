import React, { useState, useEffect } from 'react';
import { Code2, CheckCircle2, Eye, EyeOff, Terminal, Play, Check, XCircle, Clock, AlertTriangle } from 'lucide-react';
import { api } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { progressService } from '../services/progressService';

export default function CodingPracticePage({ domain, onProgressChange }) {
  const { user, roadmap } = useAuth();
  const days = roadmap?.days || [];
  const activeDay = days.find((d) => !d.is_completed) || days[0] || null;
  const activeDayNumber = activeDay?.day_number || 1;
  const activeTopic = activeDay?.topic || '';
  const skillLevel = roadmap?.skill_level || 'Intermediate';
  const durationDays = roadmap?.duration_days || 90;

  const [challenges, setChallenges] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [code, setCode] = useState('');
  const [showSolution, setShowSolution] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState('');
  const [checking, setChecking] = useState(false);
  const [checkResult, setCheckResult] = useState(null);
  const [checkError, setCheckError] = useState('');

  useEffect(() => {
    let active = true;
    async function load() {
      setLoading(true);
      try {
        const res = await progressService.getCodingChallenges(domain, Boolean(user), {
          dayNumber: activeDayNumber,
          skillLevel,
          durationDays,
          topic: activeTopic,
        });
        if (!active) return;
        setChallenges(res.items || []);
        if (res.items?.length) {
          setActiveId(res.items[0].id);
          setCode(res.items[0].user_code || res.items[0].starter_code || '');
        }
        setCheckResult(null);
        setCheckError('');
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, [domain, user, activeDayNumber, skillLevel, durationDays, activeTopic]);

  const current = challenges.find((c) => c.id === activeId) || challenges[0];

  const handleSelect = (item) => {
    setActiveId(item.id);
    setCode(item.user_code || item.starter_code || '');
    setShowSolution(false);
    setFeedback('');
    setCheckResult(null);
    setCheckError('');
  };

  const handleCheckCode = async () => {
    if (!current || checking) return;
    setChecking(true);
    setCheckError('');
    try {
      const res = await api.checkCode({
        challenge_id: current.id,
        code,
        domain,
      });
      setCheckResult(res);
    } catch (err) {
      setCheckResult(null);
      setCheckError(
        err?.status === 429 && err?.message
          ? err.message
          : 'Could not run the check. Please try again.'
      );
    } finally {
      setChecking(false);
    }
  };

  const handleMarkSolved = async () => {
    if (!current) return;
    setSaving(true);
    setFeedback('');
    try {
      await progressService.solveCodingChallenge(current.id, code, domain, Boolean(user));
      setChallenges((prev) =>
        prev.map((c) => (c.id === current.id ? { ...c, solved: true, user_code: code } : c))
      );
      setFeedback('Solution recorded and Readiness Score updated.');
      if (onProgressChange) onProgressChange();
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <div className="card-mono p-8 text-xs text-[#5B6670]">Loading coding challenges...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 border-b border-[#C5CCD3] pb-6 sm:flex-row sm:items-center">
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-widest text-slate-700">
            Daily Coding Challenge · {domain}
          </div>
          <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-[#0A0A0A]">
            Coding Practice Arena
          </h1>
        </div>
        <div className="rounded-xl border border-[#C5CCD3] bg-[#F1F3F5] px-4 py-2 text-xs text-slate-700">
          Solved: <span className="font-bold text-[#0A0A0A]">{challenges.filter((c) => c.solved).length}</span> /{' '}
          {challenges.length}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Challenge List */}
        <div className="space-y-2.5 lg:col-span-4">
          {challenges.map((ch, idx) => (
            <button
              key={ch.id}
              onClick={() => handleSelect(ch)}
              className={`w-full rounded-2xl border p-4 text-left transition-all ${
                current?.id === ch.id
                  ? 'border-[#0A0A0A] bg-[#0A0A0A] text-white'
                  : 'border-[#C5CCD3] bg-[#F1F3F5] text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6]'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className={`text-[10px] font-semibold uppercase tracking-wider ${current?.id === ch.id ? 'text-neutral-300' : 'text-[#5B6670]'}`}>
                  {idx === 0 ? "Today's Challenge" : `Challenge 0${idx + 1}`} · {ch.difficulty}
                </span>
                {ch.solved && <CheckCircle2 className={`h-4 w-4 ${current?.id === ch.id ? 'text-white' : 'text-[#0A0A0A]'}`} />}
              </div>
              <div className={`mt-1 text-sm font-semibold ${current?.id === ch.id ? 'text-white' : 'text-[#0A0A0A]'}`}>
                {ch.leetcode_number ? `LeetCode ${ch.leetcode_number} — ${ch.title}` : ch.title}
              </div>
              <div className={`mt-1 text-[11px] ${current?.id === ch.id ? 'text-neutral-300' : 'text-[#5B6670]'}`}>{ch.topic}</div>
            </button>
          ))}
        </div>

        {/* Active Challenge Workspace */}
        {current && (
          <div className="card-mono p-6 lg:col-span-8 space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#C5CCD3] pb-4">
              <div>
                <span className="rounded-md border border-[#C5CCD3] bg-[#DCE6F2] px-2 py-0.5 text-[10px] font-semibold uppercase text-[#0A0A0A]">
                  {current.difficulty}
                </span>
                <h2 className="mt-2 font-display text-xl font-bold text-[#0A0A0A]">
                  {current.leetcode_url ? (
                    <a
                      href={current.leetcode_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="hover:underline"
                    >
                      {current.leetcode_number ? `LeetCode ${current.leetcode_number} — ${current.title}` : current.title}
                    </a>
                  ) : (
                    current.leetcode_number ? `LeetCode ${current.leetcode_number} — ${current.title}` : current.title
                  )}
                </h2>
              </div>
              <button
                onClick={() => setShowSolution((s) => !s)}
                className="btn-secondary py-2 px-3 text-xs"
              >
                {showSolution ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                {showSolution ? 'Hide Reference Approach' : 'Reference Approach'}
              </button>
            </div>

            <p className="text-sm leading-relaxed text-slate-700">{current.prompt}</p>

            {/* Sample Input / Output */}
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div className="rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] p-3.5">
                <div className="text-[10px] font-semibold uppercase tracking-wider text-[#5B6670]">
                  Sample Input
                </div>
                <pre className="mt-1.5 font-mono text-xs text-[#0A0A0A] whitespace-pre-wrap">
                  {current.sample_input}
                </pre>
              </div>
              <div className="rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] p-3.5">
                <div className="text-[10px] font-semibold uppercase tracking-wider text-[#5B6670]">
                  Expected Output
                </div>
                <pre className="mt-1.5 font-mono text-xs text-[#0A0A0A] whitespace-pre-wrap">
                  {current.sample_output}
                </pre>
              </div>
            </div>

            {showSolution && (
              <div className="rounded-xl border border-[#C5CCD3] bg-[#DCE6F2] p-4">
                <div className="mb-2 flex items-center gap-2 text-xs font-semibold text-[#0A0A0A]">
                  <Code2 className="h-4 w-4" /> Optimal Approach &amp; Complexity
                </div>
                <p className="text-xs leading-relaxed text-slate-700">{current.solution_hint}</p>
              </div>
            )}

            {/* Code Editor Scratchpad */}
            <div>
              <div className="mb-2 flex items-center justify-between text-xs text-[#5B6670]">
                <span className="flex items-center gap-1.5 font-medium text-[#0A0A0A]">
                  <Terminal className="h-3.5 w-3.5" /> Solution Scratchpad
                </span>
                <span>{user ? 'Persisted to your account' : 'Saved locally (Guest mode)'}</span>
              </div>
              <textarea
                rows={10}
                value={code}
                onChange={(e) => setCode(e.target.value)}
                onKeyDown={(e) => {
                  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                    e.preventDefault();
                    handleCheckCode();
                  }
                }}
                spellCheck={false}
                className="w-full rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] p-4 font-mono text-xs leading-relaxed text-[#0A0A0A] outline-none focus:border-[#0A0A0A] focus:bg-[#F1F3F5] focus:ring-2 focus:ring-[#0A0A0A]/15"
              />
            </div>

            {(checking || checkError || checkResult) && (
              <div
                role="status"
                aria-live="polite"
                aria-label="Code test results"
                className="rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] p-4 space-y-3"
              >
                {checking && (
                  <div className="flex items-center gap-2 text-xs font-medium text-[#0A0A0A]">
                    <Clock className="h-4 w-4 animate-pulse text-[#5B6670]" />
                    Running tests...
                  </div>
                )}

                {!checking && checkError && (
                  <div className="flex items-center gap-2 text-xs font-medium text-red-700">
                    <XCircle className="h-4 w-4 shrink-0" />
                    <span>{checkError}</span>
                  </div>
                )}

                {!checking && !checkError && checkResult && checkResult.status === 'unsupported' && (
                  <div className="flex items-center gap-2 text-xs font-medium text-slate-700">
                    <AlertTriangle className="h-4 w-4 shrink-0 text-amber-600" />
                    <span>{checkResult.message || 'Auto-check is not available for this challenge'}</span>
                  </div>
                )}

                {!checking && !checkError && checkResult && checkResult.status === 'timeout' && (
                  <div className="space-y-1">
                    <div className="flex items-center gap-2 text-xs font-bold text-red-700">
                      <Clock className="h-4 w-4 shrink-0" />
                      <span>Time limit exceeded</span>
                    </div>
                    <p className="text-xs text-slate-700">
                      {checkResult.message || 'Execution timed out. Check for infinite loops.'}
                    </p>
                  </div>
                )}

                {!checking &&
                  !checkError &&
                  checkResult &&
                  (checkResult.status === 'compile_error' || checkResult.status === 'runtime_error') && (
                    <div className="space-y-1.5">
                      <div className="flex items-center gap-2 text-xs font-bold text-red-700">
                        <XCircle className="h-4 w-4 shrink-0" />
                        <span>
                          {checkResult.status === 'compile_error' ? 'Syntax Error' : 'Runtime Error'}
                          {checkResult.error?.line ? ` (Line ${checkResult.error.line})` : ''}
                        </span>
                      </div>
                      <pre className="rounded-lg border border-red-200 bg-[#F1F3F5] p-2.5 font-mono text-[11px] text-red-900 whitespace-pre-wrap break-words">
                        {checkResult.error?.message || checkResult.message || 'Execution failed.'}
                      </pre>
                    </div>
                  )}

                {!checking && !checkError && checkResult && checkResult.status === 'ok' && (
                  <>
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div
                        className={`flex items-center gap-2 text-xs font-bold ${
                          checkResult.passed_count === checkResult.total_count
                            ? 'text-emerald-700'
                            : checkResult.passed_count > 0
                            ? 'text-amber-700'
                            : 'text-red-700'
                        }`}
                      >
                        {checkResult.passed_count === checkResult.total_count ? (
                          <CheckCircle2 className="h-4 w-4 shrink-0" />
                        ) : (
                          <AlertTriangle className="h-4 w-4 shrink-0" />
                        )}
                        <span>
                          {checkResult.passed_count === checkResult.total_count
                            ? `All tests passed (${checkResult.passed_count}/${checkResult.total_count})`
                            : `${checkResult.passed_count} of ${checkResult.total_count} tests passed`}
                        </span>
                      </div>
                      {typeof checkResult.runtime_ms === 'number' && (
                        <span className="text-[11px] font-mono text-[#5B6670]">
                          {checkResult.runtime_ms} ms
                        </span>
                      )}
                    </div>

                    <ul className="space-y-2">
                      {(checkResult.results || []).map((item, idx) => (
                        <li
                          key={`${item.name}-${idx}`}
                          className="rounded-lg border border-[#C5CCD3] bg-[#F1F3F5] p-3 text-xs"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="flex items-center gap-2 font-semibold text-[#0A0A0A]">
                              {item.passed ? (
                                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600 shrink-0" />
                              ) : (
                                <XCircle className="h-3.5 w-3.5 text-red-600 shrink-0" />
                              )}
                              {item.hidden
                                ? `${item.name}: ${item.passed ? 'passed' : 'failed'}`
                                : item.name}
                            </span>
                            <span className="font-mono text-[11px] text-[#5B6670]">
                              {item.runtime_ms ?? 0} ms
                            </span>
                          </div>

                          {!item.passed && !item.hidden && (
                            <div className="mt-2 space-y-1 border-t border-[#C5CCD3] pt-2 font-mono text-[11px] text-slate-700">
                              <div>
                                <span className="font-semibold text-[#0A0A0A]">Input: </span>
                                <span className="break-words">{item.input}</span>
                              </div>
                              <div>
                                <span className="font-semibold text-[#0A0A0A]">Expected: </span>
                                <span className="break-words">{item.expected}</span>
                              </div>
                              <div>
                                <span className="font-semibold text-red-700">Actual: </span>
                                <span className="text-red-900 break-words">{item.actual}</span>
                              </div>
                            </div>
                          )}

                          {!item.passed && item.hidden && item.error?.message && (
                            <div className="mt-1.5 font-mono text-[11px] text-red-800">
                              {item.error.line ? `Line ${item.error.line}: ` : ''}
                              {item.error.message}
                            </div>
                          )}
                        </li>
                      ))}
                    </ul>
                  </>
                )}
              </div>
            )}

            {feedback && (
              <div className="rounded-xl border border-[#C5CCD3] bg-[#DCE6F2] px-4 py-2.5 text-xs font-medium text-[#0A0A0A]">
                {feedback}
              </div>
            )}

            <div className="flex flex-wrap items-center justify-end gap-3">
              <button
                type="button"
                onClick={handleCheckCode}
                disabled={checking || saving}
                aria-label="Check code against test cases"
                className="btn-secondary text-xs"
              >
                <Check className="h-3.5 w-3.5" />
                {checking ? 'Running tests...' : 'Check'}
              </button>
              <button onClick={handleMarkSolved} disabled={saving} className="btn-primary text-xs">
                <Play className="h-3.5 w-3.5" />
                {saving ? 'Saving...' : current.solved ? 'Update Saved Solution ✓' : 'Submit & Mark Solved'}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
