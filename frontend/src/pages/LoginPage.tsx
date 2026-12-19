import { useState, type FormEvent } from 'react'
import { ArrowLeft, LockKeyhole, ShieldCheck } from 'lucide-react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { LanguageToggle } from '../components/LanguageToggle'
import { Button, Input } from '../components/ui'
import { useAuth } from '../services/auth'

export function LoginPage() {
  const { t } = useTranslation()
  const { login, user } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  if (user) return <Navigate to="/app" replace />

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      await login(email, password)
      navigate('/app', { replace: true })
    } catch {
      setError(t('loginError'))
    } finally {
      setBusy(false)
    }
  }

  return <main className="relative grid min-h-screen place-items-center overflow-hidden bg-gradient-to-br from-brand via-[#145A68] to-[#0D3D49] p-5">
    <div className="pointer-events-none absolute -end-20 -top-32 size-96 rounded-full border-[65px] border-white/[.05]" />
    <div className="absolute end-5 top-5"><LanguageToggle /></div>
    <div className="relative w-full max-w-md">
      <Link to="/" className="mb-6 inline-flex items-center gap-2 font-bold text-white/85 hover:text-white"><ArrowLeft className="rtl:rotate-180" size={17} />{t('home')}</Link>
      <section className="rounded-2xl bg-white p-7 shadow-2xl sm:p-9">
        <div className="mb-7 grid size-14 place-items-center rounded-2xl bg-brand-light text-brand"><LockKeyhole size={25} /></div>
        <p className="text-sm font-bold text-accent">{t('teamSpace')}</p><h1 className="mt-1 text-3xl font-extrabold">{t('loginTitle')}</h1><p className="mt-2 text-muted">{t('loginSubtitle')}</p>
        <form onSubmit={submit} className="mt-7 space-y-5">
          <Input label={t('email')} type="email" name="email" autoComplete="username" required value={email} onChange={e => setEmail(e.target.value)} />
          <Input label={t('password')} type="password" name="password" autoComplete="current-password" required value={password} onChange={e => setPassword(e.target.value)} />
          {error && <p role="alert" className="rounded-xl bg-rose-50 px-4 py-3 text-sm font-semibold text-rose-700">{error}</p>}
          <Button type="submit" disabled={busy} className="w-full">{busy ? '…' : t('signIn')}</Button>
        </form>
        <p className="mt-6 flex items-center justify-center gap-2 text-xs text-muted"><ShieldCheck size={15} className="text-emerald-700" />{t('authorizedOnly')}</p>
      </section>
    </div>
  </main>
}
