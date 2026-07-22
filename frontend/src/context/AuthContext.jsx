import { createContext, useContext, useMemo, useState } from "react";
import api from "../api/client";

const AuthContext = createContext(null);
export function AuthProvider({children}) {
  const [user, setUser] = useState(() => JSON.parse(localStorage.getItem("user") || "null"));
  const login = async (credentials) => {
    const {data} = await api.post("/auth/login/", credentials);
    localStorage.setItem("access", data.access); localStorage.setItem("refresh", data.refresh); localStorage.setItem("user", JSON.stringify(data.user));
    setUser(data.user);
    return data.user;
  };
  const register = async (values) => api.post("/auth/register/", values);
  const logout = () => { localStorage.removeItem("access"); localStorage.removeItem("refresh"); localStorage.removeItem("user"); setUser(null); };
  const value = useMemo(() => ({user, login, register, logout, isAdmin: user?.role === "admin"}), [user]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
export const useAuth = () => useContext(AuthContext);
