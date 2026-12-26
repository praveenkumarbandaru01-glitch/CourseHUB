import axios from "axios";

const api = axios.create({
  baseURL: "/api/v1",
  xsrfCookieName: "csrftoken",
  xsrfHeaderName: "X-CSRFToken",
});

let accessToken = null;
let pending = null;
export const setAccessToken = (token) => { accessToken = token; };

// One shared request, so a rotated refresh token is never sent twice
export function refreshAccess() {
  pending ??= api.get("/auth/csrf/")
    .then(() => api.post("/auth/refresh/"))
    .then(({ data }) => setAccessToken(data.access))
    .finally(() => { pending = null; });
  return pending;
}

api.interceptors.request.use((config) => {
  if (accessToken) config.headers.Authorization = `Bearer ${accessToken}`;
  return config;
});

api.interceptors.response.use(undefined, async (error) => {
  const { config, response } = error;
  const isAuthCall = /\/auth\/(login|refresh|logout)\//.test(config.url);
  if (response?.status === 401 && !config.retried && !isAuthCall) {
    config.retried = true;
    await refreshAccess();
    return api(config);
  }
  throw error;
});

export default api;
