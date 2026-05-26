'use client';
import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import { auth, ApiError, clearToken, getToken, setToken } from '@/lib/api/client';
import type { User } from '@/lib/api/types';

interface AuthContextValue { token: string | null; user: User | null; isAuthenticated: boolean; login: (email: string, password: string) => Promise<void>; logout: () => void; phase3Message: string | null; }
const AuthContext = createContext<AuthContextValue | null>(null);
export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [token, setTokenState] = useState<string | null>(null); const [user, setUser] = useState<User | null>(null); const [phase3Message, setPhase3Message] = useState<string | null>(null);
  useEffect(() => { setTokenState(getToken()); const onLogout = () => { setTokenState(null); setUser(null); }; window.addEventListener('fsi:logout', onLogout); return () => window.removeEventListener('fsi:logout', onLogout); }, []);
  const value = useMemo<AuthContextValue>(() => ({ token, user, isAuthenticated: !!token, phase3Message, login: async (email, password) => { setPhase3Message(null); try { const res = await auth.login({ email, password }); setToken(res.access_token); setTokenState(res.access_token); setUser(res.user); } catch (error) { if (error instanceof ApiError && error.status === 404) setPhase3Message('Phase 3 backend needed: /api/auth/login is not available yet.'); throw error; } }, logout: () => { clearToken(); setTokenState(null); setUser(null); } }), [token, user, phase3Message]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
export function useAuth() { const ctx = useContext(AuthContext); if (!ctx) throw new Error('useAuth must be used inside AuthProvider'); return ctx; }
