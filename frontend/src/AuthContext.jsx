import { createContext, useContext, useEffect, useState } from "react";
import api, { refreshAccess, setAccessToken } from "./api";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    refreshAccess()
      .then(() => api.get("/auth/me/"))
      .then(({ data }) => setUser(data))
      .catch(() => setUser(null))
      .finally(() => setLoading(false));
  }, []);

  async function login(email, password) {
    await api.get("/auth/csrf/");
    const { data } = await api.post("/auth/login/", { email, password });
    setAccessToken(data.access);
    setUser(data.user);
  }

  async function logout() {
    await api.get("/auth/csrf/");
    await api.post("/auth/logout/");
    setAccessToken(null);
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}
