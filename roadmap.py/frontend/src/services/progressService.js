import { api } from '../api/client';
import {
  clearGuestStreakRecord,
  getGuestStreakRecord,
  recordStreakActivity,
} from '../utils/streakStorage';

export const GUEST_KEYS = {
  ROADMAP: 'cp90_guest_roadmap',
  PROGRESS: 'cp90_guest_progress',
  PREFERENCES: 'cp90_guest_preferences',
};

const QUOTES = [
  { text: 'Discipline is choosing between what you want now and what you want most.', author: 'Abraham Lincoln' },
  { text: 'Amateurs sit and wait for inspiration; the rest of us just get up and go to work.', author: 'Stephen King' },
  { text: 'We are what we repeatedly do. Excellence, then, is not an act, but a habit.', author: 'Will Durant' },
  { text: 'Simplicity is prerequisite for reliability.', author: 'Edsger W. Dijkstra' },
  { text: 'First, solve the problem. Then, write the code.', author: 'John Johnson' },
  { text: 'Success is the sum of small efforts, repeated day in and day out.', author: 'Robert Collier' },
];

function makeId(prefix) {
  if (typeof crypto !== 'undefined' && crypto.randomUUID) {
    return `${prefix}_${crypto.randomUUID().replace(/-/g, '').slice(0, 16)}`;
  }
  return `${prefix}_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 8)}`;
}

function readJson(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch {
    return fallback;
  }
}

function writeJson(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // ignore quota errors
  }
}

function defaultGuestProgress() {
  return {
    coding: {},
    technical: {},
    hr: {},
    aptitude: [],
    projects: {},
    resume_items: {},
    resume_bullets: [],
    mock_interviews: [],
    learning_history: [],
  };
}

export function getGuestRoadmap() {
  return readJson(GUEST_KEYS.ROADMAP, null);
}

export function saveGuestRoadmap(roadmap) {
  writeJson(GUEST_KEYS.ROADMAP, roadmap);
}

export function getGuestProgress() {
  return { ...defaultGuestProgress(), ...(readJson(GUEST_KEYS.PROGRESS, {}) || {}) };
}

export function saveGuestProgress(progress) {
  writeJson(GUEST_KEYS.PROGRESS, progress);
}

export function getGuestPreferences() {
  return readJson(GUEST_KEYS.PREFERENCES, null);
}

export function saveGuestPreferences(prefs) {
  writeJson(GUEST_KEYS.PREFERENCES, prefs);
}

export function hasGuestData() {
  const rm = getGuestRoadmap();
  const prog = getGuestProgress();
  const prefs = getGuestPreferences();
  const streak = getGuestStreakRecord();
  const hasProgress =
    Object.keys(prog.coding || {}).length > 0 ||
    Object.keys(prog.technical || {}).length > 0 ||
    Object.keys(prog.hr || {}).length > 0 ||
    (prog.aptitude || []).length > 0 ||
    Object.keys(prog.projects || {}).length > 0 ||
    Object.keys(prog.resume_items || {}).length > 0 ||
    (prog.resume_bullets || []).length > 0 ||
    (prog.mock_interviews || []).length > 0 ||
    (streak.activeDates || []).length > 0;
  return Boolean(rm || hasProgress || prefs);
}

export function clearGuestData() {
  try {
    localStorage.removeItem(GUEST_KEYS.ROADMAP);
    localStorage.removeItem(GUEST_KEYS.PROGRESS);
    localStorage.removeItem(GUEST_KEYS.PREFERENCES);
    clearGuestStreakRecord();
  } catch {
    // ignore
  }
}

export function getGuestMigrationPayload(conflictResolution = 'ask') {
  const rm = getGuestRoadmap();
  const prog = getGuestProgress();
  const prefs = getGuestPreferences();
  const streak = getGuestStreakRecord();
  const mergedPrefs =
    prefs || (streak.activeDates || []).length > 0
      ? {
          ...(prefs || {}),
          ...((streak.activeDates || []).length > 0 ? { learning_streak: streak } : {}),
        }
      : null;

  const codingList = Object.entries(prog.coding || {}).map(([challenge_id, val]) => ({
    challenge_id,
    domain: val.domain || rm?.domain || 'general',
    code: val.code || '',
    solved: Boolean(val.solved),
  }));

  return {
    roadmap: rm
      ? {
          client_roadmap_id: rm.client_roadmap_id || makeId('rm'),
          domain: rm.domain,
          duration_days: rm.duration_days,
          skill_level: rm.skill_level,
          daily_hours: rm.daily_hours,
          degree: rm.degree || null,
          created_at: rm.created_at,
          days: rm.days || [],
        }
      : null,
    progress: {
      coding: codingList,
      technical: prog.technical || {},
      hr: prog.hr || {},
      aptitude: prog.aptitude || [],
      projects: prog.projects || {},
      resume_items: prog.resume_items || {},
      resume_bullets: prog.resume_bullets || [],
      mock_interviews: prog.mock_interviews || [],
      learning_history: prog.learning_history || [],
    },
    preferences: mergedPrefs,
    conflict_resolution: conflictResolution,
  };
}

