import { Navigate, Outlet, Route, Routes, useLocation } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { WorkspaceLayout, PublicLayout } from './components/layouts'
import { LoginPage } from './pages/LoginPage'
import { HomePage } from './pages/HomePage'
import { ClaimDetailPage, NotFoundPage, PlaceholderPage } from './pages/Pages'
import { useAuth } from './services/auth'
import type { Role } from './types/auth'

function ProtectedRoute({ roles }: { roles: Role[] }) {
  const { user, loading } = useAuth()
  const location = useLocation()
  if (loading) return <div className="grid min-h-screen place-items-center"><div className="size-9 animate-spin rounded-full border-4 border-brand/20 border-t-brand" /></div>
  if (!user) return <Navigate to="/connexion" replace state={{ from: location }} />
  if (!roles.includes(user.role)) return <Navigate to="/" replace />
  return <Outlet />
}

function RoleGate({ roles }: { roles: Role[] }) {
  const { user } = useAuth()
  return user && roles.includes(user.role) ? <Outlet /> : <Navigate to="/app" replace />
}

function AppRoutes() {
  const { t } = useTranslation()
  return <Routes>
    <Route element={<PublicLayout />}>
      <Route index element={<HomePage />} />
      <Route path="depot" element={<PlaceholderPage title={t('deposit')} />} />
      <Route path="suivi" element={<PlaceholderPage title={t('track')} />} />
    </Route>
    <Route path="connexion" element={<LoginPage />} />
    <Route path="/app" element={<ProtectedRoute roles={['Agent', 'Responsable']} />}>
      <Route element={<WorkspaceLayout />}>
        <Route index element={<PlaceholderPage title={t('dashboard')} />} />
        <Route path="reclamations" element={<PlaceholderPage title={t('claims')} />} />
        <Route path="reclamations/:id" element={<ClaimDetailPage />} />
        <Route path="stats" element={<PlaceholderPage title={t('dashboard')} />} />
        <Route element={<RoleGate roles={['Responsable']} />}>
          <Route path="agents" element={<PlaceholderPage title={t('agents')} />} />
        </Route>
      </Route>
    </Route>
    <Route path="*" element={<NotFoundPage />} />
  </Routes>
}

export default function App() {
  return <AppRoutes />
}
