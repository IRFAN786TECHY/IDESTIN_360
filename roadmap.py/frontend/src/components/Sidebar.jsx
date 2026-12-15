import React, { useState } from 'react';
import {
  LayoutDashboard,
  Map,
  CheckSquare,
  Code2,
  MessageSquare,
  FolderGit2,
  FileText,
  BarChart3,
  Layers,
  Settings,
  LogOut,
  LogIn,
  BookmarkCheck,
  Menu,
  X,
  Plus,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useRouter } from '../context/RouterContext';
import LearningStreakWidget from './LearningStreakWidget';

export const NAV_ITEMS = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'roadmap', label: 'My Roadmap', icon: Map },
  { id: 'daily-tasks', label: 'Daily Tasks', icon: CheckSquare },
  { id: 'coding-practice', label: 'Coding Practice', icon: Code2 },
  { id: 'interview-prep', label: 'Interview Preparation', icon: MessageSquare },
  { id: 'projects', label: 'Projects', icon: FolderGit2 },
  { id: 'resume-builder', label: 'Resume Builder', icon: FileText },
  { id: 'saved-roadmaps', label: 'Saved Roadmaps', icon: Layers, registeredOnly: true },
  { id: 'analytics', label: 'Progress Analytics', icon: BarChart3, registeredOnly: true },
  { id: 'settings', label: 'Settings', icon: Settings },
];

