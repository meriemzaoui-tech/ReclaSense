# Guide d'annotation des catégories ReclaSense

## Catégories

- C1 - Paiement et facturation
  - facture, paiement, débit, remboursement, TVA, devis, carte bancaire, erreur de montant
- C2 - Livraison et suivi
  - retard, colis perdu, adresse incorrecte, livraison, transporteur, suivi de commande
- C3 - Produit et conformité
  - produit défectueux, non conforme, qualité, sécurité, emballage, mauvais article, défaut de fabrication
- C4 - Retour et remboursement
  - retour, échange, remboursement refusé, délai de retour, remboursement partiel
- C5 - Service client
  - réponse lente, manque d'assistance, réclamation sur le contact, traitement, attitude commerciale
- C6 - Autre / non classable
  - requête non pertinente, catégorie inconnue, message trop vague, demande hors périmètre

## Règles d'annotation

1. Une réclamation doit être classée dans la catégorie dominante du problème.
2. Si plusieurs catégories sont mentionnées, utiliser celle qui correspond au cœur du sujet.
3. La catégorie C6 est utilisée seulement si la réclamation ne correspond pas clairement à C1 à C5.
4. Les annotations doivent être cohérentes entre les dossiers, pour éviter les biais de qualité.
5. Les messages très vagues doivent être revus par un agent avant validation.

## Bonnes pratiques

- Conserver le texte original en l'état.
- Ne pas utiliser la catégorie validee par l'agent pour la prédiction IA.
- La prédiction IA et la validation humaine restent séparées.