function appendGuestHistory(prog, event_type, title, domain = '', metadata_json = {}) {
  const list = Array.isArray(prog.learning_history) ? [...prog.learning_history] : [];
  list.unshift({
    client_event_id: makeId('ev'),
    event_type,
    title,
    domain,
    metadata_json,
    created_at: new Date().toISOString(),
  });
  prog.learning_history = list.slice(0, 50);
}

export function computeGuestAnalytics(roadmap) {
  const prog = getGuestProgress();
  const days = roadmap?.days || [];
  const totalDays = days.length;
  const completedDays = days.filter((d) => d.is_completed);
  const roadmapPct = totalDays ? (completedDays.length / totalDays) * 100 : 0;

  const today = new Date();
  const dayCounts = {};
  const labels = [];
  for (let offset = 6; offset >= 0; offset -= 1) {
    const dt = new Date(today);
    dt.setDate(today.getDate() - offset);
    const iso = dt.toISOString().slice(0, 10);
    dayCounts[iso] = 0;
    labels.push({
      iso,
      label: dt.toLocaleDateString('en-US', { weekday: 'short' }),
    });
  }

  const completedDates = new Set();
  for (const d of completedDays) {
    if (d.completed_at) {
      const iso = String(d.completed_at).slice(0, 10);
      completedDates.add(iso);
      if (iso in dayCounts) dayCounts[iso] += 1;
    }
  }

  let streak = 0;
  const cursor = new Date(today);
  if (!completedDates.has(cursor.toISOString().slice(0, 10))) {
    cursor.setDate(cursor.getDate() - 1);
  }
  while (completedDates.has(cursor.toISOString().slice(0, 10))) {
    streak += 1;
    cursor.setDate(cursor.getDate() - 1);
  }
  if (streak === 0 && completedDays.length > 0) {
    streak = completedDates.size || 1;
  }

  const codingSolved = Object.values(prog.coding || {}).filter((c) => c?.solved).length;
  const codingPct = Math.min(100, (codingSolved / 3) * 100);

  const techDone = Object.values(prog.technical || {}).filter(Boolean).length;
  const techPct = Math.min(100, (techDone / 5) * 100);

  const aptList = (prog.aptitude || []).slice(0, 5);
  const aptPct = aptList.length
    ? aptList.reduce((acc, a) => acc + (a.score / Math.max(1, a.total)) * 100, 0) / aptList.length
    : 0;

  const resumeDone = Object.values(prog.resume_items || {}).filter(Boolean).length;
  const resumePct = Math.min(100, (resumeDone / 6) * 100);

  const mocks = (prog.mock_interviews || []).slice(0, 5);
  const mockPct = mocks.length ? mocks.reduce((acc, m) => acc + (m.score || 0), 0) / mocks.length : 0;

  const readiness = Math.round(
    0.35 * roadmapPct +
      0.20 * codingPct +
      0.15 * techPct +
      0.10 * aptPct +
      0.10 * resumePct +
      0.10 * mockPct
  );

  const quoteIdx = Math.floor(Date.now() / 86400000) % QUOTES.length;

  return {
    current_streak: streak,
    placement_readiness_score: Math.min(100, readiness),
    readiness_breakdown: {
      roadmap_pct: Number(roadmapPct.toFixed(1)),
      coding_pct: Number(codingPct.toFixed(1)),
      technical_pct: Number(techPct.toFixed(1)),
      aptitude_pct: Number(aptPct.toFixed(1)),
      resume_pct: Number(resumePct.toFixed(1)),
      mock_pct: Number(mockPct.toFixed(1)),
    },
    weekly_progress: labels.map((l) => ({
      label: l.label,
      date: l.iso,
      completed: dayCounts[l.iso] || 0,
    })),
    daily_quote: QUOTES[quoteIdx],
  };
}

/**
 * Unified Progress Service Layer
 * Exposes a single interface for dashboard components across Guest (localStorage)
 * and Authenticated (PostgreSQL API) modes.
 */
