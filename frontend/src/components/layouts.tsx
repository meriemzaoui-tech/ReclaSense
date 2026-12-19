import { ArrowUpRight, ClipboardList, LayoutDashboard, LogOut, Users } from 'lucide-react'
import { Link, NavLink, Outlet } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { LanguageToggle } from './LanguageToggle'
import { useAuth } from '../services/auth'

export function PublicLayout() {
  const { t } = useTranslation()
  return <div className="min-h-screen bg-white">
    <header className="relative z-10 border-b border-slate-100 bg-white/90 backdrop-blur">
      <div className="container-page flex h-[76px] items-center justify-between">
        <Link to="/" className="flex items-center gap-3" aria-label={t('brand')}>
          <span className="grid size-10 place-items-center rounded-xl bg-brand text-lg font-extrabold text-white">R</span>
          <span className="text-xl font-extrabold tracking-tight text-brand">ReclaSense</span>
        </Link>
        <nav className="flex items-center gap-2"><LanguageToggle /><Link to="/connexion" className="rounded-xl bg-brand px-4 py-2.5 text-sm font-bold text-white hover:bg-brand-dark">{t('login')}</Link></nav>
      </div>
    </header>
    <Outlet />
    <footer className="border-t border-slate-100 py-7 text-center text-sm text-muted">© {new Date().getFullYear()} ReclaSense · {t('tagline')}</footer>
  </div>
}

const navigation = [
  { to: '/app', key: 'dashboard', icon: LayoutDashboard, end: true },
  { to: '/app/reclamations', key: 'claims', icon: ClipboardList },
  { to: '/app/agents', key: 'agents', icon: Users, managerOnly: true },
]

export function WorkspaceLayout() {
  const { t } = useTranslation()
  const { user, logout } = useAuth()
  return <div className="min-h-screen bg-canvas lg:flex">
    <aside className="flex w-full flex-col bg-brand text-white lg:fixed lg:inset-y-0 lg:start-0 lg:w-64">
      <Link to="/app" className="flex h-[76px] items-center gap-3 border-b border-white/10 px-6">
        <span className="grid size-10 place-items-center rounded-xl bg-white/15 text-lg font-extrabold">R</span>
        <span className="text-lg font-extrabold">ReclaSense</span>
      </Link>
        <nav aria-label={t('mainNavigation')} className="flex gap-2 overflow-x-auto p-3 lg:flex-1 lg:flex-col lg:gap-1 lg:p-4">
        {navigation.filter(item => !item.managerOnly || user?.role === 'Responsable').map(({ to, key, icon: Icon, end }) =>
          <NavLink key={to} to={to} end={end} className={({ isActive }) => `flex shrink-0 items-center gap-3 rounded-xl px-4 py-3 text-sm font-bold transition ${isActive ? 'bg-white text-brand shadow' : 'text-white/80 hover:bg-white/10 hover:text-white'}`}>
            <Icon size={19} /><span>{t(key)}</span>
          </NavLink>,
        )}
      </nav>
      <div className="hidden border-t border-white/10 p-4 lg:block">
        <Link to="/" className="mb-2 flex items-center gap-2 rounded-xl px-3 py-2 text-sm text-white/80 hover:bg-white/10"><ArrowUpRight size={17} />{t('home')}</Link>
        <button onClick={logout} className="flex w-full items-center gap-2 rounded-xl px-3 py-2 text-sm font-bold text-white/90 hover:bg-white/10"><LogOut size={17} />{t('logout')}</button>
      </div>
    </aside>
    <div className="min-w-0 flex-1 lg:ms-64">
      <header className="sticky top-0 z-20 flex min-h-[76px] items-center justify-between border-b border-slate-100 bg-white/90 px-4 backdrop-blur sm:px-8">
        <div><p className="text-sm text-muted">{t('welcome')},</p><p className="font-extrabold">{user?.full_name || user?.email}</p></div>
        <div className="flex items-center gap-2"><span className="hidden rounded-full bg-brand-light px-3 py-1 text-xs font-bold text-brand sm:inline">{user?.role === 'Responsable' ? t('roleResponsable') : t('roleAgent')}</span><LanguageToggle /><button onClick={logout} aria-label={t('logout')} className="rounded-lg p-2 text-muted hover:bg-slate-100 lg:hidden"><LogOut size={19} /></button></div>
      </header>
      <main className="container-page py-8"><Outlet /></main>
    </div>
  </div>
}
