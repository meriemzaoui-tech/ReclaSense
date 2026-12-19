import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import { api, TOKEN_KEY } from './api'
import type { LoginResponse, User } from '../types/auth'

interface AuthContextValue {
  user: User | null
  loading: boolean
  login: (email: string, password: string) => Promise<User>
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem(TOKEN_KEY)
    if (!token) { setLoading(false); return }
    api.get<User>('/auth/me').then(({ data }) => setUser(data)).catch(() => {
      localStorage.removeItem(TOKEN_KEY)
    }).finally(() => setLoading(false))
  }, [])

  const value = useMemo<AuthContextValue>(() => ({
    user,
    loading,
    async login(email, password) {
      const { data: session } = await api.post<LoginResponse>('/auth/login', { email, password })
      localStorage.setItem(TOKEN_KEY, session.access_token)
      const { data: profile } = await api.get<User>('/auth/me')
      setUser(profile)
      return profile
    },
    logout() {
      localStorage.removeItem(TOKEN_KEY)
      setUser(null)
    },
  }), [user, loading])

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth doit être utilisé dans AuthProvider')
  return context
}
