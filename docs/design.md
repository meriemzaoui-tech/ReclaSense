# Charte graphique RéclaSense

Style : moderne, sobre, professionnel (tableau de bord SaaS). Beaucoup d'espace,
coins arrondis (rounded-xl), ombres légères, cartes blanches sur fond gris très clair.

Couleurs
- Primaire : vert-bleu foncé #124F5E (boutons, liens, barre latérale)
- Accent : violet #7B1E7A (détails, éléments importants)
- Fond : #F6F8FA ; texte : #1F2937 ; texte secondaire : #6B7280
- Statuts (badges) : Nouveau = bleu ; À vérifier = ambre ; En cours = violet ;
  Résolu = vert ; Clôturé = gris
- Catégories C1 à C6 : une couleur douce différente par catégorie (puces arrondies)
- Catégorie proposée par l'IA : badge orange en pointillé ; catégorie validée par
  l'agent : badge vert plein (comme dans les diagrammes UML)

Typographie : police Cairo (français et arabe), titres en gras, corps 16 px.
Icônes : lucide-react. Graphiques : recharts. Style : Tailwind CSS.

Composants : boutons (primaire, secondaire, danger), cartes, badges, champs avec
libellé et message d'erreur, tableaux avec lignes survolables, modales, toasts de
confirmation, squelettes de chargement, états vides illustrés (icône + phrase),
pagination.

Mise en page
- Pages publiques : en-tête simple (logo, langue FR/AR), section d'accueil avec
  deux grands boutons « Déposer une réclamation » et « Suivre ma réclamation ».
- Espace personnel : barre latérale à gauche (droite en arabe) avec icônes,
  en-tête avec nom, rôle, bascule FR/AR et déconnexion.
- Page de connexion : carte centrée sur un fond dégradé vert-bleu.

Exigences : responsive (mobile, tablette, bureau), arabe en RTL complet (utiliser les
classes logiques ms-/me-/ps-/pe-/text-start), messages d'erreur clairs en français
et en arabe, focus visible, contrastes lisibles.