import React, { useState, useEffect } from 'react';
import { CheckCircle2, X } from 'lucide-react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { RouterProvider, useRouter } from './context/RouterContext';
import Sidebar from './components/Sidebar';
import SaveProgressModal from './components/SaveProgressModal';
import MigrationConflictModal from './components/MigrationConflictModal';
import CareerBuddyWidget from './components/CareerBuddyWidget';
import DayDetailModal from './components/DayDetailModal';
import LoadingScreen from './components/LoadingScreen';
import LandingPage from './pages/LandingPage';
import SignInPage from './pages/SignInPage';
import SignUpPage from './pages/SignUpPage';
import ForgotPasswordPage from './pages/ForgotPasswordPage';
import OverviewPage from './pages/OverviewPage';
import RoadmapPage from './pages/RoadmapPage';
import DailyTasksPage from './pages/DailyTasksPage';
import CodingPracticePage from './pages/CodingPracticePage';
import InterviewPrepPage from './pages/InterviewPrepPage';
import ProjectsPage from './pages/ProjectsPage';
import ResumeBuilderPage from './pages/ResumeBuilderPage';
import SavedRoadmapsPage from './pages/SavedRoadmapsPage';
import AnalyticsPage from './pages/AnalyticsPage';
import SettingsPage from './pages/SettingsPage';

