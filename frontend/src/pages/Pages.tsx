import { FileQuestion } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import { useTranslation } from 'react-i18next'

export function PlaceholderPage({ title }: { title: string }) {
  const { t } = useTranslation()
  return <div><div className="mb-8"><h1 className="text-3xl font-extrabold text-ink">{title}</h1><p className="mt-2 text-muted">{t('requiredPage')}</p></div><div className="surface grid min-h-64 place-items-center p-8 text-center"><div><span className="mx-auto grid size-14 place-items-center rounded-2xl bg-brand-light text-brand"><FileQuestion size={25} /></span><p className="mt-4 font-semibold text-muted">{t('requiredPage')}</p></div></div></div>
}

export function ClaimDetailPage() {
  const { id } = useParams()
  const { t } = useTranslation()
  return <PlaceholderPage title={`${t('claimDetail')} ${id ?? ''}`} />
}

export function NotFoundPage() {
  const { t } = useTranslation()
  return <main className="grid min-h-[70vh] place-items-center p-6 text-center"><div><p className="text-7xl font-extrabold text-brand">404</p><h1 className="mt-4 text-2xl font-extrabold">{t('notFound')}</h1><Link to="/" className="mt-6 inline-flex rounded-xl bg-brand px-5 py-3 font-bold text-white">{t('goHome')}</Link></div></main>
}
