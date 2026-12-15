import { api } from '../api/client';

export const GUEST_STREAK_KEY = 'careerpath90_streak';
export const USER_STREAK_KEY_PREFIX = 'careerpath90_streak_user_';
export const STREAK_EVENT = 'cp90:streak-updated';

const DATE_KEY_RE = /^\d{4}-\d{2}-\d{2}$/;
const MAX_STORED_DATES = 400;

let activeUserRef = null;

export function setActiveStreakUser(user) {
  activeUserRef = user && user.id ? user : null;
  if (activeUserRef?.preferences?.learning_streak) {
    try {
      const merged = mergeStreakRecords(
        readStreakRecord(getUserStorageKey(activeUserRef.id)),
        normalizeStreakRecord(activeUserRef.preferences.learning_streak)
      );
      writeStreakRecord(getUserStorageKey(activeUserRef.id), merged);
      emitStreakUpdated({
        summary: computeStreakSummary(merged),
        increased: false,
        evolved: false,
      });
    } catch {
      // ignore non-critical streak sync errors
    }
  } else {
    emitStreakUpdated({
      summary: getStreakState(activeUserRef),
      increased: false,
      evolved: false,
    });
  }
}

export function getUserStorageKey(userId) {
  return `${USER_STREAK_KEY_PREFIX}${userId}`;
}

export function toLocalDateKey(date = new Date()) {
  try {
    const dt = date instanceof Date ? date : new Date(date);
    if (Number.isNaN(dt.getTime())) return toLocalDateKey(new Date());
    const y = dt.getFullYear();
    const m = String(dt.getMonth() + 1).padStart(2, '0');
    const d = String(dt.getDate()).padStart(2, '0');
    return `${y}-${m}-${d}`;
  } catch {
    const fallback = new Date();
    const y = fallback.getFullYear();
    const m = String(fallback.getMonth() + 1).padStart(2, '0');
    const d = String(fallback.getDate()).padStart(2, '0');
    return `${y}-${m}-${d}`;
  }
}

export function parseLocalDateKey(key) {
  if (typeof key !== 'string' || !DATE_KEY_RE.test(key)) return null;
  const [y, m, d] = key.split('-').map(Number);
  // Noon local time prevents DST 23h/25h transitions from shifting calendar days
  const dt = new Date(y, m - 1, d, 12, 0, 0, 0);
  if (
    Number.isNaN(dt.getTime()) ||
    dt.getFullYear() !== y ||
    dt.getMonth() !== m - 1 ||
    dt.getDate() !== d
  ) {
    return null;
  }
  return dt;
}

export function shiftDateKey(key, deltaDays) {
  const dt = parseLocalDateKey(key);
  if (!dt) return null;
  dt.setDate(dt.getDate() + deltaDays);
  return toLocalDateKey(dt);
}

function defaultRecord() {
  return {
    activeDates: [],
    longestStreak: 0,
    lastSeenDate: null,
    lastKnownStreak: 0,
    lastCelebratedDate: null,
  };
}

export function normalizeStreakRecord(raw) {
  if (!raw || typeof raw !== 'object') return defaultRecord();
  const dateSet = new Set();
  if (Array.isArray(raw.activeDates)) {
    for (const item of raw.activeDates) {
      if (parseLocalDateKey(item)) {
        dateSet.add(item);
      }
    }
  }
  const activeDates = Array.from(dateSet).sort().slice(-MAX_STORED_DATES);
  const lastSeenDate = parseLocalDateKey(raw.lastSeenDate)
    ? raw.lastSeenDate
    : activeDates[activeDates.length - 1] || null;

  return {
    activeDates,
    longestStreak: Math.max(0, Number(raw.longestStreak) || 0),
    lastSeenDate,
    lastKnownStreak: Math.max(0, Number(raw.lastKnownStreak) || 0),
    lastCelebratedDate: parseLocalDateKey(raw.lastCelebratedDate) ? raw.lastCelebratedDate : null,
  };
}

export function readStreakRecord(storageKey) {
  try {
    const raw = localStorage.getItem(storageKey);
    if (!raw) return defaultRecord();
    return normalizeStreakRecord(JSON.parse(raw));
  } catch {
    return defaultRecord();
  }
}

