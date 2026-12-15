import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Flame,
  CalendarDays,
  CheckCircle2,
  Hourglass,
  ArrowUpRight,
  Download,
  Quote,
  Award,
  Check,
  ChevronRight,
  BookmarkCheck,
} from 'lucide-react';
import CircularProgress from '../components/CircularProgress';
import WeeklyChart from '../components/WeeklyChart';
import { useAuth } from '../context/AuthContext';
import { progressService } from '../services/progressService';

export default function OverviewPage({ roadmap, analytics, onSelectDay, onToggleDay, onNavigate }) {
  const { user, setSaveModalOpen } = useAuth();
  const [downloadingPdf, setDownloadingPdf] = useState(false);

  if (!roadmap) return null;

  const days = roadmap.days || [];
  const totalDays = roadmap.duration_days || days.length;
  const completedDays = days.filter((d) => d.is_completed).length;
  const remainingDays = Math.max(0, totalDays - completedDays);
  const progressPct = totalDays > 0 ? Math.round((completedDays / totalDays) * 100) : 0;

  const todayTask = days.find((d) => !d.is_completed) || days[days.length - 1];
  const upcomingTasks = todayTask
    ? days.filter((d) => d.day_number > todayTask.day_number && d.day_number <= todayTask.day_number + 4)
    : [];

  const streak = analytics?.current_streak ?? 0;
  const readinessScore = analytics?.placement_readiness_score ?? Math.min(100, Math.round(progressPct * 0.45));
  const weeklyData = analytics?.weekly_progress || [
    { label: 'Mon', completed: 0 },
    { label: 'Tue', completed: 0 },
    { label: 'Wed', completed: 0 },
    { label: 'Thu', completed: 0 },
    { label: 'Fri', completed: 0 },
    { label: 'Sat', completed: 0 },
    { label: 'Sun', completed: 0 },
  ];
  const quote = analytics?.daily_quote || {
    text: 'Discipline is choosing between what you want now and what you want most.',
    author: 'Abraham Lincoln',
  };

  const handleDownloadPdf = async () => {
    setDownloadingPdf(true);
    try {
      const blob = await progressService.downloadRoadmapPdf(roadmap, Boolean(user));
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `CAREERPATH-90-${roadmap.domain.replace(/\s+/g, '-')}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } finally {
      setDownloadingPdf(false);
    }
  };

  const stats = [
    {
      label: 'Total Preparation Days',
      value: totalDays,
      sub: `${roadmap.domain} · ${roadmap.skill_level}`,
      icon: CalendarDays,
    },
    {
      label: 'Completed Days',
      value: completedDays,
      sub: `${progressPct}% roadmap finished`,
      icon: CheckCircle2,
    },
    {
      label: 'Remaining Days',
      value: remainingDays,
      sub: `${roadmap.daily_hours}/day target`,
      icon: Hourglass,
    },
    {
      label: 'Current Learning Streak',
      value: `${streak} ${streak === 1 ? 'Day' : 'Days'}`,
      sub: 'Daily consistency',
      icon: Flame,
    },
  ];

  return (
    <div className="space-y-6">
      {/* Top Header */}
      <div className="flex flex-col justify-between gap-4 border-b border-[#C5CCD3] pb-6 sm:flex-row sm:items-center">
        <div>
          <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-widest text-slate-700">
            <span>Dashboard Overview</span>
            {!user && (
              <span className="rounded-full border border-[#C5CCD3] bg-[#F1F3F5] px-2 py-0.5 text-[10px] text-[#0A0A0A]">
                Guest Mode · Saved Locally
              </span>
            )}
          </div>
          <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-[#0A0A0A] sm:text-3xl">
            {roadmap.domain} Placement Track
          </h1>
          {roadmap.degree && (
            <p className="mt-1 text-xs text-slate-700">Degree Track: {roadmap.degree}</p>
          )}
        </div>
        <div className="flex flex-wrap items-center gap-3">
          {!user && (
            <button
              type="button"
              onClick={() => setSaveModalOpen(true)}
              className="btn-secondary text-xs border-[#0A0A0A]"
            >
              <BookmarkCheck className="h-3.5 w-3.5 text-[#0A0A0A]" />
              Save My Progress
            </button>
          )}
          <button type="button" onClick={() => onNavigate('roadmap')} className="btn-secondary text-xs">
            Explore Full Timeline
            <ArrowUpRight className="h-3.5 w-3.5" />
          </button>
          <button type="button" onClick={handleDownloadPdf} disabled={downloadingPdf} className="btn-primary text-xs">
            <Download className="h-3.5 w-3.5" />
            {downloadingPdf ? 'Exporting PDF...' : 'Download Roadmap PDF'}
          </button>
        </div>
      </div>

      {/* KPI Strip */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map((stat, idx) => {
          const Icon = stat.icon;
          return (
            <motion.div
              key={stat.label}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.05 }}
              className="card-mono p-5"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-[#5B6670]">{stat.label}</span>
                <Icon className="h-4 w-4 text-[#0A0A0A]" />
              </div>
              <div className="mt-3 font-display text-3xl font-bold tracking-tight text-[#0A0A0A]">
                {stat.value}
              </div>
              <div className="mt-1 text-[11px] text-[#5B6670]">{stat.sub}</div>
            </motion.div>
          );
        })}
      </div>

      {/* Main Grid: Progress Ring + Weekly Chart + Readiness */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Circular Progress */}
        <div className="card-mono flex flex-col items-center justify-between p-6 lg:col-span-4">
          <div className="w-full flex items-center justify-between mb-4">
            <div>
              <h2 className="text-sm font-semibold text-[#0A0A0A]">Overall Progress</h2>
              <p className="text-[11px] text-[#5B6670]">Live Day 1–{totalDays} completion</p>
            </div>
            <span className="rounded-full border border-[#C5CCD3] bg-[#DCE6F2] px-2.5 py-1 text-[11px] font-semibold text-[#0A0A0A]">
              {completedDays}/{totalDays}
            </span>
          </div>

          <CircularProgress
            percentage={progressPct}
            size={172}
            strokeWidth={11}
            label="Complete"
            sublabel={`${remainingDays} days left`}
          />

          <div className="mt-5 w-full grid grid-cols-2 gap-2 border-t border-[#C5CCD3] pt-4 text-center">
            <div className="rounded-xl bg-[#E6E9ED] p-2.5 border border-[#C5CCD3]">
              <div className="text-[10px] uppercase tracking-wider text-[#5B6670]">Readiness Score</div>
              <div className="mt-0.5 font-display text-lg font-bold text-[#0A0A0A]">{readinessScore}/100</div>
            </div>
            <div className="rounded-xl bg-[#E6E9ED] p-2.5 border border-[#C5CCD3]">
              <div className="text-[10px] uppercase tracking-wider text-[#5B6670]">Daily Pace</div>
              <div className="mt-0.5 font-display text-lg font-bold text-[#0A0A0A]">{roadmap.daily_hours}</div>
            </div>
          </div>
        </div>

        {/* Weekly Progress Chart */}
        <div className="card-mono flex flex-col justify-between p-6 lg:col-span-5">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold text-[#0A0A0A]">Weekly Progress Chart</h2>
              <p className="text-[11px] text-[#5B6670]">Daily roadmap milestones completed over the last 7 days</p>
            </div>
            <button
              type="button"
              onClick={() => onNavigate('analytics')}
              className="text-[11px] font-medium link-accent"
            >
              Analytics →
            </button>
          </div>

          <WeeklyChart data={weeklyData} />

          <div className="mt-4 flex items-center justify-between border-t border-[#C5CCD3] pt-4 text-xs text-[#5B6670]">
            <span>Placement Readiness Index</span>
            <button
              type="button"
              onClick={() => onNavigate('analytics')}
              className="inline-flex items-center gap-1 font-semibold text-[#0A0A0A] hover:underline"
            >
              <Award className="h-3.5 w-3.5 text-[#0A0A0A]" /> {readinessScore}% Ready
            </button>
          </div>
        </div>

        {/* Daily Motivational Quote + Quick Actions */}
        <div className="flex flex-col gap-6 lg:col-span-3">
          <div className="card-mono flex flex-1 flex-col justify-between p-6">
            <div>
              <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-widest text-[#5B6670]">
                <Quote className="h-3.5 w-3.5 text-[#0A0A0A]" />
                Daily Signal
              </div>
              <blockquote className="mt-4 text-sm font-medium leading-relaxed text-[#0A0A0A]">
                “{quote.text}”
              </blockquote>
            </div>
            <div className="mt-4 border-t border-[#C5CCD3] pt-3 text-[11px] font-medium text-[#5B6670]">
              — {quote.author}
            </div>
          </div>

          <div className="card-mono p-5 space-y-2.5">
            <div className="text-xs font-semibold text-[#0A0A0A]">Quick Launch</div>
            <button
              type="button"
              onClick={() => onNavigate('coding-practice')}
              className="flex w-full items-center justify-between rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] px-3.5 py-2.5 text-xs text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6]"
            >
              <span>Daily Coding Challenge</span>
              <ChevronRight className="h-3.5 w-3.5" />
            </button>
            <button
              type="button"
              onClick={() => onNavigate('interview-prep')}
              className="flex w-full items-center justify-between rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] px-3.5 py-2.5 text-xs text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6]"
            >
              <span>Mock Interview &amp; Aptitude</span>
              <ChevronRight className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      </div>

      {/* Today's Learning Tasks & Upcoming Tasks */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Today's Task */}
        <div className="card-mono p-6 lg:col-span-7">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <span className="text-[11px] font-semibold uppercase tracking-widest text-[#5B6670]">
                Today&apos;s Learning Tasks
              </span>
              <h2 className="mt-1 font-display text-lg font-bold text-[#0A0A0A]">
                Day {todayTask?.day_number}: {todayTask?.topic}
              </h2>
            </div>
            {todayTask && (
              <span className="rounded-full border border-[#C5CCD3] bg-[#DCE6F2] px-3 py-1 text-[11px] font-medium text-[#0A0A0A]">
                PHASE 0{todayTask.phase_number} · {todayTask.phase_name}
              </span>
            )}
          </div>

          {todayTask && (
            <>
              <div className="mt-4 space-y-2">
                {(todayTask.objectives || []).map((obj, idx) => (
                  <div
                    key={idx}
                    className="flex items-start gap-3 rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] px-4 py-2.5 text-xs text-slate-700"
                  >
                    <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-[#0A0A0A]" />
                    <span>{obj}</span>
                  </div>
                ))}
              </div>

              <div className="mt-4 rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] p-4">
                <div className="text-[11px] font-semibold uppercase tracking-wider text-[#5B6670]">
                  Mini Assignment
                </div>
                <p className="mt-1 text-xs leading-relaxed text-slate-700">{todayTask.mini_assignment}</p>
              </div>

              <div className="mt-5 flex flex-wrap items-center justify-between gap-3">
                <button type="button" onClick={() => onSelectDay(todayTask)} className="btn-secondary text-xs">
                  Open Full Day Details
                </button>
                <button
                  type="button"
                  onClick={() => onToggleDay(todayTask.day_number, !todayTask.is_completed)}
                  className={todayTask.is_completed ? 'btn-secondary text-xs' : 'btn-primary text-xs'}
                >
                  <Check className="h-3.5 w-3.5" />
                  {todayTask.is_completed ? 'Completed' : 'Mark as Completed'}
                </button>
              </div>
            </>
          )}
        </div>

        {/* Upcoming Tasks */}
        <div className="card-mono p-6 lg:col-span-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <span className="text-[11px] font-semibold uppercase tracking-widest text-[#5B6670]">
                Up Next
              </span>
              <h2 className="mt-1 font-display text-lg font-bold text-[#0A0A0A]">Upcoming Tasks</h2>
            </div>
            <button
              type="button"
              onClick={() => onNavigate('roadmap')}
              className="text-xs font-medium link-accent"
            >
              View All
            </button>
          </div>

          <div className="space-y-3">
            {upcomingTasks.length > 0 ? (
              upcomingTasks.map((d) => (
                <button
                  type="button"
                  key={d.day_number}
                  onClick={() => onSelectDay(d)}
                  className="flex w-full items-center justify-between rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] px-4 py-3 text-left transition-colors hover:border-[#0A0A0A] hover:bg-[#DDE1E6]"
                >
                  <div className="min-w-0 pr-3">
                    <div className="text-[10px] font-semibold uppercase tracking-wider text-[#5B6670]">
                      Day {d.day_number} · Phase 0{d.phase_number}
                    </div>
                    <div className="mt-0.5 truncate text-xs font-semibold text-[#0A0A0A]">{d.topic}</div>
                  </div>
                  <ChevronRight className="h-4 w-4 shrink-0 text-[#5B6670]" />
                </button>
              ))
            ) : (
              <div className="rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] p-6 text-center text-xs text-[#5B6670]">
                You are at the final milestone of your roadmap. Review your mock interviews and resume checklist!
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
