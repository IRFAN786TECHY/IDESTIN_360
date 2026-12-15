import React, { useState, useEffect } from 'react';
import { Flame } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import {
  STREAK_EVENT,
  getStreakState,
  setActiveStreakUser,
} from '../utils/streakStorage';
import './LearningStreakWidget.css';

function LarvaIllustration({ stageId }) {
  if (stageId === 'egg') {
    return (
      <>
        <ellipse cx="48" cy="54" rx="22" ry="4" fill="#CBD5E1" opacity="0.5" />
        {/* Little leaf cradle */}
        <path
          d="M24 51 C 34 45, 62 45, 72 51 C 62 56, 34 56, 24 51 Z"
          fill="#86EFAC"
          stroke="#16A34A"
          strokeWidth="1.2"
        />
        <g className="cp90-egg-body">
          <path
            d="M48 19 C 58 19, 63 32, 62 42 C 61 49, 55 52, 48 52 C 41 52, 35 49, 34 42 C 33 32, 38 19, 48 19 Z"
            fill="#F8FAFC"
            stroke="#64748B"
            strokeWidth="1.4"
          />
          <circle cx="43" cy="31" r="2.2" fill="#93C5FD" opacity="0.7" />
          <circle cx="53" cy="38" r="2.6" fill="#BAE6FD" opacity="0.75" />
          <circle cx="45" cy="43" r="1.6" fill="#CBD5E1" opacity="0.8" />
          {/* Sleeping closed eyes */}
          <path d="M41 35 Q 43 37 45 35" stroke="#334155" strokeWidth="1.3" strokeLinecap="round" fill="none" />
          <path d="M51 35 Q 53 37 55 35" stroke="#334155" strokeWidth="1.3" strokeLinecap="round" fill="none" />
        </g>
        <text x="64" y="21" fontSize="9" fontWeight="700" fill="#2563EB" className="cp90-egg-zzz">
          z
        </text>
      </>
    );
  }

  if (stageId === 'baby') {
    return (
      <>
        <ellipse cx="48" cy="54" rx="22" ry="4" fill="#CBD5E1" opacity="0.45" />
        <g className="cp90-baby-group">
          <circle cx="33" cy="43" r="8" fill="#6EE7B7" stroke="#059669" strokeWidth="1.3" />
          <circle cx="44" cy="40" r="9.5" fill="#34D399" stroke="#059669" strokeWidth="1.3" />
          <circle cx="57" cy="37" r="11" fill="#10B981" stroke="#047857" strokeWidth="1.3" />
          {/* Cheeks & blinking eyes */}
          <circle cx="53" cy="39" r="1.8" fill="#FDA4AF" opacity="0.75" />
          <circle cx="62" cy="39" r="1.8" fill="#FDA4AF" opacity="0.75" />
          <circle cx="54.5" cy="35" r="1.6" fill="#0F172A" className="cp90-eye-blink" />
          <circle cx="61.5" cy="35" r="1.6" fill="#0F172A" className="cp90-eye-blink" />
          <path d="M56.5 39.5 Q 58 41.5 59.5 39.5" stroke="#064E3B" strokeWidth="1.3" strokeLinecap="round" fill="none" />
        </g>
      </>
    );
  }

  if (stageId === 'caterpillar') {
    return (
      <>
        <ellipse cx="48" cy="55" rx="29" ry="4" fill="#CBD5E1" opacity="0.45" />
        <g className="cp90-crawl-group">
          {/* Tiny feet */}
          <path d="M24 49 L 23 53 M34 50 L 34 54 M45 50 L 45 54 M56 49 L 57 53" stroke="#047857" strokeWidth="1.6" strokeLinecap="round" />
          {/* 5 body segments */}
          <circle cx="22" cy="42" r="7" fill="#6EE7B7" stroke="#059669" strokeWidth="1.2" className="cp90-seg-c" />
          <circle cx="32" cy="40" r="8.2" fill="#34D399" stroke="#059669" strokeWidth="1.2" className="cp90-seg-b" />
          <circle cx="43" cy="39" r="9" fill="#10B981" stroke="#047857" strokeWidth="1.2" className="cp90-seg-a" />
          <circle cx="54" cy="40" r="9.2" fill="#10B981" stroke="#047857" strokeWidth="1.2" className="cp90-seg-b" />
          {/* Head + antennae */}
          <path d="M62 24 C 60 19, 57 18, 55 19 M67 24 C 69 19, 72 18, 74 19" stroke="#047857" strokeWidth="1.3" strokeLinecap="round" fill="none" />
          <circle cx="55" cy="19" r="1.4" fill="#38BDF8" />
          <circle cx="74" cy="19" r="1.4" fill="#38BDF8" />
          <circle cx="65" cy="35" r="11" fill="#059669" stroke="#064E3B" strokeWidth="1.3" />
          <circle cx="62" cy="33" r="1.7" fill="#FFFFFF" />
          <circle cx="69" cy="33" r="1.7" fill="#FFFFFF" />
          <circle cx="62.2" cy="33.2" r="1" fill="#0F172A" className="cp90-eye-blink" />
          <circle cx="69.2" cy="33.2" r="1" fill="#0F172A" className="cp90-eye-blink" />
          <path d="M63.5 38 Q 65.5 40 67.5 38" stroke="#ECFDF5" strokeWidth="1.3" strokeLinecap="round" fill="none" />
        </g>
      </>
    );
  }

  if (stageId === 'leaf-muncher') {
    return (
      <>
        <ellipse cx="46" cy="56" rx="33" ry="4" fill="#CBD5E1" opacity="0.45" />
        {/* Crisp leaf being munched */}
        <g className="cp90-munch-leaf">
          <path
            d="M68 48 C 72 34, 87 30, 91 39 C 87 48, 77 53, 68 48 Z"
            fill="#4ADE80"
            stroke="#15803D"
            strokeWidth="1.2"
          />
          <path d="M70 47 Q 80 41 89 39" stroke="#166534" strokeWidth="1" fill="none" />
          {/* Tiny bite notch */}
          <circle cx="71" cy="40" r="2.2" fill="#F8FAFC" />
        </g>
        <g className="cp90-crawl-group">
          <path d="M18 50 L 17 54 M28 50 L 28 54 M38 50 L 38 54 M48 50 L 49 54" stroke="#065F46" strokeWidth="1.7" strokeLinecap="round" />
          <circle cx="17" cy="43" r="6.8" fill="#34D399" stroke="#047857" strokeWidth="1.2" className="cp90-seg-c" />
          <circle cx="26" cy="40" r="8.2" fill="#10B981" stroke="#047857" strokeWidth="1.2" className="cp90-seg-b" />
          <circle cx="36" cy="38" r="9.4" fill="#10B981" stroke="#065F46" strokeWidth="1.2" className="cp90-seg-a" />
          <circle cx="47" cy="39" r="9.8" fill="#059669" stroke="#065F46" strokeWidth="1.2" className="cp90-seg-b" />
          {/* Strong dorsal bands */}
          <path d="M34 31 Q 36 34 38 31 M45 31 Q 47 34 49 31" stroke="#A7F3D0" strokeWidth="1.4" strokeLinecap="round" fill="none" />
          <g className="cp90-munch-head">
            <path d="M56 23 C 54 18, 51 17, 49 18 M62 23 C 64 18, 67 17, 69 18" stroke="#064E3B" strokeWidth="1.3" strokeLinecap="round" fill="none" />
            <circle cx="59" cy="35" r="11.5" fill="#047857" stroke="#064E3B" strokeWidth="1.3" />
            <circle cx="57" cy="32.5" r="1.9" fill="#FFFFFF" />
            <circle cx="64" cy="32.5" r="1.9" fill="#FFFFFF" />
            <circle cx="57.4" cy="32.7" r="1.1" fill="#0F172A" className="cp90-eye-blink" />
            <circle cx="64.4" cy="32.7" r="1.1" fill="#0F172A" className="cp90-eye-blink" />
            <ellipse cx="62" cy="39" rx="2.6" ry="1.8" fill="#ECFDF5" />
          </g>
        </g>
      </>
    );
  }

  if (stageId === 'cocoon') {
    return (
      <>
        {/* Branch */}
        <path d="M22 10 Q 48 6 74 10" stroke="#78350F" strokeWidth="2.4" strokeLinecap="round" fill="none" />
        {/* Soft aura glow */}
        <circle cx="48" cy="33" r="22" fill="#BAE6FD" opacity="0.55" className="cp90-cocoon-aura" />
        <g className="cp90-cocoon-pendulum">
          <line x1="48" y1="8" x2="48" y2="16" stroke="#94A3B8" strokeWidth="1.4" />
          <path
            d="M48 15 C 60 17, 62 32, 57 44 C 54 50, 50 54, 48 55 C 46 54, 42 50, 39 44 C 34 32, 36 17, 48 15 Z"
            fill="#34D399"
            stroke="#047857"
            strokeWidth="1.4"
          />
          {/* Shimmering silk bands */}
          <path d="M40 24 Q 48 27 56 24 M38 33 Q 48 36 58 33 M41 42 Q 48 45 55 42" stroke="#FEF08A" strokeWidth="1.3" strokeLinecap="round" fill="none" opacity="0.85" />
          <circle cx="44" cy="28" r="2" fill="#FFFFFF" opacity="0.6" />
        </g>
      </>
    );
  }

  // Stage 5: Butterfly (Days 21+)
  return (
    <>
      <g className="cp90-butterfly-hover">
        {/* Left Wings */}
        <g className="cp90-wing-left">
          <path
            d="M46 31 C 32 13, 14 14, 15 28 C 16 37, 30 39, 45 36 Z"
            fill="#38BDF8"
            stroke="#0369A1"
            strokeWidth="1.2"
          />
          <path
            d="M45 36 C 28 38, 19 46, 25 53 C 32 57, 42 49, 46 40 Z"
            fill="#60A5FA"
            stroke="#1D4ED8"
            strokeWidth="1.2"
          />
          <circle cx="27" cy="25" r="3" fill="#FEF08A" opacity="0.85" />
        </g>

        {/* Right Wings */}
        <g className="cp90-wing-right">
          <path
            d="M50 31 C 64 13, 82 14, 81 28 C 80 37, 66 39, 51 36 Z"
            fill="#38BDF8"
            stroke="#0369A1"
            strokeWidth="1.2"
          />
          <path
            d="M51 36 C 68 38, 77 46, 71 53 C 64 57, 54 49, 50 40 Z"
            fill="#60A5FA"
            stroke="#1D4ED8"
            strokeWidth="1.2"
          />
          <circle cx="69" cy="25" r="3" fill="#FEF08A" opacity="0.85" />
        </g>

        {/* Body & Antennae */}
        <path d="M46 21 Q 42 13 38 12 M50 21 Q 54 13 58 12" stroke="#0F172A" strokeWidth="1.2" strokeLinecap="round" fill="none" />
        <ellipse cx="48" cy="34" rx="3" ry="12" fill="#0F172A" />
        <circle cx="48" cy="21" r="3" fill="#0F172A" />
      </g>

      {/* Ambient sparkles */}
      <path d="M14 14 L15.5 18.5 L20 20 L15.5 21.5 L14 26 L12.5 21.5 L8 20 L12.5 18.5 Z" fill="#FBBF24" className="cp90-butterfly-spark" />
      <path d="M84 12 L85 15 L88 16 L85 17 L84 20 L83 17 L80 16 L83 15 Z" fill="#38BDF8" className="cp90-butterfly-spark cp90-butterfly-spark-2" />
      <path d="M78 50 L79 52.5 L81.5 53.5 L79 54.5 L78 57 L77 54.5 L74.5 53.5 L77 52.5 Z" fill="#FDE047" className="cp90-butterfly-spark cp90-butterfly-spark-3" />
    </>
  );
}

