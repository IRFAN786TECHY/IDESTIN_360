function resolveApiBase(rawUrl) {
  const cleaned = (rawUrl || 'http://localhost:8000').trim().replace(/\/$/, '');
  if (cleaned === '/api' || cleaned.endsWith('/api')) {
    return cleaned;
  }
  return `${cleaned}/api`;
}

const API_BASE = resolveApiBase(import.meta.env.VITE_API_URL);

// Short-lived access token kept in memory only (persistent session uses httpOnly refresh cookie)
let inMemoryToken = null;
let refreshPromise = null;

export function getToken() {
  return inMemoryToken;
}

export function setToken(token) {
  inMemoryToken = token || null;
  // Clean up any legacy insecure token keys from earlier versions
  try {
    localStorage.removeItem('pathwise_token');
    localStorage.removeItem('cp90_token');
  } catch {
    // ignore storage errors
  }
}

function extractErrorMessage(data, status, fallbackText) {
  if (data) {
    if (typeof data.detail === 'string' && data.detail.trim()) {
      return data.detail;
    }
    if (Array.isArray(data.detail) && data.detail.length > 0) {
      const first = data.detail[0];
      if (first?.msg) {
        const loc = Array.isArray(first.loc) ? first.loc[first.loc.length - 1] : '';
        return loc ? `${loc}: ${first.msg}` : first.msg;
      }
    }
    if (typeof data.message === 'string' && data.message.trim()) {
      return data.message;
    }
  }
  if (fallbackText && fallbackText.trim() && !fallbackText.trim().startsWith('<')) {
    return fallbackText.trim();
  }
  if (status >= 500) {
    return `Backend server returned an internal error (HTTP ${status}). Check the FastAPI terminal logs for details.`;
  }
  return `Request failed with status ${status}`;
}

async function tryRefreshAccessToken() {
  if (refreshPromise) return refreshPromise;
  refreshPromise = (async () => {
    try {
      const res = await fetch(`${API_BASE}/auth/refresh`, {
        method: 'POST',
        credentials: 'include',
      });
      if (!res.ok) {
        setToken(null);
        return null;
      }
      const data = await res.json();
      setToken(data.access_token || null);
      return data;
    } catch {
      return null;
    } finally {
      refreshPromise = null;
    }
  })();
  return refreshPromise;
}

