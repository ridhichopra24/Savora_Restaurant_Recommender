const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

function getToken() {
  return localStorage.getItem("savora_access_token");
}

async function tryRefresh() {
  const refresh = localStorage.getItem("savora_refresh_token");
  if (!refresh) return false;
  try {
    const res = await fetch(`${BASE_URL}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refresh }),
    });
    if (!res.ok) return false;
    const data = await res.json();
    localStorage.setItem("savora_access_token", data.access_token);
    localStorage.setItem("savora_refresh_token", data.refresh_token);
    return true;
  } catch {
    return false;
  }
}

async function request(path, { method = "GET", body, auth = false } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth) {
    const token = getToken();
    if (token) headers.Authorization = `Bearer ${token}`;
  }
  const opts = { method, headers };
  if (body) opts.body = JSON.stringify(body);

  let res = await fetch(`${BASE_URL}${path}`, opts);

  if (res.status === 401 && auth) {
    const refreshed = await tryRefresh();
    if (refreshed) {
      headers.Authorization = `Bearer ${getToken()}`;
      res = await fetch(`${BASE_URL}${path}`, { ...opts, headers });
    }
  }

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const b = await res.json();
      if (b.detail) detail = b.detail;
    } catch {
      /* noop */
    }
    throw new Error(detail);
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  signup: (body) => request("/auth/signup", { method: "POST", body }),
  login: (body) => request("/auth/login", { method: "POST", body }),
  me: () => request("/auth/me", { auth: true }),
  onboarding: (body) => request("/auth/onboarding", { method: "POST", body, auth: true }),
  updateProfile: (body) => request("/auth/profile", { method: "PUT", body, auth: true }),

  hybrid: (userId, mode) =>
    request(`/recommendations/hybrid/${userId}${mode ? `?mode=${mode}` : ""}`),
  modes: () => request("/recommendations/modes"),
  content: (restaurantId) => request(`/recommendations/content/${restaurantId}`),
  collaborative: (userId) => request(`/recommendations/collaborative/${userId}`),
  location: (userId, latitude, longitude, topN = 20) =>
    request("/recommendations/location", {
      method: "POST",
      body: { user_id: userId, latitude, longitude, top_n: topN },
    }),

  sentiment: (restaurantId) => request(`/restaurants/${restaurantId}/sentiment`),
  dashboard: () => request("/analytics/dashboard"),
  rate: (userId, restaurantId, rating) =>
    request("/ratings", { method: "POST", body: { user_id: userId, restaurant_id: restaurantId, rating } }),
  review: (userId, restaurantId, reviewText) =>
    request("/reviews", { method: "POST", body: { user_id: userId, restaurant_id: restaurantId, review_text: reviewText } }),
  interact: (userId, restaurantId, interactionType) =>
    request("/interactions", { method: "POST", body: { user_id: userId, restaurant_id: restaurantId, interaction_type: interactionType } }),
};

export const auth = {
  saveTokens: ({ access_token, refresh_token }) => {
    localStorage.setItem("savora_access_token", access_token);
    localStorage.setItem("savora_refresh_token", refresh_token);
  },
  clear: () => {
    localStorage.removeItem("savora_access_token");
    localStorage.removeItem("savora_refresh_token");
  },
  isLoggedIn: () => Boolean(getToken()),
};
