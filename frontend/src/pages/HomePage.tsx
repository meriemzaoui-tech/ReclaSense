import { ArrowDownLeft, ArrowUpRight, CheckCircle2, Clock3, MessageSquareText, SearchCheck, ShieldCheck } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Card } from '../components/ui'

const steps = [
  { icon: MessageSquareText, title: 'stepOne', text: 'stepOneText', number: '01' },
  { icon: ShieldCheck, title: 'stepTwo', text: 'stepTwoText', number: '02' },
  { icon: SearchCheck, title: 'stepThree', text: 'stepThreeText', number: '03' },
]

export function HomePage() {
  const { t, i18n } = useTranslation()
  return <main>
    <section className="relative isolate overflow-hidden bg-gradient-to-br from-brand via-[#145A68] to-[#0D3D49] text-white">
      <div className="pointer-events-none absolute -end-32 -top-44 size-[36rem] rounded-full border-[80px] border-white/[0.045]" />
      <div className="pointer-events-none absolute -bottom-52 -start-40 size-[32rem] rounded-full bg-accent/20 blur-3xl" />
      <div className="container-page relative grid min-h-[570px] items-center gap-12 py-20 lg:grid-cols-[1.2fr_.8fr] lg:py-24">
        <div className="max-w-2xl">
          <p className="mb-5 inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2 text-sm font-bold text-teal-50"><span className="size-2 rounded-full bg-emerald-300" />{t('heroEyebrow')}</p>
          <h1 className="text-balance text-4xl font-extrabold leading-tight sm:text-5xl lg:text-[3.6rem]">{t('heroTitle')}</h1>
          <p className="mt-6 max-w-xl text-lg leading-8 text-teal-50/85">{t('heroText')}</p>
          <div className="mt-9 flex flex-col gap-3 sm:flex-row">
            <Link to="/depot" className="inline-flex min-h-14 items-center justify-center gap-2 rounded-xl bg-white px-6 font-extrabold text-brand shadow-lg transition hover:-translate-y-0.5 hover:bg-teal-50">{t('startRequest')}<ArrowUpRight size={18} /></Link>
            <Link to="/suivi" className="inline-flex min-h-14 items-center justify-center gap-2 rounded-xl border border-white/30 bg-white/5 px-6 font-bold text-white transition hover:bg-white/10">{t('trackRequest')}<ArrowDownLeft size={18} /></Link>
          </div>
          <div className="mt-9 flex items-center gap-3 text-sm text-teal-50/80"><CheckCircle2 size={18} className="text-emerald-300" />{i18n.language.startsWith('ar') ? 'دعم باللغتين العربية والفرنسية' : 'Un accompagnement en français et en arabe'}</div>
        </div>
        <div className="relative mx-auto w-full max-w-[390px]">
          <div className="absolute -inset-5 rounded-[2rem] bg-white/10 blur-2xl" />
          <Card className="relative overflow-hidden p-7 sm:p-8">
            <div className="flex items-center justify-between"><div className="grid size-12 place-items-center rounded-2xl bg-brand-light text-brand"><MessageSquareText size={23} /></div><span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-700">{i18n.language.startsWith('ar') ? 'متابعة مباشرة' : 'Suivi en direct'}</span></div>
            <p className="mt-7 text-sm font-bold text-muted">{i18n.language.startsWith('ar') ? 'رقم الملف' : 'Référence du dossier'}</p>
            <p className="mt-1 text-xl font-extrabold tracking-wide text-ink">REC-2026-00482</p>
            <div className="my-7 h-px bg-slate-100" />
            <div className="flex gap-4"><span className="mt-1 grid size-10 shrink-0 place-items-center rounded-full bg-emerald-50 text-emerald-700"><CheckCircle2 size={20} /></span><div><p className="font-extrabold text-ink">{i18n.language.startsWith('ar') ? 'تم استلام طلبكم' : 'Votre demande est reçue'}</p><p className="mt-1 text-sm leading-6 text-muted">{i18n.language.startsWith('ar') ? 'سيتم إعلامكم بكل جديد.' : 'Nous vous informerons de chaque avancée.'}</p></div></div>
            <div className="mt-6 flex items-center gap-2 rounded-xl bg-canvas p-3 text-sm font-semibold text-muted"><Clock3 size={17} className="text-brand" />{i18n.language.startsWith('ar') ? 'آخر تحديث منذ لحظات' : 'Mis à jour à l’instant'}</div>
          </Card>
        </div>
      </div>
    </section>
    <section className="container-page py-20 sm:py-24">
      <div className="mx-auto mb-12 max-w-2xl text-center"><p className="text-sm font-extrabold uppercase tracking-[.14em] text-accent">ReclaSense</p><h2 className="mt-3 text-3xl font-extrabold text-ink sm:text-4xl">{t('howTitle')}</h2></div>
      <div className="grid gap-5 md:grid-cols-3">{steps.map(({ icon: Icon, title, text, number }) => <Card key={number} className="relative p-7 transition hover:-translate-y-1 hover:shadow-lg"><span className="absolute end-6 top-5 text-3xl font-extrabold text-slate-100">{number}</span><span className="grid size-12 place-items-center rounded-2xl bg-brand-light text-brand"><Icon size={22} /></span><h3 className="mt-6 text-lg font-extrabold">{t(title)}</h3><p className="mt-2 leading-7 text-muted">{t(text)}</p></Card>)}</div>
    </section>
    <section className="container-page pb-20"><div className="flex flex-col items-start justify-between gap-6 rounded-2xl bg-[#F0EAF2] p-7 sm:flex-row sm:items-center sm:p-10"><div><p className="text-sm font-bold text-accent">{i18n.language.startsWith('ar') ? 'نحن هنا لمساعدتكم' : 'Nous sommes à votre écoute'}</p><h2 className="mt-2 text-2xl font-extrabold">{i18n.language.startsWith('ar') ? 'ابدؤوا طلبكم الآن' : 'Prêt à nous expliquer votre situation ?'}</h2></div><Link to="/depot" className="inline-flex min-h-12 items-center gap-2 rounded-xl bg-accent px-5 font-bold text-white hover:bg-[#641761]">{t('startRequest')}<ArrowUpRight size={18} /></Link></div></section>
  </main>
}
