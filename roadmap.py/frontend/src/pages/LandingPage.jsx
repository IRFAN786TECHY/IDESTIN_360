import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  ArrowRight,
  Clock,
  Layers,
  Target,
  SlidersHorizontal,
  GraduationCap,
  Check,
  Sparkles,
  LogIn,
  LayoutDashboard,
  RefreshCw,
  Code2,
  MessageSquare,
  FileText,
  BarChart3,
  Bot,
  ShieldCheck,
  Menu,
  X,
} from 'lucide-react';
import { DOMAINS, DURATION_PRESETS, SKILL_LEVELS, DAILY_HOURS, DEGREES, PHASE_META } from '../data/domains';
import { useAuth } from '../context/AuthContext';
import { useRouter } from '../context/RouterContext';

const FEATURES_LIST = [
  {
    icon: Layers,
    title: 'Personalized 30–120 Day Curriculum',
    desc: 'Structured 4-phase roadmap across specialized engineering & analytics tracks tailored to your skill level and daily pace.',
  },
  {
    icon: Code2,
    title: 'Coding Practice Arena',
    desc: 'Domain-specific coding challenges with sample inputs, complexity hints, and persistent solution scratchpad.',
  },
  {
    icon: MessageSquare,
    title: 'Interview & Aptitude Studio',
    desc: 'Technical Q&A banks, STAR behavioral drafts, timed 10-minute mock interviews, and Quantitative/Logical/Verbal quizzes.',
  },
  {
    icon: FileText,
    title: 'ATS Resume & Project Builder',
    desc: 'Resume optimization checklist, XYZ impact bullet generator, capstone deliverables, and multi-page PDF roadmap export.',
  },
  {
    icon: Bot,
    title: 'PHOENIX.AI Mentor',
    desc: 'Context-aware placement assistant available instantly for both guests and registered students.',
  },
  {
    icon: ShieldCheck,
    title: 'Guest-First, Sync Anytime',
    desc: 'Start immediately without an account. Create an account later to sync your roadmap, quizzes, and history across devices.',
  },
];