export default function Sidebar({ activePage, onNavigate, onNewRoadmap }) {
  const { user, roadmap, logout, setSaveModalOpen } = useAuth();
  const { navigate } = useRouter();
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleNav = (id) => {
    onNavigate(id);
    setMobileOpen(false);
  };

  const sidebarBody = (
    <div className="flex h-full flex-col justify-between bg-[#EEF0F3] border-r border-[#C5CCD3] px-4 py-5">
      <div className="overflow-y-auto pr-0.5">
        {/* Brand Logo */}
        <div className="mb-6 flex items-center justify-between px-2">
          <button
            type="button"
            onClick={() => navigate('/')}
            className="flex items-center gap-2.5 text-left group"
          >
            <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-[#0A0A0A] bg-[#0A0A0A] text-white font-display text-[11px] font-extrabold tracking-tighter transition-transform group-hover:scale-105">
              360
            </div>
            <div>
              <div className="font-display text-xs font-extrabold tracking-widest text-[#0A0A0A]">
                IDESTIN 360
              </div>
              <div className="text-[10px] font-medium uppercase tracking-widest text-[#5B6670]">
                {user ? 'Synced Account' : 'Guest Workspace'}
              </div>
            </div>
          </button>
          <button
            type="button"
            onClick={() => setMobileOpen(false)}
            className="rounded-lg p-1.5 text-[#5B6670] hover:bg-[#DDE1E6] hover:text-[#0A0A0A] lg:hidden"
            aria-label="Close navigation"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Active Domain Pill */}
        {roadmap && (
          <div className="mb-5 rounded-xl border border-[#C5CCD3] bg-[#DCE6F2] p-3">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-semibold uppercase tracking-widest text-[#5B6670]">
                Active Track
              </span>
              <span className="rounded-full border border-[#C5CCD3] bg-[#E6E9ED] px-2 py-0.5 text-[10px] font-semibold text-[#0A0A0A]">
                {roadmap.duration_days}D
              </span>
            </div>
            <div className="mt-1 truncate text-xs font-semibold text-[#0A0A0A]">{roadmap.domain}</div>
            <div className="mt-2 flex items-center justify-between text-[11px] text-[#5B6670]">
              <span>{roadmap.skill_level}</span>
              <span>
                {roadmap.completed_days}/{roadmap.duration_days} days
              </span>
            </div>
          </div>
        )}

        {/* Nav Links */}
        <nav className="space-y-1" aria-label="Dashboard sections">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = activePage === item.id;
            return (
              <button
                type="button"
                key={item.id}
                onClick={() => handleNav(item.id)}
                className={`flex w-full items-center justify-between gap-2 rounded-xl px-3 py-2.5 text-left text-xs font-medium transition-all ${
                  active
                    ? 'bg-[#0A0A0A] text-white font-semibold'
                    : 'text-slate-700 hover:bg-[#DDE1E6] hover:text-[#0A0A0A]'
                }`}
              >
                <span className="flex items-center gap-3 min-w-0">
                  <Icon className={`h-4 w-4 shrink-0 ${active ? 'text-white' : 'text-[#5B6670]'}`} />
                  <span className="truncate">{item.label}</span>
                </span>
                {item.registeredOnly && !user && (
                  <span className={`text-[9px] uppercase tracking-wider px-1.5 py-0.5 rounded border ${
                    active ? 'border-white/30 text-white' : 'border-[#C5CCD3] text-[#5B6670]'
                  }`}>
                    Pro
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        {/* New Roadmap Button */}
        <button
          type="button"
          onClick={() => {
            setMobileOpen(false);
            onNewRoadmap();
          }}
          className="mt-4 flex w-full items-center justify-center gap-2 rounded-xl border border-[#C5CCD3] bg-[#E6E9ED] px-3 py-2.5 text-xs font-medium text-[#0A0A0A] transition-colors hover:border-[#0A0A0A] hover:bg-[#DDE1E6]"
        >
          <Plus className="h-3.5 w-3.5" />
          New Roadmap
        </button>

        {/* Current Learning Streak & Evolving Larva Widget */}
        <LearningStreakWidget />
      </div>

      {/* User / Guest Footer */}
      <div className="mt-5 border-t border-[#C5CCD3] pt-4">
        {user ? (
          <div className="flex items-center justify-between gap-2 px-1">
            <div className="min-w-0">
              <div className="truncate text-xs font-semibold text-[#0A0A0A]">{user.full_name}</div>
              <div className="truncate text-[11px] text-[#5B6670]">{user.email}</div>
            </div>
            <button
              type="button"
              onClick={async () => {
                await logout();
                navigate('/');
              }}
              title="Sign out"
              aria-label="Sign out"
              className="rounded-lg border border-[#C5CCD3] bg-[#E6E9ED] p-2 text-slate-700 transition-colors hover:border-[#0A0A0A] hover:bg-[#DDE1E6] hover:text-[#0A0A0A]"
            >
              <LogOut className="h-3.5 w-3.5" />
            </button>
          </div>
        ) : (
          <div className="space-y-2">
            <button
              type="button"
              onClick={() => {
                setMobileOpen(false);
                setSaveModalOpen(true);
              }}
              className="btn-primary w-full py-2.5 text-xs"
            >
              <BookmarkCheck className="h-3.5 w-3.5" />
              Save My Progress
            </button>
            <button
              type="button"
              onClick={() => {
                setMobileOpen(false);
                navigate('/signin');
              }}
              className="btn-secondary w-full py-2 text-xs"
            >
              <LogIn className="h-3.5 w-3.5" />
              Sign In
            </button>
          </div>
        )}
      </div>
    </div>
  );

  return (
    <>
      {/* Mobile top bar */}
      <div className="sticky top-0 z-30 flex items-center justify-between border-b border-[#C5CCD3] bg-[#EEF0F3]/95 px-4 py-3 backdrop-blur-md lg:hidden">
        <button type="button" onClick={() => handleNav('overview')} className="flex items-center gap-2">
          <div className="flex h-7 w-7 items-center justify-center rounded-md bg-[#0A0A0A] text-white font-display text-[10px] font-extrabold">
            360
          </div>
          <span className="font-display text-xs font-extrabold tracking-widest text-[#0A0A0A]">
            IDESTIN 360
          </span>
        </button>
        <div className="flex items-center gap-2">
          {!user && (
            <button
              type="button"
              onClick={() => setSaveModalOpen(true)}
              className="rounded-lg bg-[#0A0A0A] px-2.5 py-1.5 text-[11px] font-bold text-white"
            >
              Save Progress
            </button>
          )}
          <button
            type="button"
            onClick={() => setMobileOpen(true)}
            className="rounded-lg border border-[#C5CCD3] bg-[#E6E9ED] p-2 text-[#0A0A0A]"
            aria-label="Open navigation"
          >
            <Menu className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Desktop fixed sidebar */}
      <aside className="fixed inset-y-0 left-0 z-30 hidden w-64 lg:block">{sidebarBody}</aside>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm" onClick={() => setMobileOpen(false)} />
          <div className="relative z-10 h-full w-72 max-w-[85vw]">{sidebarBody}</div>
        </div>
      )}
    </>
  );
}
