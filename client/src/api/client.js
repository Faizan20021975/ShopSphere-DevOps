import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "/api",
});

const AUTH_SKIP_PATHS = [
  "/auth/login/",
  "/auth/register/",
  "/auth/token/refresh/",
  "/auth/logout/",
];

let refreshPromise = null;

function clearAuth() {
  localStorage.removeItem("access");
  localStorage.removeItem("refresh");
  localStorage.removeItem("user");
  window.dispatchEvent(new Event("auth:logout"));
}

async function refreshAccessToken() {
  const refresh = localStorage.getItem("refresh");
  if (!refresh) {
    clearAuth();
    throw new Error("Missing refresh token.");
  }
  const { data } = await axios.post(`${api.defaults.baseURL}/auth/token/refresh/`, {
    refresh,
  });
  localStorage.setItem("access", data.access);
  if (data.refresh) {
    localStorage.setItem("refresh", data.refresh);
  }
  return data.access;
}

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    const url = original?.url || "";
    const shouldSkip = AUTH_SKIP_PATHS.some((path) => url.includes(path));

    if (
      error.response?.status === 401 &&
      original &&
      !original._retry &&
      !shouldSkip &&
      localStorage.getItem("refresh")
    ) {
      original._retry = true;
      const usedHeader = original.headers?.Authorization;
      const currentAccess = localStorage.getItem("access");

      // Another request already finished refreshing the token while this one was in flight.
      if (currentAccess && usedHeader && usedHeader !== `Bearer ${currentAccess}`) {
        original.headers.Authorization = `Bearer ${currentAccess}`;
        return api(original);
      }

      if (!refreshPromise) {
        refreshPromise = refreshAccessToken()
          .catch((refreshError) => {
            clearAuth();
            throw refreshError;
          })
          .finally(() => {
            refreshPromise = null;
          });
      }

      try {
        const access = await refreshPromise;
        original.headers.Authorization = `Bearer ${access}`;
        return api(original);
      } catch (refreshError) {
        return Promise.reject(refreshError);
      }
    }
    return Promise.reject(error);
  }
);

export const errorMessage = (error) =>
  error.response?.data?.detail ||
  Object.values(error.response?.data || {})?.flat()?.[0] ||
  "Something went wrong.";

export default api;
