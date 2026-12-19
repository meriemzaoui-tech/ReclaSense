import { Languages } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { applyLanguage } from '../i18n'

export function LanguageToggle() {
  const { i18n, t } = useTranslation()
  const next = i18n.language.startsWith('ar') ? 'fr' : 'ar'
  return <button type="button" aria-label={t('changeLanguage')} onClick={() => {
    applyLanguage(next)
    void i18n.changeLanguage(next)
  }} className="inline-flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-bold text-brand hover:bg-brand-light focus-visible:outline">
    <Languages size={17} aria-hidden="true" /> {next === 'ar' ? 'العربية' : 'Français'}
  </button>
}