export const progressService = {
  async generateRoadmap(config, isAuthenticated) {
    const payload = {
      ...config,
      client_roadmap_id: config.client_roadmap_id || makeId('rm'),
    };
    const created = await api.generateRoadmap(payload);
    if (!isAuthenticated) {
      saveGuestRoadmap(created);
      saveGuestPreferences({
        domain: config.domain,
        duration_days: config.duration_days,
        skill_level: config.skill_level,
        daily_hours: config.daily_hours,
        degree: config.degree || null,
      });
    }
    return created;
  },

  async toggleDayCompletion(roadmap, dayNumber, completed, notes, isAuthenticated) {
    if (isAuthenticated && roadmap?.id) {
      const res = await api.toggleDayCompletion(roadmap.id, dayNumber, completed, notes);
      if (completed) recordStreakActivity(true);
      return res;
    }
    const current = getGuestRoadmap() || roadmap;
    if (!current) return null;
    let updatedDay = null;
    const nextDays = (current.days || []).map((d) => {
      if (d.day_number !== dayNumber) return d;
      updatedDay = {
        ...d,
        is_completed: completed,
        completed_at: completed ? new Date().toISOString() : null,
        user_notes: notes !== undefined ? notes : d.user_notes || '',
      };
      return updatedDay;
    });
    const nextRm = {
      ...current,
      completed_days: nextDays.filter((d) => d.is_completed).length,
      days: nextDays,
    };
    saveGuestRoadmap(nextRm);
    if (completed && updatedDay) {
      const prog = getGuestProgress();
      appendGuestHistory(
        prog,
        'day_completed',
        `Completed Day ${dayNumber}: ${updatedDay.topic}`,
        current.domain,
        { day_number: dayNumber }
      );
      saveGuestProgress(prog);
      recordStreakActivity(false);
    }
    return updatedDay;
  },

  async downloadRoadmapPdf(roadmap, isAuthenticated) {
    if (isAuthenticated && roadmap?.id) {
      return api.downloadPdf(roadmap.id);
    }
    return api.downloadGuestPdf({
      domain: roadmap.domain,
      duration_days: roadmap.duration_days,
      skill_level: roadmap.skill_level,
      daily_hours: roadmap.daily_hours,
      days: roadmap.days || [],
    });
  },

  async getDashboardAnalytics(roadmap, isAuthenticated) {
    if (isAuthenticated) {
      return api.getDashboardAnalytics();
    }
    return computeGuestAnalytics(roadmap);
  },

  async getCodingChallenges(domain, isAuthenticated, options = {}) {
    const res = await api.getCodingChallenges(domain, options);
    if (isAuthenticated) return res;
    const prog = getGuestProgress();
    return {
      items: (res.items || []).map((ch) => {
        const local = prog.coding?.[ch.id];
        return local
          ? { ...ch, solved: Boolean(local.solved), user_code: local.code ?? ch.starter_code }
          : ch;
      }),
    };
  },

  async solveCodingChallenge(challengeId, code, domain, isAuthenticated) {
    if (isAuthenticated) {
      const res = await api.solveCodingChallenge(challengeId, code, domain);
      recordStreakActivity(true);
      return res;
    }
    const prog = getGuestProgress();
    const wasSolved = Boolean(prog.coding?.[challengeId]?.solved);
    prog.coding = {
      ...(prog.coding || {}),
      [challengeId]: { code, solved: true, domain: domain || 'general' },
    };
    if (!wasSolved) {
      appendGuestHistory(prog, 'coding_solved', `Solved coding challenge: ${challengeId}`, domain);
    }
    saveGuestProgress(prog);
    recordStreakActivity(false);
    return { challenge_id: challengeId, solved: true };
  },

  async getTechnicalQuestions(domain, isAuthenticated) {
    const res = await api.getTechnicalQuestions(domain);
    if (isAuthenticated) return res;
    const prog = getGuestProgress();
    return {
      items: (res.items || []).map((q) => ({
        ...q,
        practiced: Boolean(prog.technical?.[q.id]),
      })),
    };
  },

  async toggleTechnicalQuestion(questionId, isAuthenticated) {
    if (isAuthenticated) {
      const res = await api.toggleTechnicalQuestion(questionId);
      if (res?.practiced) recordStreakActivity(true);
      return res;
    }
    const prog = getGuestProgress();
    const nextVal = !prog.technical?.[questionId];
    prog.technical = { ...(prog.technical || {}), [questionId]: nextVal };
    saveGuestProgress(prog);
    if (nextVal) recordStreakActivity(false);
    return { question_id: questionId, practiced: nextVal };
  },

  async getHrQuestions(isAuthenticated) {
    const res = await api.getHrQuestions();
    if (isAuthenticated) return res;
    const prog = getGuestProgress();
    return {
      items: (res.items || []).map((q) => ({
        ...q,
        user_answer: prog.hr?.[q.id] || '',
      })),
    };
  },

  async saveHrAnswer(questionId, answer, isAuthenticated) {
    if (isAuthenticated) {
      return api.saveHrAnswer(questionId, answer);
    }
    const prog = getGuestProgress();
    prog.hr = { ...(prog.hr || {}), [questionId]: answer };
    saveGuestProgress(prog);
    return { question_id: questionId, saved: true };
  },

  async getAptitudeQuiz(category) {
    return api.getAptitudeQuiz(category);
  },

  async submitAptitudeAttempt(payload, isAuthenticated) {
    const attemptId = payload.client_attempt_id || makeId('att');
    if (isAuthenticated) {
      const res = await api.submitAptitudeAttempt({ ...payload, client_attempt_id: attemptId });
      recordStreakActivity(true);
      return res;
    }
    const prog = getGuestProgress();
    const record = {
      client_attempt_id: attemptId,
      category: payload.category,
      score: payload.score,
      total: payload.total,
      created_at: new Date().toISOString(),
    };
    prog.aptitude = [record, ...(prog.aptitude || [])].slice(0, 30);
    appendGuestHistory(
      prog,
      'quiz_submitted',
      `Aptitude Quiz (${payload.category}): ${payload.score}/${payload.total}`,
      'Aptitude',
      record
    );
    saveGuestProgress(prog);
    recordStreakActivity(false);
    return record;
  },

  async getProjects(domain, isAuthenticated) {
    const res = await api.getProjects(domain);
    if (isAuthenticated) return res;
    const prog = getGuestProgress();
    return {
      items: (res.items || []).map((p) => ({
        ...p,
        status: prog.projects?.[p.id] || 'Not Started',
      })),
    };
  },

  async updateProjectStatus(projectId, status, isAuthenticated) {
    if (isAuthenticated) {
      return api.updateProjectStatus(projectId, status);
    }
    const prog = getGuestProgress();
    prog.projects = { ...(prog.projects || {}), [projectId]: status };
    saveGuestProgress(prog);
    return { project_id: projectId, status };
  },

  async getResumeChecklist(isAuthenticated) {
    const res = await api.getResumeChecklist();
    if (isAuthenticated) return res;
    const prog = getGuestProgress();
    return {
      items: (res.items || []).map((it) => ({
        ...it,
        checked: Boolean(prog.resume_items?.[it.id]),
      })),
      bullets: prog.resume_bullets || [],
    };
  },

  async toggleResumeItem(itemId, isAuthenticated) {
    if (isAuthenticated) {
      return api.toggleResumeItem(itemId);
    }
    const prog = getGuestProgress();
    const nextVal = !prog.resume_items?.[itemId];
    prog.resume_items = { ...(prog.resume_items || {}), [itemId]: nextVal };
    saveGuestProgress(prog);
    return { item_id: itemId, checked: nextVal };
  },

  async saveResumeBullets(bullets, isAuthenticated) {
    if (isAuthenticated) {
      return api.saveResumeBullets(bullets);
    }
    const prog = getGuestProgress();
    prog.resume_bullets = bullets;
    saveGuestProgress(prog);
    return { bullets };
  },

  async getMockInterviews(domain, isAuthenticated) {
    const res = await api.getMockInterviews(domain);
    if (isAuthenticated) return res;
    const prog = getGuestProgress();
    return {
      prompts: res.prompts || [],
      history: prog.mock_interviews || [],
    };
  },

  async submitMockInterview(payload, isAuthenticated) {
    const sessionId = payload.client_session_id || makeId('mock');
    if (isAuthenticated) {
      const res = await api.submitMockInterview({ ...payload, client_session_id: sessionId });
      recordStreakActivity(true);
      return res;
    }
    const prog = getGuestProgress();
    const row = {
      id: sessionId,
      client_session_id: sessionId,
      domain: payload.domain,
      round_type: payload.round_type,
      score: payload.score,
      notes: payload.notes || '',
      duration_minutes: payload.duration_minutes || 10,
      created_at: new Date().toISOString(),
    };
    prog.mock_interviews = [row, ...(prog.mock_interviews || [])].slice(0, 20);
    appendGuestHistory(
      prog,
      'mock_completed',
      `Mock Interview (${payload.round_type}): ${payload.score}%`,
      payload.domain,
      { score: payload.score }
    );
    saveGuestProgress(prog);
    recordStreakActivity(false);
    return row;
  },
};
