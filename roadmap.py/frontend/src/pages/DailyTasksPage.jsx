import React, { useState } from 'react';
import {
  CheckCircle2,
  Circle,
  BookOpen,
  Code2,
  HelpCircle,
  ClipboardCheck,
  ExternalLink,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';

export default function DailyTasksPage({ roadmap, onToggleDay }) {
  const days = roadmap?.days || [];
  const defaultDay = days.find((d) => !d.is_completed)?.day_number || 1;
  const [selectedDayNum, setSelectedDayNum] = useState(defaultDay);

  if (!roadmap || days.length === 0) return null;

  const activeDay = days.find((d) => d.day_number === selectedDayNum) || days[0];

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 border-b border-[#C5CCD3] pb-6 sm:flex-row sm:items-center">
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-widest text-slate-700">
            Focused Execution
          </div>
          <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-[#0A0A0A]">
            Daily Learning Tasks
          </h1>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setSelectedDayNum(Math.max(1, activeDay.day_number - 1))}
            disabled={activeDay.day_number <= 1}
            className="btn-secondary px-3 py-2 text-xs"
          >
            <ChevronLeft className="h-4 w-4" /> Prev Day
          </button>
          <select
            value={activeDay.day_number}
            onChange={(e) => setSelectedDayNum(Number(e.target.value))}
            className="rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] px-3 py-2 text-xs font-semibold text-[#0A0A0A] outline-none focus:border-[#0A0A0A]"
          >
            {days.map((d) => (
              <option key={d.day_number} value={d.day_number}>
                Day {d.day_number} {d.is_completed ? '✓' : ''} — {d.topic}
              </option>
            ))}
          </select>
          <button
            onClick={() => setSelectedDayNum(Math.min(days.length, activeDay.day_number + 1))}
            disabled={activeDay.day_number >= days.length}
            className="btn-secondary px-3 py-2 text-xs"
          >
            Next Day <ChevronRight className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Active Day Workspace */}
      <div className="card-mono p-6 sm:p-8">
        <div className="flex flex-col justify-between gap-4 border-b border-[#C5CCD3] pb-6 sm:flex-row sm:items-center">
          <div>
            <div className="text-[11px] font-semibold uppercase tracking-widest text-[#5B6670]">
              PHASE 0{activeDay.phase_number} · {activeDay.phase_name} · {activeDay.estimated_hours}
            </div>
            <h2 className="mt-1 font-display text-2xl font-bold text-[#0A0A0A]">
              Day {activeDay.day_number}: {activeDay.topic}
            </h2>
          </div>

          <button
            onClick={() => onToggleDay(activeDay.day_number, !activeDay.is_completed)}
            className={activeDay.is_completed ? 'btn-secondary' : 'btn-primary'}
          >
            {activeDay.is_completed ? (
              <>
                <CheckCircle2 className="h-4 w-4" /> Completed
              </>
            ) : (
              <>
                <Circle className="h-4 w-4" /> Mark as Completed
              </>
            )}
          </button>
        </div>

        <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* Objectives */}
          <div className="rounded-2xl border border-[#C5CCD3] bg-[#E6E9ED] p-5">
            <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0A0A0A]">
              <BookOpen className="h-4 w-4 text-[#0A0A0A]" /> Learning Objectives
            </div>
            <ul className="space-y-2.5">
              {(activeDay.objectives || []).map((obj, idx) => (
                <li key={idx} className="flex items-start gap-2.5 text-sm text-slate-700">
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-[#0A0A0A]" />
                  <span>{obj}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Coding Exercises */}
          <div className="rounded-2xl border border-[#C5CCD3] bg-[#E6E9ED] p-5">
            <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0A0A0A]">
              <Code2 className="h-4 w-4 text-[#0A0A0A]" /> Practical Coding Exercises
            </div>
            <div className="space-y-2.5">
              {(activeDay.coding_exercises || []).map((ex, idx) => (
                <div key={idx} className="rounded-xl border border-[#C5CCD3] bg-[#F1F3F5] px-4 py-3 text-sm text-[#0A0A0A]">
                  {ex}
                </div>
              ))}
            </div>
          </div>

          {/* Interview Prep */}
          <div className="rounded-2xl border border-[#C5CCD3] bg-[#E6E9ED] p-5">
            <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0A0A0A]">
              <HelpCircle className="h-4 w-4 text-[#0A0A0A]" /> Interview Preparation Questions
            </div>
            <div className="space-y-2.5">
              {(activeDay.interview_questions || []).map((q, idx) => (
                <div key={idx} className="rounded-xl border border-[#C5CCD3] bg-[#F1F3F5] px-4 py-3 text-sm text-[#0A0A0A]">
                  {q}
                </div>
              ))}
            </div>
          </div>

          {/* Mini Assignment + Resources */}
          <div className="space-y-4">
            <div className="rounded-2xl border border-[#C5CCD3] bg-[#E6E9ED] p-5">
              <div className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0A0A0A]">
                <ClipboardCheck className="h-4 w-4 text-[#0A0A0A]" /> Mini Assignment
              </div>
              <p className="text-sm leading-relaxed text-slate-700">{activeDay.mini_assignment}</p>
            </div>

            <div className="rounded-2xl border border-[#C5CCD3] bg-[#E6E9ED] p-5">
              <div className="mb-3 text-xs font-semibold uppercase tracking-wider text-[#0A0A0A]">
                Recommended Resources
              </div>
              <div className="space-y-2">
                {(activeDay.resources || []).map((r, idx) => (
                  <a
                    key={idx}
                    href={r.url}
                    target="_blank"
                    rel="noreferrer"
                    className="flex items-center justify-between rounded-xl border border-[#C5CCD3] bg-[#F1F3F5] px-3.5 py-2.5 text-xs text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6]"
                  >
                    <span>{r.title}</span>
                    <ExternalLink className="h-3.5 w-3.5 text-[#5B6670]" />
                  </a>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
