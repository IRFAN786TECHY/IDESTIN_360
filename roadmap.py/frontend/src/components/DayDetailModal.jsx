import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  X,
  CheckCircle2,
  Circle,
  BookOpen,
  Code2,
  HelpCircle,
  ClipboardCheck,
  ExternalLink,
  Clock,
  ChevronLeft,
  ChevronRight,
  Save,
} from 'lucide-react';

export default function DayDetailModal({
  day,
  totalDays,
  onClose,
  onToggleComplete,
  onNavigateDay,
}) {
  const [notes, setNotes] = useState(day?.user_notes || '');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    setNotes(day?.user_notes || '');
  }, [day]);

  if (!day) return null;

  const handleCompleteToggle = async () => {
    setSaving(true);
    try {
      await onToggleComplete(day.day_number, !day.is_completed, notes);
    } finally {
      setSaving(false);
    }
  };

  const handleSaveNotes = async () => {
    setSaving(true);
    try {
      await onToggleComplete(day.day_number, day.is_completed, notes);
    } finally {
      setSaving(false);
    }
  };

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-end">
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
          className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm"
        />
        <motion.div
          initial={{ x: '100%' }}
          animate={{ x: 0 }}
          exit={{ x: '100%' }}
          transition={{ duration: 0.25, ease: [0.22, 1, 0.36, 1] }}
          className="relative z-10 flex h-full w-full max-w-2xl flex-col border-l border-[#C5CCD3] bg-[#EEF0F3]"
        >
          {/* Header */}
          <div className="flex items-start justify-between border-b border-[#C5CCD3] bg-[#DCE6F2] px-6 py-5">
            <div>
              <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-widest text-[#5B6670]">
                <span>PHASE 0{day.phase_number} · {day.phase_name}</span>
                <span>•</span>
                <span className="flex items-center gap-1">
                  <Clock className="h-3 w-3" /> {day.estimated_hours}
                </span>
              </div>
              <h2 className="mt-1.5 font-display text-xl font-bold tracking-tight text-[#0A0A0A]">
                Day {day.day_number}: {day.topic}
              </h2>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={() => onNavigateDay(day.day_number - 1)}
                disabled={day.day_number <= 1}
                className="rounded-lg border border-[#C5CCD3] bg-[#E6E9ED] p-2 text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6] disabled:opacity-30"
                title="Previous day"
              >
                <ChevronLeft className="h-4 w-4" />
              </button>
              <button
                onClick={() => onNavigateDay(day.day_number + 1)}
                disabled={day.day_number >= totalDays}
                className="rounded-lg border border-[#C5CCD3] bg-[#E6E9ED] p-2 text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6] disabled:opacity-30"
                title="Next day"
              >
                <ChevronRight className="h-4 w-4" />
              </button>
              <button
                onClick={onClose}
                className="rounded-lg border border-[#C5CCD3] bg-[#E6E9ED] p-2 text-[#5B6670] hover:bg-[#DDE1E6] hover:text-[#0A0A0A]"
                aria-label="Close"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          </div>

          {/* Scrollable Content */}
          <div className="flex-1 space-y-5 overflow-y-auto px-6 py-6 bg-[#EEF0F3]">
            {/* Learning Objectives */}
            <section className="rounded-2xl border border-[#C5CCD3] bg-[#F1F3F5] p-5">
              <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0A0A0A]">
                <BookOpen className="h-4 w-4 text-[#0A0A0A]" />
                Daily Learning Objectives
              </div>
              <ul className="space-y-2">
                {(day.objectives || []).map((obj, idx) => (
                  <li key={idx} className="flex items-start gap-2.5 text-sm text-slate-700">
                    <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-[#0A0A0A]" />
                    <span>{obj}</span>
                  </li>
                ))}
              </ul>
            </section>

            {/* Practical Coding Exercises */}
            <section className="rounded-2xl border border-[#C5CCD3] bg-[#F1F3F5] p-5">
              <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0A0A0A]">
                <Code2 className="h-4 w-4 text-[#0A0A0A]" />
                Practical Coding Exercises
              </div>
              <div className="space-y-2.5">
                {(day.coding_exercises || []).map((ex, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] px-4 py-3 text-sm text-[#0A0A0A]"
                  >
                    <span className="mr-2 font-mono text-xs text-[#5B6670]">0{idx + 1}.</span>
                    {ex}
                  </div>
                ))}
              </div>
            </section>

            {/* Interview Preparation Questions */}
            <section className="rounded-2xl border border-[#C5CCD3] bg-[#F1F3F5] p-5">
              <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0A0A0A]">
                <HelpCircle className="h-4 w-4 text-[#0A0A0A]" />
                Interview Preparation Questions
              </div>
              <div className="space-y-2.5">
                {(day.interview_questions || []).map((q, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] px-4 py-3 text-sm text-[#0A0A0A]"
                  >
                    <span className="mr-2 text-xs font-semibold text-[#5B6670]">Q{idx + 1}.</span>
                    {q}
                  </div>
                ))}
              </div>
            </section>

            {/* Mini Assignment */}
            <section className="rounded-2xl border border-[#C5CCD3] bg-[#F1F3F5] p-5">
              <div className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0A0A0A]">
                <ClipboardCheck className="h-4 w-4 text-[#0A0A0A]" />
                Mini Assignment
              </div>
              <p className="text-sm leading-relaxed text-slate-700">{day.mini_assignment}</p>
            </section>

            {/* Recommended Learning Resources */}
            <section className="rounded-2xl border border-[#C5CCD3] bg-[#F1F3F5] p-5">
              <div className="mb-3 text-xs font-semibold uppercase tracking-wider text-[#0A0A0A]">
                Recommended Learning Resources
              </div>
              <div className="space-y-2">
                {(day.resources || []).map((res, idx) => (
                  <a
                    key={idx}
                    href={res.url}
                    target="_blank"
                    rel="noreferrer"
                    className="flex items-center justify-between rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] px-4 py-2.5 text-xs text-[#0A0A0A] transition-colors hover:border-[#0A0A0A] hover:bg-[#DDE1E6]"
                  >
                    <div>
                      <span className="font-medium">{res.title}</span>
                      {res.type && (
                        <span className="ml-2 rounded border border-[#C5CCD3] bg-[#F1F3F5] px-1.5 py-0.5 text-[10px] text-[#5B6670]">
                          {res.type}
                        </span>
                      )}
                    </div>
                    <ExternalLink className="h-3.5 w-3.5 text-[#5B6670]" />
                  </a>
                ))}
              </div>
            </section>

            {/* Personal Study Notes */}
            <section className="rounded-2xl border border-[#C5CCD3] bg-[#F1F3F5] p-5">
              <div className="mb-2 flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-[#0A0A0A]">
                  Study Notes
                </span>
                <button
                  onClick={handleSaveNotes}
                  disabled={saving}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-[#C5CCD3] bg-[#E6E9ED] px-2.5 py-1 text-[11px] font-medium text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6]"
                >
                  <Save className="h-3 w-3" /> Save Notes
                </button>
              </div>
              <textarea
                rows={3}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Write key takeaways, edge cases, or links to your code..."
                className="input-mono text-xs"
              />
            </section>
          </div>

          {/* Sticky Footer */}
          <div className="flex items-center justify-between border-t border-[#C5CCD3] bg-[#EEF0F3] px-6 py-4">
            <div className="flex items-center gap-2 text-xs text-slate-700">
              {day.is_completed ? (
                <>
                  <CheckCircle2 className="h-4 w-4 text-[#0A0A0A]" />
                  <span className="text-[#0A0A0A] font-medium">Completed</span>
                </>
              ) : (
                <>
                  <Circle className="h-4 w-4 text-slate-400" />
                  <span>In Progress</span>
                </>
              )}
            </div>
            <button
              onClick={handleCompleteToggle}
              disabled={saving}
              className={day.is_completed ? 'btn-secondary' : 'btn-primary'}
            >
              {day.is_completed ? 'Mark as Incomplete' : 'Mark as Completed'}
            </button>
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}
