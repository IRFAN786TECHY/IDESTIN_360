import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { api, getToken, setToken } from '../api/client';
import {
  clearGuestData,
  computeGuestAnalytics,
  getGuestMigrationPayload,
  getGuestRoadmap,
  hasGuestData,
  progressService,
} from '../services/progressService';
import {
  mergeStreakRecords,
  setActiveStreakUser,
} from '../utils/streakStorage';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setAuthTokenState] = useState(() => getToken());
  const [roadmap, setRoadmap] = useState(null);
  const [allRoadmaps, setAllRoadmaps] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  // Optional "Save My Progress" modal for guests (never auto-opened)
  const [saveModalOpen, setSaveModalOpen] = useState(false);

  // Guest-to-account migration conflict & feedback banner
  const [migrationConflict, setMigrationConflict] = useState(null);
  const [migrationBanner, setMigrationBanner] = useState('');

  const syncToken = useCallback((nextToken) => {
    setToken(nextToken);
    setAuthTokenState(nextToken || null);
  }, []);

  const refreshWorkspace = useCallback(
    async (overrideUser) => {
      const activeUser = overrideUser !== undefined ? overrideUser : user;
      if (!activeUser) {
        const guestRm = getGuestRoadmap();
        setRoadmap(guestRm);
        setAllRoadmaps([]);
        setAnalytics(guestRm ? computeGuestAnalytics(guestRm) : null);
        return;
      }

      const [activeRes, listRes, analyticsRes] = await Promise.allSettled([
        api.getActiveRoadmap(),
        api.listRoadmaps(),
        api.getDashboardAnalytics(),
      ]);

      if (activeRes.status === 'fulfilled') {
        setRoadmap(activeRes.value);
      } else if (activeRes.reason?.status === 404) {
        setRoadmap(null);
      }

      if (listRes.status === 'fulfilled') {
        setAllRoadmaps(listRes.value);
      }

      if (analyticsRes.status === 'fulfilled') {
        setAnalytics(analyticsRes.value);
      }
    },
    [user]
  );

  useEffect(() => {
    setActiveStreakUser(user);
  }, [user]);

  useEffect(() => {
    async function boot() {
      try {
        const me = await api.me();
        setUser(me);
        setAuthTokenState(getToken());
        await refreshWorkspace(me);
      } catch {
        syncToken(null);
        setUser(null);
        const guestRm = getGuestRoadmap();
        setRoadmap(guestRm);
        setAnalytics(guestRm ? computeGuestAnalytics(guestRm) : null);
      } finally {
        setLoading(false);
      }
    }
    boot();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const attemptGuestMigration = useCallback(
    async (authedUser, defaultStrategy = 'ask') => {
      if (!hasGuestData()) {
        await refreshWorkspace(authedUser);
        return { status: 'none' };
      }

      const payload = getGuestMigrationPayload(defaultStrategy);
      if (payload.preferences?.learning_streak && authedUser?.preferences?.learning_streak) {
        payload.preferences.learning_streak = mergeStreakRecords(
          authedUser.preferences.learning_streak,
          payload.preferences.learning_streak
        );
      }
      const res = await api.migrateGuestData(payload);

      if (res.status === 'conflict') {
        setMigrationConflict({
          existing_roadmap: res.existing_roadmap,
          guest_roadmap_summary: res.guest_roadmap_summary,
        });
        await refreshWorkspace(authedUser);
        return res;
      }

      if (res.status === 'migrated') {
        // Clear guest localStorage keys ONLY once migration is confirmed
        clearGuestData();
        setMigrationConflict(null);
        setMigrationBanner(
          res.message || 'Your guest roadmap and progress have been saved to your account.'
        );
        const refreshedMe = await api.me().catch(() => null);
        if (refreshedMe) setUser(refreshedMe);
        await refreshWorkspace(refreshedMe || authedUser);
      }
      return res;
    },
    [refreshWorkspace]
  );

  const resolveMigrationConflict = async (strategy) => {
    const payload = getGuestMigrationPayload(strategy);
    if (payload.preferences?.learning_streak && user?.preferences?.learning_streak) {
      payload.preferences.learning_streak = mergeStreakRecords(
        user.preferences.learning_streak,
        payload.preferences.learning_streak
      );
    }
    const res = await api.migrateGuestData(payload);
    if (res.status === 'migrated') {
      clearGuestData();
      setMigrationConflict(null);
      setMigrationBanner(
        res.message || 'Your guest roadmap and progress have been synced to your account.'
      );
      const refreshedMe = await api.me().catch(() => null);
      if (refreshedMe) setUser(refreshedMe);
      await refreshWorkspace(refreshedMe || user);
    }
    return res;
  };

  const signin = async (email, password, rememberMe = false) => {
    const res = await api.signin({ email, password, remember_me: rememberMe });
    syncToken(res.access_token);
    setUser(res.user);
    setSaveModalOpen(false);
    const mig = await attemptGuestMigration(res.user, 'ask');
    return { user: res.user, migration: mig };
  };

  const signup = async (fullName, email, password) => {
    const res = await api.signup({ full_name: fullName, email, password });
    syncToken(res.access_token);
    setUser(res.user);
    setSaveModalOpen(false);
    const mig = await attemptGuestMigration(res.user, 'keep_both');
    return { user: res.user, migration: mig };
  };

  const logout = async () => {
    try {
      await api.logout();
    } catch {
      // ignore logout network hiccup
    }
    syncToken(null);
    setUser(null);
    setAllRoadmaps([]);
    setMigrationConflict(null);
    setMigrationBanner('');
    setSaveModalOpen(false);
    const guestRm = getGuestRoadmap();
    setRoadmap(guestRm);
    setAnalytics(guestRm ? computeGuestAnalytics(guestRm) : null);
  };

  const generateRoadmap = useCallback(
    async (config) => {
      setGenerating(true);
      try {
        const isAuth = Boolean(user);
        const created = await progressService.generateRoadmap(config, isAuth);
        setRoadmap(created);
        if (isAuth) {
          await refreshWorkspace(user);
        } else {
          setAnalytics(computeGuestAnalytics(created));
        }
        return created;
      } finally {
        setGenerating(false);
      }
    },
    [user, refreshWorkspace]
  );

  const toggleDayCompletion = async (dayNumber, completed, notes) => {
    if (!roadmap) return null;
    const isAuth = Boolean(user);
    const updatedDay = await progressService.toggleDayCompletion(
      roadmap,
      dayNumber,
      completed,
      notes,
      isAuth
    );
    if (!updatedDay) return null;

    let nextRoadmap = null;
    setRoadmap((prev) => {
      if (!prev) return prev;
      const days = prev.days.map((d) => (d.day_number === dayNumber ? updatedDay : d));
      const completedCount = days.filter((d) => d.is_completed).length;
      nextRoadmap = {
        ...prev,
        completed_days: completedCount,
        days,
      };
      return nextRoadmap;
    });

    if (isAuth) {
      const analyticsRes = await api.getDashboardAnalytics().catch(() => null);
      if (analyticsRes) setAnalytics(analyticsRes);
    } else {
      setAnalytics(computeGuestAnalytics(nextRoadmap || getGuestRoadmap() || roadmap));
    }
    return updatedDay;
  };

  const activateRoadmap = async (roadmapId) => {
    const activated = await api.activateRoadmap(roadmapId);
    setRoadmap(activated);
    await refreshWorkspace(user);
    return activated;
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        initializing: loading,
        isGuest: !user,
        setUser,
        roadmap,
        allRoadmaps,
        analytics,
        generating,
        saveModalOpen,
        setSaveModalOpen,
        migrationConflict,
        migrationBanner,
        setMigrationBanner,
        resolveMigrationConflict,
        signin,
        signup,
        login: signin,
        register: signup,
        logout,
        refreshWorkspace,
        toggleDayCompletion,
        activateRoadmap,
        generateRoadmap,
        generateAndActivate: generateRoadmap,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
