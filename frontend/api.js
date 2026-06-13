const BASE_URL = '';

async function apiFetch(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...options,
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
  });

  if (res.status === 401) {
    window.location.href = '/login.html';
    return null;
  }

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: '알 수 없는 오류가 발생했어요.' }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }

  if (res.status === 204) return null;

  return res.json();
}

const api = {
  async getMe() {
    try {
      const res = await fetch(`${BASE_URL}/api/auth/me`, {
        credentials: 'include',
      });
      if (res.status === 401) return null;
      if (!res.ok) return null;
      return res.json();
    } catch {
      return null;
    }
  },

  async login(email, password) {
    return apiFetch('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
  },

  async register(email, password, name) {
    return apiFetch('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password, name }),
    });
  },

  async logout() {
    await apiFetch('/api/auth/logout', { method: 'POST' });
    window.location.href = '/index.html';
  },

  async getMeals(days = 4) {
    return apiFetch(`/api/meals?days=${days}`);
  },

  async addMeal(name, mealTime) {
    return apiFetch('/api/meals', {
      method: 'POST',
      body: JSON.stringify({ name, meal_time: mealTime }),
    });
  },

  async getRecommendation(avoid, mood) {
    return apiFetch('/api/recommendations', {
      method: 'POST',
      body: JSON.stringify({ avoid_foods: avoid, mood }),
    });
  },
};

async function authGuard(requireAuth = true) {
  const user = await api.getMe();
  if (requireAuth && !user) {
    window.location.href = '/login.html';
    return null;
  }
  if (!requireAuth && user) {
    window.location.href = '/dashboard.html';
    return null;
  }
  return user;
}