export function writeStreakRecord(storageKey, record) {
  try {
    localStorage.setItem(storageKey, JSON.stringify(normalizeStreakRecord(record)));
  } catch {
    // ignore storage quota or privacy-mode errors
  }
}

export function mergeStreakRecords(a, b) {
  const first = normalizeStreakRecord(a);
  const second = normalizeStreakRecord(b);
  const combinedDates = Array.from(
    new Set([...first.activeDates, ...second.activeDates])
  )
    .sort()
    .slice(-MAX_STORED_DATES);

  const maxRun = computeLongestRun(combinedDates);
  const lastSeenCandidates = [first.lastSeenDate, second.lastSeenDate, combinedDates[combinedDates.length - 1]].filter(
    Boolean
  );
  const lastSeenDate = lastSeenCandidates.length ? lastSeenCandidates.sort().slice(-1)[0] : null;

  return {
    activeDates: combinedDates,
    longestStreak: Math.max(first.longestStreak, second.longestStreak, maxRun),
    lastSeenDate,
    lastKnownStreak: Math.max(first.lastKnownStreak, second.lastKnownStreak),
    lastCelebratedDate: [first.lastCelebratedDate, second.lastCelebratedDate].filter(Boolean).sort().slice(-1)[0] || null,
  };
}

function computeLongestRun(sortedDates) {
  if (!sortedDates.length) return 0;
  let best = 1;
  let run = 1;
  for (let i = 1; i < sortedDates.length; i += 1) {
    const expectedNext = shiftDateKey(sortedDates[i - 1], 1);
    if (sortedDates[i] === expectedNext) {
      run += 1;
      if (run > best) best = run;
    } else {
      run = 1;
    }
  }
  return best;
}

export function getGuestStreakRecord() {
  return readStreakRecord(GUEST_STREAK_KEY);
}

export function clearGuestStreakRecord() {
  try {
    localStorage.removeItem(GUEST_STREAK_KEY);
  } catch {
    // ignore
  }
}

export function getEffectiveStreakRecord(user = activeUserRef) {
  if (user && user.id) {
    const localRec = readStreakRecord(getUserStorageKey(user.id));
    const remoteRec = user?.preferences?.learning_streak
      ? normalizeStreakRecord(user.preferences.learning_streak)
      : defaultRecord();
    return mergeStreakRecords(localRec, remoteRec);
  }
  return readStreakRecord(GUEST_STREAK_KEY);
}

export function getStreakStage(streakCount) {
  if (streakCount <= 0) {
    return {
      id: 'egg',
      name: 'Sleeping Egg',
      minDays: 0,
      nextThreshold: 1,
      daysRemaining: 1,
      progressPct: 0,
    };
  }
  if (streakCount <= 2) {
    return {
      id: 'baby',
      name: 'Baby Larva',
      minDays: 1,
      nextThreshold: 3,
      daysRemaining: 3 - streakCount,
      progressPct: Math.round(((streakCount - 1) / 2) * 50 + 35),
    };
  }
  if (streakCount <= 6) {
    return {
      id: 'caterpillar',
      name: 'Growing Caterpillar',
      minDays: 3,
      nextThreshold: 7,
      daysRemaining: 7 - streakCount,
      progressPct: Math.round(((streakCount - 3) / 4) * 75 + 20),
    };
  }
  if (streakCount <= 13) {
    return {
      id: 'leaf-muncher',
      name: 'Strong Caterpillar',
      minDays: 7,
      nextThreshold: 14,
      daysRemaining: 14 - streakCount,
      progressPct: Math.round(((streakCount - 7) / 7) * 80 + 15),
    };
  }
  if (streakCount <= 20) {
    return {
      id: 'cocoon',
      name: 'Glowing Chrysalis',
      minDays: 14,
      nextThreshold: 21,
      daysRemaining: 21 - streakCount,
      progressPct: Math.round(((streakCount - 14) / 7) * 80 + 15),
    };
  }
  return {
    id: 'butterfly',
    name: 'Butterfly',
    minDays: 21,
    nextThreshold: null,
    daysRemaining: 0,
    progressPct: 100,
  };
}

