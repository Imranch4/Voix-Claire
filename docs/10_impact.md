# Étape 10 : la mesure d'impact

**Question :** quand un service change quelque chose, les commentaires négatifs changent-ils aussi,
ou auraient-ils changé de toute façon ?

## 1. Le changement choisi

La CAF a ajouté un **code de vérification** à la connexion (double authentification) le
**10 décembre 2024**. Le [communiqué officiel](https://www.caf.fr/professionnels/presse/publications/l-acces-l-espace-mon-compte-sur-caffr-desormais-securise-avec-une-double-authentification)
porte cette date et dit « à partir d'aujourd'hui ».

Le but de la CAF est la **sécurité**, pas de réduire les plaintes. Je mesure donc un effet de bord :
le code a-t-il fait publier plus de commentaires négatifs sur la connexion ?

| Cas étudié | Décision |
|---|---|
| CAF, 10 décembre 2024 | **cas principal** : date sûre, changement national |
| [impots.gouv.fr, 25 juin 2025](https://www.service-public.gouv.fr/particuliers/actualites/A18387) | **vérification** : même changement, mais juste après la saison des déclarations |
| [Assurance retraite](https://www.lassuranceretraite.fr/portail-info/sites/pub/hors-menu/actualites-nationales/actif/2024/securite-espace-personnel.html) | écartée : la page donne une date de mise à jour, pas de lancement |

## 2. La règle, écrite avant le calcul

Elle a été commitée **avant** de calculer l'effet : l'historique Git le montre.

- **Mesure :** nombre de commentaires négatifs « connexion », à la date où ils sont **écrits**.
- **Périodes :** 26 semaines avant, 26 semaines après.
- **Effet :** (après / avant) du service, divisé par (après / avant) des témoins. 1 = aucun effet.
- **Témoins :** au moins 15 commentaires « connexion » dans l'année d'avant, et une évolution proche de
  celle du service (écart de 2 fois au plus). Seules les données **d'avant** sont regardées. Un service
  dont la connexion a changé aussi est exclu.
- **Fourchette :** la plus large des deux entre le hasard des semaines (95 %) et l'erreur vue à de
  fausses dates.
- **Verdict :** « effet visible » seulement si toute la fourchette est du même côté de 1.

**Vérification sur données simulées**, sans aucun changement réel : la règle voit un faux effet dans
4 à 12 % des essais. Avec le hasard des semaines seul, ce serait 7 à 23 %
([détail](resultats/10_verification.json)).
