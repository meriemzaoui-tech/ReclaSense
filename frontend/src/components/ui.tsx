import { X } from 'lucide-react'
import { useEffect, type ButtonHTMLAttributes, type InputHTMLAttributes, type ReactNode } from 'react'
import { useTranslation } from 'react-i18next'

type ButtonVariant = 'primary' | 'secondary' | 'danger' | 'ghost'
const buttonStyles: Record<ButtonVariant, string> = {
  primary: 'bg-brand text-white shadow-sm hover:bg-brand-dark',
  secondary: 'border border-brand/20 bg-white text-brand hover:bg-brand-light',
  danger: 'bg-rose-600 text-white hover:bg-rose-700',
  ghost: 'text-brand hover:bg-brand-light',
}

export function Button({ variant = 'primary', className = '', ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: ButtonVariant }) {
  return <button className={`inline-flex min-h-11 items-center justify-center gap-2 rounded-xl px-5 py-2.5 font-bold transition focus-visible:outline ${buttonStyles[variant]} ${className}`} {...props} />
}

export function Card({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <section className={`surface ${className}`}>{children}</section>
}

const statusStyles: Record<string, string> = {
  Nouveau: 'bg-sky-50 text-sky-700 ring-sky-200', 'À vérifier': 'bg-amber-50 text-amber-800 ring-amber-200',
  'En cours': 'bg-violet-50 text-violet-700 ring-violet-200', Résolu: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  Clôturé: 'bg-slate-100 text-slate-600 ring-slate-200',
}
export function StatusBadge({ status }: { status: string }) {
  return <span className={`inline-flex rounded-full px-3 py-1 text-xs font-bold ring-1 ring-inset ${statusStyles[status] ?? statusStyles.Nouveau}`}>{status}</span>
}

const categoryStyles: Record<string, string> = {
  C1: 'bg-sky-100 text-sky-800', C2: 'bg-violet-100 text-violet-800', C3: 'bg-amber-100 text-amber-900',
  C4: 'bg-emerald-100 text-emerald-800', C5: 'bg-pink-100 text-pink-800', C6: 'bg-slate-200 text-slate-700',
}
export function CategoryBadge({ code, proposed = false, validated = false }: { code: string; proposed?: boolean; validated?: boolean }) {
  const style = proposed
    ? 'border border-dashed border-orange-500 bg-orange-50 text-orange-800'
    : validated
      ? 'bg-emerald-600 text-white'
      : categoryStyles[code] ?? categoryStyles.C6
  return <span className={`inline-flex items-center rounded-full px-3 py-1 text-xs font-bold ${style}`}>{code}</span>
}

export function Input({ label, error, id, className = '', ...props }: InputHTMLAttributes<HTMLInputElement> & { label: string; error?: string }) {
  const fieldId = id ?? props.name
  return <label htmlFor={fieldId} className="block space-y-1.5 text-sm font-bold text-ink">
    <span>{label}</span>
    <input id={fieldId} className={`block min-h-12 w-full rounded-xl border border-slate-200 bg-white px-4 font-normal text-ink placeholder:text-slate-400 focus:border-brand focus:ring-brand ${error ? 'border-rose-500' : ''} ${className}`} aria-invalid={Boolean(error)} aria-describedby={error ? `${fieldId}-error` : undefined} {...props} />
    {error && <span id={`${fieldId}-error`} className="block font-medium text-rose-600">{error}</span>}
  </label>
}

export function Modal({ open, title, onClose, children }: { open: boolean; title: string; onClose: () => void; children: ReactNode }) {
  const { t } = useTranslation()
  useEffect(() => {
    if (!open) return
    const onKey = (event: KeyboardEvent) => { if (event.key === 'Escape') onClose() }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open, onClose])
  if (!open) return null
  return <div role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose() }} className="fixed inset-0 z-50 grid place-items-center bg-slate-950/40 p-4">
    <section role="dialog" aria-modal="true" aria-labelledby="modal-title" className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-2xl">
      <header className="mb-5 flex items-center justify-between"><h2 id="modal-title" className="text-xl font-extrabold">{title}</h2><button type="button" aria-label={t('close')} onClick={onClose} className="rounded-lg p-2 hover:bg-slate-100"><X size={19} /></button></header>
      {children}
    </section>
  </div>
}

export function Toast({ message, onClose, tone = 'success' }: { message: string; onClose: () => void; tone?: 'success' | 'error' }) {
  return <div role="status" className={`fixed bottom-5 end-5 z-50 flex max-w-sm items-center gap-3 rounded-xl px-4 py-3 text-white shadow-xl ${tone === 'success' ? 'bg-emerald-700' : 'bg-rose-700'}`}>
    <span>{message}</span><button type="button" onClick={onClose} aria-label="Fermer"><X size={17} /></button>
  </div>
}

export function Skeleton({ className = '' }: { className?: string }) {
  return <div aria-hidden="true" className={`animate-pulse rounded-lg bg-slate-200 ${className}`} />
}