async function request(path, options = {}, _retried = false) {
  const token = getToken();
  const url = `${API_BASE}${path}`;
  const headers = {
    ...(options.body && !(options.body instanceof FormData) ? { 'Content-Type': 'application/json' } : {}),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };

  let res;
  try {
    res = await fetch(url, {
      credentials: 'include',
      ...options,
      headers,
    });
  } catch (networkErr) {
    if (import.meta.env.DEV) {
      console.log('[CAREERPATH 90 API Network Error]', { url, method: options.method || 'GET', error: networkErr });
    }
    const err = new Error('Cannot reach the server. Please make sure the FastAPI backend is running on http://localhost:8000.');
    err.status = 0;
    err.isNetworkError = true;
    err.cause = networkErr;
    throw err;
  }

  const skipRefreshPaths = ['/auth/signin', '/auth/signup', '/auth/login', '/auth/register', '/auth/refresh', '/auth/forgot-password'];
  if (res.status === 401 && !_retried && !skipRefreshPaths.some((p) => path.startsWith(p))) {
    const refreshed = await tryRefreshAccessToken();
    if (refreshed?.access_token) {
      return request(path, options, true);
    }
  }

  if (!res.ok) {
    let parsedJson = null;
    let rawText = '';
    try {
      rawText = await res.text();
      parsedJson = rawText ? JSON.parse(rawText) : null;
    } catch {
      parsedJson = null;
    }

    const message = extractErrorMessage(parsedJson, res.status, rawText);
    if (import.meta.env.DEV) {
      console.log('[CAREERPATH 90 API Error]', {
        url,
        method: options.method || 'GET',
        status: res.status,
        message,
      });
    }

    const err = new Error(message);
    err.status = res.status;
    err.payload = parsedJson;
    throw err;
  }

  if (options.responseType === 'blob') {
    return res.blob();
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  // Auth
  signup: (payload) => request('/auth/signup', { method: 'POST', body: JSON.stringify(payload) }),
  signin: (payload) => request('/auth/signin', { method: 'POST', body: JSON.stringify(payload) }),
  refresh: () => request('/auth/refresh', { method: 'POST' }),
  logout: () => request('/auth/logout', { method: 'POST' }),
  forgotPassword: (payload) => request('/auth/forgot-password', { method: 'POST', body: JSON.stringify(payload) }),
  me: () => request('/auth/me'),
  updateProfile: (payload) => request('/auth/me', { method: 'PATCH', body: JSON.stringify(payload) }),

  // Guest migration
  migrateGuestData: (payload) => request('/guest/migrate', { method: 'POST', body: JSON.stringify(payload) }),

  // Roadmaps
  generateRoadmap: (payload) => request('/roadmaps/generate', { method: 'POST', body: JSON.stringify(payload) }),
  downloadGuestPdf: (payload) =>
    request('/roadmaps/guest/pdf', { method: 'POST', body: JSON.stringify(payload), responseType: 'blob' }),
  getActiveRoadmap: () => request('/roadmaps/active'),
  listRoadmaps: () => request('/roadmaps'),
  activateRoadmap: (id) => request(`/roadmaps/${id}/activate`, { method: 'POST' }),
  toggleDayCompletion: (roadmapId, dayNumber, completed, notes) =>
    request(`/roadmaps/${roadmapId}/days/${dayNumber}/toggle`, {
      method: 'POST',
      body: JSON.stringify({ completed, notes }),
    }),
  downloadPdf: (roadmapId) => request(`/roadmaps/${roadmapId}/pdf`, { responseType: 'blob' }),

  // Analytics & History
  getDashboardAnalytics: () => request('/analytics/dashboard'),
  getLearningHistory: () => request('/analytics/history'),

  // Practice & Prep
  getCodingChallenges: (domain, options = {}) => {
    const qs = new URLSearchParams({ domain });
    if (options?.dayNumber) qs.set('day_number', String(options.dayNumber));
    if (options?.skillLevel) qs.set('skill_level', String(options.skillLevel));
    if (options?.durationDays) qs.set('duration_days', String(options.durationDays));
    if (options?.topic) qs.set('topic', String(options.topic));
    return request(`/practice/coding?${qs.toString()}`);
  },
  checkCode: (payload) => request('/code/check', { method: 'POST', body: JSON.stringify(payload) }),
  solveCodingChallenge: (challengeId, code, domain = 'general') =>
    request(`/practice/coding/${encodeURIComponent(challengeId)}/solve`, {
      method: 'POST',
      body: JSON.stringify({ code, domain }),
    }),

  getTechnicalQuestions: (domain) => request(`/practice/technical?domain=${encodeURIComponent(domain)}`),
  toggleTechnicalQuestion: (questionId) =>
    request(`/practice/technical/${encodeURIComponent(questionId)}/toggle`, { method: 'POST' }),

  getHrQuestions: () => request('/practice/hr'),
  saveHrAnswer: (questionId, answer) =>
    request(`/practice/hr/${encodeURIComponent(questionId)}`, {
      method: 'PUT',
      body: JSON.stringify({ answer }),
    }),

  getAptitudeQuiz: (category = 'All') => request(`/practice/aptitude?category=${encodeURIComponent(category)}`),
  getAptitudeHistory: () => request('/practice/aptitude/history'),
  submitAptitudeAttempt: (payload) =>
    request('/practice/aptitude/submit', { method: 'POST', body: JSON.stringify(payload) }),

  getProjects: (domain) => request(`/practice/projects?domain=${encodeURIComponent(domain)}`),
  updateProjectStatus: (projectId, status) =>
    request(`/practice/projects/${encodeURIComponent(projectId)}`, {
      method: 'PUT',
      body: JSON.stringify({ status }),
    }),

  getResumeChecklist: () => request('/practice/resume'),
  toggleResumeItem: (itemId) => request(`/practice/resume/${encodeURIComponent(itemId)}/toggle`, { method: 'POST' }),
  saveResumeBullets: (bullets) =>
    request('/practice/resume/bullets', { method: 'PUT', body: JSON.stringify({ bullets }) }),

  getMockInterviews: (domain) => request(`/practice/mock-interviews?domain=${encodeURIComponent(domain)}`),
  submitMockInterview: (payload) =>
    request('/practice/mock-interviews', { method: 'POST', body: JSON.stringify(payload) }),

  // CareerBuddy Chatbot
  chatCareerBuddy: (payload) =>
    request('/chat/careerbuddy', { method: 'POST', body: JSON.stringify(payload) }),
};