function DashboardWorkspace({ initialTab = 'overview' }) {
  const {
    user,
    roadmap,
    analytics,
    toggleDayCompletion,
    refreshWorkspace,
  } = useAuth();
  const { navigate } = useRouter();

  const [activePage, setActivePage] = useState(initialTab);
  const [selectedDayNum, setSelectedDayNum] = useState(null);

  useEffect(() => {
    setActivePage(initialTab);
  }, [initialTab]);

  const selectedDay =
    selectedDayNum && roadmap?.days
      ? roadmap.days.find((d) => d.day_number === selectedDayNum) || null
      : null;

  // If user/guest lands directly on /dashboard without any roadmap yet, handle gracefully
  if (!roadmap && activePage !== 'saved-roadmaps' && activePage !== 'analytics' && activePage !== 'settings') {
    return (
      <div className="min-h-screen bg-grid-mono text-[#0A0A0A] flex items-center justify-center px-4">
        <div className="max-w-md w-full rounded-3xl border border-[#C5CCD3] bg-[#F1F3F5] p-8 text-center shadow-sm">
          <div className="mx-auto mb-4 flex h-10 w-10 items-center justify-center rounded-xl bg-[#0A0A0A] text-white font-display text-sm font-extrabold">
            360
          </div>
          <h1 className="font-display text-xl font-bold text-[#0A0A0A]">No Active Roadmap Yet</h1>
          <p className="mt-2 text-xs leading-relaxed text-[#5B6670]">
            {user
              ? 'Generate a new personalized placement roadmap or activate one from your saved roadmaps.'
              : 'Generate your personalized placement roadmap in seconds—no account required.'}
          </p>
          <div className="mt-6 flex flex-wrap justify-center gap-3">
            <button type="button" onClick={() => navigate('/#generator')} className="btn-primary text-xs">
              Generate My Roadmap
            </button>
            {user && (
              <button type="button" onClick={() => setActivePage('saved-roadmaps')} className="btn-secondary text-xs">
                View Saved Roadmaps
              </button>
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-grid-mono text-[#0A0A0A]">
      <Sidebar
        activePage={activePage}
        onNavigate={(page) => setActivePage(page)}
        onNewRoadmap={() => navigate('/#generator')}
      />

      <main className="lg:pl-64">
        <div className="mx-auto max-w-7xl px-4 py-6 sm:px-8 sm:py-8 pb-24">
          {activePage === 'overview' && (
            <OverviewPage
              roadmap={roadmap}
              analytics={analytics}
              onSelectDay={(d) => setSelectedDayNum(d.day_number)}
              onToggleDay={toggleDayCompletion}
              onNavigate={(p) => setActivePage(p)}
            />
          )}

          {activePage === 'roadmap' && (
            <RoadmapPage
              roadmap={roadmap}
              onSelectDay={(d) => setSelectedDayNum(d.day_number)}
              onToggleDay={toggleDayCompletion}
            />
          )}

          {activePage === 'daily-tasks' && (
            <DailyTasksPage roadmap={roadmap} onToggleDay={toggleDayCompletion} />
          )}

          {activePage === 'coding-practice' && (
            <CodingPracticePage domain={roadmap.domain} onProgressChange={() => refreshWorkspace()} />
          )}

          {activePage === 'interview-prep' && (
            <InterviewPrepPage domain={roadmap.domain} onProgressChange={() => refreshWorkspace()} />
          )}

          {activePage === 'projects' && (
            <ProjectsPage domain={roadmap.domain} onProgressChange={() => refreshWorkspace()} />
          )}

          {activePage === 'resume-builder' && (
            <ResumeBuilderPage domain={roadmap.domain} onProgressChange={() => refreshWorkspace()} />
          )}

          {activePage === 'saved-roadmaps' && (
            <SavedRoadmapsPage onNavigate={(p) => setActivePage(p)} />
          )}

          {activePage === 'analytics' && (
            <AnalyticsPage
              roadmap={roadmap}
              analytics={analytics}
              onNavigate={(p) => setActivePage(p)}
            />
          )}

          {activePage === 'settings' && <SettingsPage onNavigate={(p) => setActivePage(p)} />}
        </div>
      </main>

      {selectedDay && (
        <DayDetailModal
          day={selectedDay}
          totalDays={roadmap.duration_days}
          onClose={() => setSelectedDayNum(null)}
          onToggleComplete={toggleDayCompletion}
          onNavigateDay={(num) => setSelectedDayNum(num)}
        />
      )}
    </div>
  );
}

function AppShell() {
  const {
    roadmap,
    loading,
    generating,
    migrationBanner,
    setMigrationBanner,
  } = useAuth();
  const { path } = useRouter();

  if (loading) {
    return (
      <LoadingScreen
        title="IDESTIN 360"
        subtitle="Preparing your placement workspace..."
      />
    );
  }

  let content = null;
  if (path === '/signin') {
    content = <SignInPage />;
  } else if (path === '/signup') {
    content = <SignUpPage />;
  } else if (path === '/forgot-password') {
    content = <ForgotPasswordPage />;
  } else if (path === '/saved-roadmaps') {
    content = <DashboardWorkspace initialTab="saved-roadmaps" />;
  } else if (path === '/analytics') {
    content = <DashboardWorkspace initialTab="analytics" />;
  } else if (path === '/dashboard') {
    content = <DashboardWorkspace initialTab="overview" />;
  } else {
    content = <LandingPage />;
  }

  return (
    <>
      {generating && <LoadingScreen />}
      <SaveProgressModal />
      <MigrationConflictModal />

      {migrationBanner && (
        <div
          role="status"
          className="fixed top-4 right-4 z-50 flex max-w-md items-start gap-3 rounded-2xl border border-[#0A0A0A] bg-[#F1F3F5] px-4 py-3 text-xs text-[#0A0A0A] shadow-2xl"
        >
          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#0A0A0A]" />
          <span className="flex-1 leading-relaxed">{migrationBanner}</span>
          <button
            type="button"
            onClick={() => setMigrationBanner('')}
            className="rounded p-0.5 text-[#5B6670] hover:text-[#0A0A0A]"
            aria-label="Dismiss notification"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        </div>
      )}

      {content}

      <CareerBuddyWidget roadmap={roadmap} />
    </>
  );
}

export default function App() {
  return (
    <RouterProvider>
      <AuthProvider>
        <AppShell />
      </AuthProvider>
    </RouterProvider>
  );
}