export default function LearningStreakWidget() {
  const { user } = useAuth();
  const [summary, setSummary] = useState(() => getStreakState(user));
  const [celebrating, setCelebrating] = useState(false);

  useEffect(() => {
    setActiveStreakUser(user);
    setSummary(getStreakState(user));
  }, [user]);

  useEffect(() => {
    let timer = null;
    const handleStreakUpdate = (event) => {
      const nextSummary = event?.detail?.summary || getStreakState(user);
      setSummary(nextSummary);
      if (event?.detail?.increased) {
        setCelebrating(true);
        if (timer) clearTimeout(timer);
        timer = setTimeout(() => setCelebrating(false), 900);
      }
    };

    window.addEventListener(STREAK_EVENT, handleStreakUpdate);
    return () => {
      window.removeEventListener(STREAK_EVENT, handleStreakUpdate);
      if (timer) clearTimeout(timer);
    };
  }, [user]);

  const { currentStreak, longestStreak, didReset, stage, weekDots } = summary;
  const daysUnit = currentStreak === 1 ? 'day' : 'days';
  const longestUnit = longestStreak === 1 ? 'day' : 'days';

  const statusText = didReset
    ? `Welcome back! Previous best: ${longestStreak} ${longestUnit}. Finish 1 task today.`
    : stage.nextThreshold === null
    ? 'Peak Butterfly stage! Keep soaring.'
    : currentStreak === 0
    ? 'Complete a day to start your streak'
    : `${stage.daysRemaining} more ${stage.daysRemaining === 1 ? 'day' : 'days'} to evolve`;

  return (
    <section
      aria-label={`Current learning streak: ${currentStreak} ${daysUnit}`}
      className="cp90-streak-widget mt-4 rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] p-3 text-[#0A0A0A]"
    >
      <div className="flex items-center justify-between gap-2">
        <div
          className={`cp90-streak-scene rounded-lg border border-[#C5CCD3] bg-[#F1F3F5] ${
            celebrating ? 'cp90-streak-celebrate' : didReset ? 'cp90-streak-reset-anim' : ''
          }`}
          aria-hidden="true"
        >
          <svg
            className="cp90-streak-svg"
            viewBox="0 0 96 64"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
          >
            <LarvaIllustration stageId={stage.id} />
            {celebrating && (
              <>
                <circle cx="18" cy="16" r="2.2" fill="#F59E0B" className="cp90-burst-spark cp90-burst-1" />
                <circle cx="78" cy="16" r="2.4" fill="#2563EB" className="cp90-burst-spark cp90-burst-2" />
                <circle cx="20" cy="52" r="2" fill="#10B981" className="cp90-burst-spark cp90-burst-3" />
                <circle cx="76" cy="50" r="2.2" fill="#F59E0B" className="cp90-burst-spark cp90-burst-4" />
              </>
            )}
          </svg>
        </div>

        <div className="min-w-0 flex-1">
          <div className="flex items-center justify-between gap-1">
            <span className="inline-flex items-center gap-1 text-[10px] font-semibold uppercase tracking-wider text-[#5B6670]">
              <Flame className="h-3 w-3 text-[#0A0A0A]" aria-hidden="true" />
              {stage.name}
            </span>
          </div>
          <div className="mt-0.5 text-xs font-bold text-[#0A0A0A]">
            Current Streak: {currentStreak} {daysUnit}
          </div>
          <div className="text-[10px] text-[#5B6670]">
            Longest Streak: {longestStreak} {longestUnit}
          </div>
        </div>
      </div>

      {/* 7-day activity dot strip */}
      <div
        className="mt-2.5 flex items-center justify-between gap-1 border-t border-[#C5CCD3] pt-2"
        aria-label="Last 7 days learning activity"
      >
        {weekDots.map((dot) => (
          <div key={dot.dateKey} className="flex flex-col items-center gap-0.5">
            <span
              title={`${dot.fullLabel}: ${dot.active ? 'Completed' : 'No activity'}`}
              aria-label={`${dot.fullLabel}: ${dot.active ? 'Active' : 'Inactive'}`}
              className={`h-2.5 w-2.5 rounded-full border transition-colors ${
                dot.active
                  ? 'border-[#0A0A0A] bg-[#0A0A0A]'
                  : dot.isToday
                  ? 'border-[#2563EB] bg-[#DCE6F2]'
                  : 'border-[#C5CCD3] bg-[#F1F3F5]'
              }`}
            />
            <span className="text-[9px] font-medium text-[#5B6670]">{dot.shortLabel}</span>
          </div>
        ))}
      </div>

      {/* Progress to next evolution stage */}
      <div className="mt-2">
        <div
          role="progressbar"
          aria-valuenow={stage.progressPct}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label={statusText}
          className="h-1.5 w-full overflow-hidden rounded-full bg-[#D9DEE3]"
        >
          <div
            className="h-full rounded-full bg-[#0A0A0A] transition-all duration-300"
            style={{ width: `${stage.progressPct}%` }}
          />
        </div>
        <p className="mt-1 text-[10px] leading-snug text-[#5B6670]">{statusText}</p>
      </div>
    </section>
  );
}
