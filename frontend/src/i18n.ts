import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'

const storedLanguage = localStorage.getItem('reclasense.language')
const language = storedLanguage === 'ar' ? 'ar' : 'fr'

const resources = {
  fr: { translation: {
    brand: 'ReclaSense', tagline: 'Vos réclamations, en toute clarté',
    home: 'Accueil', deposit: 'Déposer une réclamation', track: 'Suivre ma réclamation',
    login: 'Connexion', logout: 'Déconnexion', dashboard: 'Tableau de bord', close: 'Fermer',
    claims: 'Réclamations', agents: 'Agents', claimDetail: 'Réclamation', welcome: 'Bonjour',
    heroEyebrow: 'Un service à votre écoute', heroTitle: 'Votre voix compte. Nous sommes là pour vous.',
    heroText: 'Déposez votre réclamation en quelques instants, puis suivez chaque étape avec simplicité et transparence.',
    startRequest: 'Déposer une réclamation', trackRequest: 'Suivre une réclamation',
    howTitle: 'Un parcours simple, du début à la résolution',
    stepOne: 'Expliquez-nous votre situation', stepTwo: 'Notre équipe prend le relais', stepThree: 'Suivez votre dossier',
    stepOneText: 'Décrivez votre besoin en français ou en arabe.', stepTwoText: 'Un agent examine votre demande avec attention.', stepThreeText: 'Consultez le statut à tout moment avec votre référence.',
    loginTitle: 'Ravi de vous revoir', loginSubtitle: 'Connectez-vous à votre espace de travail.',
    email: 'Adresse e-mail', password: 'Mot de passe', signIn: 'Se connecter',
    loginError: 'Identifiants invalides. Vérifiez votre e-mail et votre mot de passe.',
    requiredPage: 'Cet espace est prêt à accueillir cette fonctionnalité.',
    roleAgent: 'Agent', roleResponsable: 'Responsable', roleClient: 'Client', mainNavigation: 'Navigation principale',
    language: 'Langue', teamSpace: 'Espace équipe', authorizedOnly: 'Accès réservé aux agents autorisés',
    changeLanguage: 'Changer de langue', notFound: 'Page introuvable', goHome: 'Retour à l’accueil',
  } },
  ar: { translation: {
    brand: 'ReclaSense', tagline: 'شكاياتكم، بكل وضوح',
    home: 'الرئيسية', deposit: 'إيداع شكاية', track: 'تتبع شكاية',
    login: 'تسجيل الدخول', logout: 'تسجيل الخروج', dashboard: 'لوحة القيادة', close: 'إغلاق',
    claims: 'الشكايات', agents: 'الأعوان', claimDetail: 'شكاية', welcome: 'مرحباً',
    heroEyebrow: 'خدمة تنصت إليكم', heroTitle: 'صوتكم مهم. نحن هنا لمساعدتكم.',
    heroText: 'أودعوا شكايتكم في لحظات وتابعوا كل مرحلة بكل سهولة وشفافية.',
    startRequest: 'إيداع شكاية', trackRequest: 'تتبع شكاية',
    howTitle: 'مسار بسيط من البداية إلى الحل',
    stepOne: 'اشرحوا لنا وضعيتكم', stepTwo: 'فريقنا يتكفل بطلبكم', stepThree: 'تابعوا ملفكم',
    stepOneText: 'صفوا طلبكم بالفرنسية أو العربية.', stepTwoText: 'يدرس أحد الأعوان طلبكم بعناية.', stepThreeText: 'اطلعوا على الحالة في أي وقت باستعمال رقم التتبع.',
    loginTitle: 'سعداء بعودتكم', loginSubtitle: 'سجلوا الدخول إلى فضاء العمل.',
    email: 'البريد الإلكتروني', password: 'كلمة المرور', signIn: 'دخول',
    loginError: 'بيانات الدخول غير صحيحة. تحققوا من البريد الإلكتروني وكلمة المرور.',
    requiredPage: 'هذه المساحة جاهزة لاستقبال هذه الخاصية.',
    roleAgent: 'عون', roleResponsable: 'مسؤول', roleClient: 'زبون', mainNavigation: 'التنقل الرئيسي',
    language: 'اللغة', teamSpace: 'فضاء الفريق', authorizedOnly: 'الولوج مخصص للأعوان المرخص لهم',
    changeLanguage: 'تغيير اللغة', notFound: 'الصفحة غير موجودة', goHome: 'العودة إلى الرئيسية',
  } },
}

export function applyLanguage(next: 'fr' | 'ar') {
  localStorage.setItem('reclasense.language', next)
  document.documentElement.lang = next
  document.documentElement.dir = next === 'ar' ? 'rtl' : 'ltr'
}

void i18n.use(initReactI18next).init({
  resources, lng: language, fallbackLng: 'fr', interpolation: { escapeValue: false },
})
applyLanguage(language)

export default i18n