export function computeStreakSummary(recordInput, now = new Date()) {
  const record = normalizeStreakRecord(recordInput);
  const actualTodayKey = toLocalDateKey(now);
  // Protect against device clock jumping backwards: never evaluate earlier than lastSeenDate
  const evalTodayKey =
    record.lastSeenDate && actualTodayKey < record.lastSeenDate ? record.lastSeenDate : actualTodayKey;
  const yesterdayKey = shiftDateKey(evalTodayKey, -1);
  const activeSet = new Set(record.activeDates);

  let currentStreak = 0;
  let cursor = activeSet.has(evalTodayKey)
    ? evalTodayKey
    : activeSet.has(yesterdayKey)
    ? yesterdayKey
    : null;

  while (cursor && activeSet.has(cursor)) {
    currentStreak += 1;
    cursor = shiftDateKey(cursor, -1);
  }

  const longestStreak = Math.max(
    record.longestStreak,
    currentStreak,
    computeLongestRun(record.activeDates)
  );
  const completedToday = activeSet.has(evalTodayKey);
  const didReset = currentStreak === 0 && record.lastKnownStreak > 0;

  const weekDots = [];
  for (let offset = -6; offset <= 0; offset += 1) {
    const key = shiftDateKey(evalTodayKey, offset);
    const dt = parseLocalDateKey(key);
    weekDots.push({
      dateKey: key,
      shortLabel: dt ? dt.toLocaleDateString('en-US', { weekday: 'narrow' }) : '·',
      fullLabel: dt
        ? dt.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })
        : key,
      active: activeSet.has(key),
      isToday: key === evalTodayKey,
    });
  }

  return {
    currentStreak,
    longestStreak,
    completedToday,
    didReset,
    previousStreak: didReset ? record.lastKnownStreak : 0,
    stage: getStreakStage(currentStreak),
    weekDots,
    todayKey: evalTodayKey,
  };
}

export function getStreakState(user = activeUserRef, now = new Date()) {
  const record = getEffectiveStreakRecord(user);
  return computeStreakSummary(record, now);
}

function emitStreakUpdated(detail) {
  try {
    if (typeof window !== 'undefined' && typeof CustomEvent !== 'undefined') {
      window.dispatchEvent(new CustomEvent(STREAK_EVENT, { detail }));
    }
  } catch {
    // ignore
  }
}

export function recordStreakActivity(isAuthenticated = false, userOverride = null, now = new Date()) {
  try {
    const activeUser = userOverride || (isAuthenticated ? activeUserRef : null);
    const actualToday = toLocalDateKey(now);
    const currentRecord = getEffectiveStreakRecord(activeUser);
    const prevSummary = computeStreakSummary(currentRecord, now);

    // Clamp forward if clock jumped backwards so existing streak never shrinks
    const effectiveDate =
      currentRecord.lastSeenDate && actualToday < currentRecord.lastSeenDate
        ? currentRecord.lastSeenDate
        : actualToday;

    const alreadyRecordedToday = currentRecord.activeDates.includes(effectiveDate);
    const nextDates = alreadyRecordedToday
      ? currentRecord.activeDates
      : [...currentRecord.activeDates, effectiveDate].sort().slice(-MAX_STORED_DATES);

    const interim = {
      ...currentRecord,
      activeDates: nextDates,
      lastSeenDate: effectiveDate,
    };
    const nextSummary = computeStreakSummary(interim, now);

    const nextRecord = {
      activeDates: nextDates,
      longestStreak: nextSummary.longestStreak,
      lastSeenDate: effectiveDate,
      lastKnownStreak: nextSummary.currentStreak,
      lastCelebratedDate:
        nextSummary.currentStreak > prevSummary.currentStreak
          ? effectiveDate
          : currentRecord.lastCelebratedDate,
    };

    if (activeUser && activeUser.id) {
      writeStreakRecord(getUserStorageKey(activeUser.id), nextRecord);
      // Fire-and-forget sync into existing User.preferences JSON column (non-blocking)
      if (isAuthenticated) {
        api.updateProfile({ preferences: { learning_streak: nextRecord } }).catch(() => {});
      }
    } else {
      writeStreakRecord(GUEST_STREAK_KEY, nextRecord);
    }

    const increased = nextSummary.currentStreak > prevSummary.currentStreak;
    const evolved = nextSummary.stage.id !== prevSummary.stage.id;

    emitStreakUpdated({
      summary: nextSummary,
      increased,
      evolved,
    });

    return { summary: nextSummary, increased, evolved };
  } catch {
    return null;
  }
}