export default function LandingPage() {
  const { user, roadmap, generating, generateRoadmap, logout } = useAuth();
  const { navigate } = useRouter();

  const [presetDays, setPresetDays] = useState(90);
  const [customDaysInput, setCustomDaysInput] = useState('');
  const [durationError, setDurationError] = useState('');
  const [selectedDomain, setSelectedDomain] = useState('Software Engineer');
  const [skillLevel, setSkillLevel] = useState('Intermediate');
  const [dailyHours, setDailyHours] = useState('2 Hours');
  const [selectedDegree, setSelectedDegree] = useState('');
  const [otherDegree, setOtherDegree] = useState('');
  const [degreeError, setDegreeError] = useState('');
  const [error, setError] = useState('');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const isCustomActive = customDaysInput.trim() !== '';
  const parsedCustomDays = Number(customDaysInput);
  const previewDays =
    isCustomActive && Number.isInteger(parsedCustomDays) && parsedCustomDays >= 7 && parsedCustomDays <= 365
      ? parsedCustomDays
      : presetDays || 90;

  const effectiveDegree =
    selectedDegree === 'Other' ? otherDegree.trim() : selectedDegree.trim();

  const scrollToSection = (id) => {
    setMobileMenuOpen(false);
    const el = document.getElementById(id);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  const handleSelectPreset = (daysVal) => {
    setPresetDays(daysVal);
    setCustomDaysInput('');
    setDurationError('');
  };

  const handleCustomDaysChange = (val) => {
    setCustomDaysInput(val);
    if (val.trim() === '') {
      setDurationError('');
      if (!presetDays) setPresetDays(90);
      return;
    }
    setPresetDays(null);
    const num = Number(val);
    if (!Number.isInteger(num) || num < 7 || num > 365) {
      setDurationError('Please enter a whole number of days between 7 and 365.');
    } else {
      setDurationError('');
    }
  };

  const validateForm = () => {
    let valid = true;

    let finalDays = presetDays;
    if (isCustomActive) {
      const num = Number(customDaysInput);
      if (!Number.isInteger(num) || num < 7 || num > 365) {
        setDurationError('Please enter a whole number of days between 7 and 365.');
        valid = false;
      } else {
        setDurationError('');
        finalDays = num;
      }
    } else if (!finalDays) {
      setDurationError('Please select a preset duration or enter your own number of days (7–365).');
      valid = false;
    }

    if (!selectedDegree) {
      setDegreeError('Please select your degree before generating your roadmap.');
      valid = false;
    } else if (selectedDegree === 'Other' && !otherDegree.trim()) {
      setDegreeError('Please enter your degree name.');
      valid = false;
    } else {
      setDegreeError('');
    }

    return { valid, finalDays };
  };

  const runGeneration = async () => {
    setError('');
    const { valid, finalDays } = validateForm();
    if (!valid) return;

    try {
      const created = await generateRoadmap({
        domain: selectedDomain,
        duration_days: Number(finalDays) || 90,
        skill_level: skillLevel,
        daily_hours: dailyHours,
        degree: effectiveDegree,
      });
      if (created) {
        navigate('/dashboard');
      }
    } catch (err) {
      if (import.meta.env.DEV) {
        console.log('[CAREERPATH 90 Generate Error]', err);
      }
      setError(err.message || 'Unable to generate roadmap right now. Please try again.');
    }
  };

  const handleGenerate = async (e) => {
    e.preventDefault();
    await runGeneration();
  };

  return (
    <div id="home" className="min-h-screen text-[#0A0A0A] bg-grid-mono flex flex-col">
      {/* Top Navbar */}
      <header className="sticky top-0 z-30 border-b border-[#C5CCD3] bg-[#EEF0F3]/95 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6">
          {/* Logo */}
          <button
            type="button"
            onClick={() => scrollToSection('home')}
            className="flex items-center gap-3 text-left group"
          >
            <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#0A0A0A] bg-[#0A0A0A] text-white font-display text-[11px] font-extrabold tracking-tighter transition-transform group-hover:scale-105">
              360
            </div>
            <div>
              <span className="font-display text-sm font-extrabold tracking-widest text-[#0A0A0A]">
                IDESTIN 360
              </span>
              <span className="ml-2 hidden rounded-full border border-[#C5CCD3] bg-[#DCE6F2] px-2.5 py-0.5 text-[10px] font-medium text-[#0A0A0A] md:inline-block">
                Placement Operating System
              </span>
            </div>
          </button>

          {/* Desktop Navigation Links */}
          <nav className="hidden items-center gap-7 md:flex" aria-label="Main navigation">
            <button
              type="button"
              onClick={() => scrollToSection('home')}
              className="text-xs font-medium text-slate-700 transition-colors hover:text-[#0A0A0A]"
            >
              Home
            </button>
            <button
              type="button"
              onClick={() => scrollToSection('features')}
              className="text-xs font-medium text-slate-700 transition-colors hover:text-[#0A0A0A]"
            >
              Features
            </button>
            <button
              type="button"
              onClick={() => scrollToSection('about')}
              className="text-xs font-medium text-slate-700 transition-colors hover:text-[#0A0A0A]"
            >
              About
            </button>
          </nav>

          {/* Right CTA Buttons */}
          <div className="hidden items-center gap-3 md:flex">
            {user ? (
              <>
                {roadmap && (
                  <button
                    type="button"
                    onClick={() => navigate('/dashboard')}
                    className="btn-primary text-xs py-2 px-4"
                  >
                    <LayoutDashboard className="h-3.5 w-3.5" />
                    Open Dashboard
                  </button>
                )}
                <button
                  type="button"
                  onClick={logout}
                  className="btn-secondary text-xs py-2 px-3.5"
                >
                  Sign Out
                </button>
              </>
            ) : (
              <>
                {roadmap && (
                  <button
                    type="button"
                    onClick={() => navigate('/dashboard')}
                    className="text-xs font-medium text-[#0A0A0A] underline-offset-4 hover:underline mr-1"
                  >
                    Resume Guest Roadmap
                  </button>
                )}
                <button
                  type="button"
                  onClick={() => navigate('/signin')}
                  className="btn-secondary text-xs py-2 px-4"
                >
                  <LogIn className="h-3.5 w-3.5" />
                  Sign In
                </button>
                <button
                  type="button"
                  onClick={() => scrollToSection('generator')}
                  className="btn-primary text-xs py-2 px-4"
                >
                  Get Started
                </button>
              </>
            )}
          </div>

          {/* Mobile menu toggle */}
          <button
            type="button"
            onClick={() => setMobileMenuOpen((v) => !v)}
            className="rounded-lg border border-[#C5CCD3] bg-[#E6E9ED] p-2 text-[#0A0A0A] md:hidden"
            aria-label="Toggle menu"
          >
            {mobileMenuOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </button>
        </div>

        {/* Mobile Menu */}
        {mobileMenuOpen && (
          <div className="border-t border-[#C5CCD3] bg-[#F1F3F5] px-4 py-4 space-y-3 md:hidden">
            <div className="flex flex-col gap-2">
              <button
                type="button"
                onClick={() => scrollToSection('home')}
                className="rounded-lg px-3 py-2 text-left text-xs font-medium text-[#0A0A0A] hover:bg-[#DDE1E6]"
              >
                Home
              </button>
              <button
                type="button"
                onClick={() => scrollToSection('features')}
                className="rounded-lg px-3 py-2 text-left text-xs font-medium text-[#0A0A0A] hover:bg-[#DDE1E6]"
              >
                Features
              </button>
              <button
                type="button"
                onClick={() => scrollToSection('about')}
                className="rounded-lg px-3 py-2 text-left text-xs font-medium text-[#0A0A0A] hover:bg-[#DDE1E6]"
              >
                About
              </button>
            </div>
            <div className="flex flex-col gap-2 border-t border-[#C5CCD3] pt-3">
              {user ? (
                <>
                  {roadmap && (
                    <button
                      type="button"
                      onClick={() => navigate('/dashboard')}
                      className="btn-primary text-xs py-2.5 w-full"
                    >
                      Open Dashboard
                    </button>
                  )}
                  <button
                    type="button"
                    onClick={logout}
                    className="btn-secondary text-xs py-2.5 w-full"
                  >
                    Sign Out
                  </button>
                </>
              ) : (
                <>
                  {roadmap && (
                    <button
                      type="button"
                      onClick={() => navigate('/dashboard')}
                      className="btn-secondary text-xs py-2.5 w-full"
                    >
                      Resume Guest Roadmap
                    </button>
                  )}
                  <button
                    type="button"
                    onClick={() => navigate('/signin')}
                    className="btn-secondary text-xs py-2.5 w-full"
                  >
                    Sign In
                  </button>
                  <button
                    type="button"
                    onClick={() => scrollToSection('generator')}
                    className="btn-primary text-xs py-2.5 w-full"
                  >
                    Get Started
                  </button>
                </>
              )}
            </div>
          </div>
        )}
      </header>

      {/* Main Content */}
      <main className="mx-auto flex-1 max-w-7xl w-full px-4 pb-20 pt-14 sm:px-6 sm:pt-20">
        {/* Hero */}
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45 }}
          className="mx-auto max-w-3xl text-center"
        >
          <div className="inline-flex items-center gap-2 rounded-full border border-[#C5CCD3] bg-[#F1F3F5] px-4 py-1.5 text-[11px] font-medium tracking-wider text-[#0A0A0A]">
            <Sparkles className="h-3.5 w-3.5 text-[#0A0A0A]" />
            NO LOGIN REQUIRED TO START · 23 SPECIALIZED DOMAINS
          </div>

          <h1 className="mt-6 font-display text-4xl font-extrabold tracking-tight text-[#0A0A0A] sm:text-6xl sm:leading-[1.06]">
            Your Career. Your Roadmap.{' '}
            <span className="underline decoration-slate-500 decoration-2 underline-offset-8">
              Zero Friction.
            </span>
          </h1>

          <p className="mx-auto mt-5 max-w-2xl text-base leading-relaxed text-slate-700 sm:text-lg">
            Generate your personalized 30, 60, 90, or 120-day placement roadmap in seconds. Practice coding, aptitude, and interviews right away—save to an account only when you want to.
          </p>

          <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
            <button
              type="button"
              onClick={() => scrollToSection('generator')}
              className="btn-primary px-7 py-3.5 text-sm"
            >
              Build My Roadmap Now
              <ArrowRight className="h-4 w-4" />
            </button>
            {roadmap ? (
              <button
                type="button"
                onClick={() => navigate('/dashboard')}
                className="btn-secondary px-6 py-3.5 text-sm"
              >
                <LayoutDashboard className="h-4 w-4" />
                Open Active Dashboard
              </button>
            ) : (
              <button
                type="button"
                onClick={() => scrollToSection('features')}
                className="btn-secondary px-6 py-3.5 text-sm"
              >
                Explore Features
              </button>
            )}
          </div>
        </motion.div>

        {/* Guest Roadmap Generator Form */}
        <motion.form
          id="generator"
          onSubmit={handleGenerate}
          noValidate
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.08 }}
          className="mx-auto mt-14 scroll-mt-24 max-w-5xl rounded-3xl border border-[#C5CCD3] bg-[#F1F3F5] p-6 shadow-2xl sm:p-10"
        >
          <div className="mb-8 flex flex-col justify-between gap-3 border-b border-[#C5CCD3] pb-6 sm:flex-row sm:items-center">
            <div>
              <div className="text-[11px] font-semibold uppercase tracking-widest text-[#5B6670]">
                Instant Guest Generator
              </div>
              <h2 className="mt-1 font-display text-xl font-bold tracking-tight text-[#0A0A0A]">
                Configure Your Placement Blueprint
              </h2>
              <p className="mt-1 text-xs text-[#5B6670]">
                No sign-up needed. Generate and launch your interactive dashboard immediately.
              </p>
            </div>
            <div className="rounded-xl border border-[#C5CCD3] bg-[#DCE6F2] px-4 py-2.5 text-xs text-slate-700">
              Preview: <span className="font-bold text-[#0A0A0A]">{previewDays} Days</span> ·{' '}
              <span className="font-bold text-[#0A0A0A]">{selectedDomain}</span>
              {effectiveDegree && (
                <>
                  {' '}
                  · <span className="font-bold text-[#0A0A0A]">{effectiveDegree}</span>
                </>
              )}
            </div>
          </div>

          <div className="space-y-8">
            {/* 1. Select Your Degree */}
            <div>
              <label className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-[#0A0A0A]">
                <GraduationCap className="h-3.5 w-3.5 text-[#0A0A0A]" />
                1. Select Your Degree
              </label>
              <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3 lg:grid-cols-5">
                {DEGREES.map((deg) => {
                  const active = selectedDegree === deg;
                  return (
                    <button
                      type="button"
                      key={deg}
                      onClick={() => {
                        setSelectedDegree(deg);
                        setDegreeError('');
                      }}
                      className={`rounded-2xl border px-3.5 py-3 text-left transition-all ${
                        active
                          ? 'border-[#0A0A0A] bg-[#0A0A0A] text-white'
                          : 'border-[#C5CCD3] bg-[#E6E9ED] text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6]'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-semibold">{deg}</span>
                        {active && <Check className="h-3.5 w-3.5 shrink-0 text-white" />}
                      </div>
                    </button>
                  );
                })}
              </div>

              {selectedDegree === 'Other' && (
                <div className="mt-3 flex flex-col gap-2 rounded-2xl border border-[#C5CCD3] bg-[#E6E9ED] p-3.5 sm:flex-row sm:items-center">
                  <label htmlFor="other-degree-input" className="text-xs font-semibold text-[#0A0A0A] shrink-0">
                    Specify Degree:
                  </label>
                  <input
                    id="other-degree-input"
                    type="text"
                    maxLength={120}
                    value={otherDegree}
                    onChange={(e) => {
                      setOtherDegree(e.target.value);
                      if (e.target.value.trim()) setDegreeError('');
                    }}
                    placeholder="e.g. B.Com, BBA, Integrated M.Tech"
                    className="input-mono py-2 text-xs"
                  />
                </div>
              )}

              {degreeError && (
                <p role="alert" className="mt-2 text-xs font-medium text-red-700">
                  {degreeError}
                </p>
              )}
            </div>

            {/* 2. Career Domain */}
            <div>
              <label className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-[#0A0A0A]">
                <Layers className="h-3.5 w-3.5 text-[#0A0A0A]" />
                2. Select Career Domain
              </label>
              <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
                {DOMAINS.map((dom) => {
                  const active = selectedDomain === dom.id;
                  return (
                    <button
                      type="button"
                      key={dom.id}
                      onClick={() => setSelectedDomain(dom.id)}
                      className={`group rounded-2xl border p-4 text-left transition-all ${
                        active
                          ? 'border-[#0A0A0A] bg-[#0A0A0A] text-white'
                          : 'border-[#C5CCD3] bg-[#E6E9ED] text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6]'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className={`text-sm font-semibold ${active ? 'text-white' : 'text-[#0A0A0A]'}`}>
                          {dom.name}
                        </span>
                        <div
                          className={`flex h-4 w-4 shrink-0 items-center justify-center rounded-full border ${
                            active
                              ? 'border-white bg-white text-[#0A0A0A]'
                              : 'border-slate-400 group-hover:border-[#0A0A0A]'
                          }`}
                        >
                          {active && <Check className="h-2.5 w-2.5 stroke-[3]" />}
                        </div>
                      </div>
                      <p className={`mt-1.5 text-[11px] leading-relaxed ${active ? 'text-neutral-300' : 'text-[#5B6670]'}`}>
                        {dom.tagline}
                      </p>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* 3. Preparation Duration: 30, 60, 90, 120 days + Custom Fix Days */}
            <div>
              <label className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-[#0A0A0A]">
                <Clock className="h-3.5 w-3.5 text-[#0A0A0A]" />
                3. Select Preparation Duration
              </label>
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                {DURATION_PRESETS.map((item) => {
                  const active = !isCustomActive && presetDays === item.value;
                  return (
                    <button
                      type="button"
                      key={item.value}
                      onClick={() => handleSelectPreset(item.value)}
                      className={`rounded-2xl border p-4 text-left transition-all ${
                        active
                          ? 'border-[#0A0A0A] bg-[#0A0A0A] text-white'
                          : 'border-[#C5CCD3] bg-[#E6E9ED] text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6]'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-bold">{item.label}</span>
                        {active && <Check className="h-4 w-4 text-white" />}
                      </div>
                      <div className={`mt-1 text-[11px] ${active ? 'text-neutral-300' : 'text-[#5B6670]'}`}>
                        {item.desc}
                      </div>
                    </button>
                  );
                })}
              </div>

              <div className="mt-3 rounded-2xl border border-[#C5CCD3] bg-[#E6E9ED] p-4">
                <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                  <label htmlFor="custom-days-input" className="text-xs font-semibold text-[#0A0A0A]">
                    Or enter your own number of days
                  </label>
                  <div className="flex items-center gap-2.5">
                    <input
                      id="custom-days-input"
                      type="number"
                      min={7}
                      max={365}
                      step={1}
                      value={customDaysInput}
                      onChange={(e) => handleCustomDaysChange(e.target.value)}
                      placeholder="e.g. 45"
                      className="input-mono w-32 py-2 text-sm font-semibold"
                    />
                    <span className="text-xs text-[#5B6670]">days (7–365)</span>
                  </div>
                </div>
                {durationError && (
                  <p role="alert" className="mt-2 text-xs font-medium text-red-700">
                    {durationError}
                  </p>
                )}
              </div>
            </div>

            {/* 4. Skill Level & 5. Daily Study Hours */}
            <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
              <div>
                <label className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-[#0A0A0A]">
                  <Target className="h-3.5 w-3.5 text-[#0A0A0A]" />
                  4. Select Skill Level
                </label>
                <div className="grid grid-cols-3 gap-2.5">
                  {SKILL_LEVELS.map((lvl) => {
                    const active = skillLevel === lvl.id;
                    return (
                      <button
                        type="button"
                        key={lvl.id}
                        onClick={() => setSkillLevel(lvl.id)}
                        className={`rounded-2xl border p-3.5 text-left transition-all ${
                          active
                            ? 'border-[#0A0A0A] bg-[#0A0A0A] text-white'
                            : 'border-[#C5CCD3] bg-[#E6E9ED] text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6]'
                        }`}
                      >
                        <div className="text-xs font-bold">{lvl.label}</div>
                        <div className={`mt-1 text-[10px] leading-snug ${active ? 'text-neutral-300' : 'text-[#5B6670]'}`}>
                          {lvl.desc}
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>

              <div>
                <label className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-widest text-[#0A0A0A]">
                  <SlidersHorizontal className="h-3.5 w-3.5 text-[#0A0A0A]" />
                  5. Select Daily Study Hours
                </label>
                <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-4">
                  {DAILY_HOURS.map((hr) => {
                    const active = dailyHours === hr.id;
                    return (
                      <button
                        type="button"
                        key={hr.id}
                        onClick={() => setDailyHours(hr.id)}
                        className={`rounded-2xl border p-3.5 text-left transition-all ${
                          active
                            ? 'border-[#0A0A0A] bg-[#0A0A0A] text-white'
                            : 'border-[#C5CCD3] bg-[#E6E9ED] text-[#0A0A0A] hover:border-[#0A0A0A] hover:bg-[#DDE1E6]'
                        }`}
                      >
                        <div className="text-xs font-bold">{hr.label}</div>
                        <div className={`mt-1 text-[10px] leading-snug ${active ? 'text-neutral-300' : 'text-[#5B6670]'}`}>
                          {hr.desc}
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>
            </div>

            {error && (
              <div
                role="alert"
                className="flex flex-col justify-between gap-3 rounded-xl border border-red-400 bg-red-50 px-4 py-3 text-xs text-red-900 sm:flex-row sm:items-center"
              >
                <span>{error}</span>
                <button
                  type="button"
                  disabled={generating}
                  onClick={runGeneration}
                  className="inline-flex shrink-0 items-center gap-1.5 rounded-lg bg-[#0A0A0A] px-3 py-1.5 text-xs font-semibold text-white hover:bg-neutral-800 disabled:opacity-50"
                >
                  <RefreshCw className={`h-3.5 w-3.5 ${generating ? 'animate-spin' : ''}`} />
                  {generating ? 'Retrying...' : 'Retry'}
                </button>
              </div>
            )}

            {/* Primary CTA */}
            <div className="flex flex-col items-center justify-between gap-4 border-t border-[#C5CCD3] pt-6 sm:flex-row">
              <div className="text-xs text-[#5B6670]">
                Includes {previewDays} daily modules, coding arena, interview prep, aptitude quizzes, PHOENIX.AI mentor &amp; PDF export.
              </div>
              <button type="submit" className="btn-primary w-full px-8 py-4 text-sm tracking-wide sm:w-auto">
                GENERATE MY ROADMAP
                <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        </motion.form>

        {/* Features Section */}
        <section id="features" className="mx-auto mt-24 scroll-mt-24 max-w-6xl">
          <div className="mb-10 text-center">
            <div className="text-[11px] font-semibold uppercase tracking-widest text-slate-700">
              Platform Capabilities
            </div>
            <h2 className="mt-2 font-display text-2xl font-bold tracking-tight text-[#0A0A0A] sm:text-3xl">
              Everything Required to Clear Campus Placements
            </h2>
            <p className="mx-auto mt-2 max-w-xl text-xs leading-relaxed text-slate-700 sm:text-sm">
              Every module works immediately in Guest mode and syncs seamlessly to PostgreSQL if you create an account.
            </p>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {FEATURES_LIST.map((feat) => {
              const Icon = feat.icon;
              return (
                <div key={feat.title} className="card-mono p-6">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[#C5CCD3] bg-[#DCE6F2]">
                    <Icon className="h-5 w-5 text-[#0A0A0A]" />
                  </div>
                  <h3 className="mt-4 font-display text-base font-bold text-[#0A0A0A]">{feat.title}</h3>
                  <p className="mt-2 text-xs leading-relaxed text-[#5B6670]">{feat.desc}</p>
                </div>
              );
            })}
          </div>
        </section>

        {/* About & 4-Phase Architecture Section */}
        <section id="about" className="mx-auto mt-24 scroll-mt-24 max-w-6xl">
          <div className="rounded-3xl border border-[#C5CCD3] bg-[#EEF0F3] p-6 sm:p-10 shadow-sm">
            <div className="flex flex-col justify-between gap-4 border-b border-[#C5CCD3] pb-6 md:flex-row md:items-end">
              <div className="max-w-2xl">
                <div className="text-[11px] font-semibold uppercase tracking-widest text-[#5B6670]">
                  About IDESTIN 360
                </div>
                <h2 className="mt-2 font-display text-2xl font-bold tracking-tight text-[#0A0A0A]">
                  Built Around a Proven Four-Phase Placement Architecture
                </h2>
                <p className="mt-2 text-xs leading-relaxed text-[#5B6670] sm:text-sm">
                  Instead of scattered tutorials, IDESTIN 360 sequences your preparation across four focused stages—taking you from core CS fundamentals to shipped projects and final mock interviews.
                </p>
              </div>
              <div className="flex items-center gap-2 text-xs text-[#0A0A0A] font-medium">
                <BarChart3 className="h-4 w-4 text-[#0A0A0A]" />
                <span>Guest-ready &amp; Account-syncable</span>
              </div>
            </div>

            <div className="mt-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
              {PHASE_META.map((phase) => (
                <div key={phase.phaseNumber} className="rounded-2xl border border-[#C5CCD3] bg-[#E6E9ED] p-5">
                  <div className="flex items-center justify-between text-[11px] font-semibold">
                    <span className="text-[#0A0A0A]">{phase.code}</span>
                    <span className="rounded-md border border-[#C5CCD3] bg-[#F1F3F5] px-2 py-0.5 text-slate-700">
                      {phase.rangeLabel}
                    </span>
                  </div>
                  <div className="mt-3 font-display text-sm font-bold tracking-tight text-[#0A0A0A]">
                    {phase.title}
                  </div>
                  <p className="mt-2 text-xs leading-relaxed text-[#5B6670]">{phase.description}</p>
                </div>
              ))}
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-[#C5CCD3] bg-[#EEF0F3]/95 py-8">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-6 text-xs text-[#5B6670] sm:flex-row">
          <div className="flex items-center gap-2.5">
            <span className="inline-flex h-6 w-6 items-center justify-center rounded bg-[#0A0A0A] text-[9px] font-extrabold text-white">
              360
            </span>
            <span className="font-semibold tracking-wider text-[#0A0A0A]">IDESTIN 360</span>
            <span className="text-[#5B6670]">· Campus Placement Platform</span>
          </div>
          <div className="flex items-center gap-5">
            <button type="button" onClick={() => scrollToSection('home')} className="hover:text-[#0A0A0A]">
              Home
            </button>
            <button type="button" onClick={() => scrollToSection('features')} className="hover:text-[#0A0A0A]">
              Features
            </button>
            <button type="button" onClick={() => scrollToSection('about')} className="hover:text-[#0A0A0A]">
              About
            </button>
            {!user && (
              <button type="button" onClick={() => navigate('/signin')} className="hover:text-[#0A0A0A]">
                Sign In
              </button>
            )}
          </div>
        </div>
      </footer>
    </div>
  );
}
