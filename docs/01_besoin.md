# Étape 1 : le besoin

## 1. L'utilisatrice

**La responsable de l'expérience utilisateur d'un service informatique.** Personnage
inventé : *Sofia reçoit chaque mois des milliers de commentaires libres sur les outils
numériques. Elle doit dire à sa direction ce qui gêne le plus, pourquoi, et quoi faire.*
Elle connaît le Lean et Power BI, mais elle n'est pas développeuse.

## 2. Le problème

1. **Lire tous les commentaires est impossible.** On lit un échantillon, ou on regarde
   une note moyenne. La note dit que ça va mal, pas pourquoi.
2. **On voit les problèmes trop tard**, quand ils sont déjà le premier sujet de plainte.
3. **La cause est souvent une opinion.** En réunion, chacun a son explication, sans preuve.
4. **On ne sait pas si l'action a marché.** Si les plaintes baissent, c'est peut-être
   grâce à l'action, ou parce qu'elles baissaient partout.

## 3. Les décisions à prendre

| Décision | Quand | Ce que Voix Claire apporte |
|---|---|---|
| Quel irritant étudier en premier ? | chaque semaine | une alerte sur ceux qui montent anormalement |
| Quelle cause vérifier sur le terrain, et quelle action proposer ? | à chaque alerte | une enquête « 5 pourquoi » avec ses preuves et un brouillon de fiche A3 |
| Faut-il garder, corriger ou arrêter l'action ? | après l'action | une comparaison avant/après avec un groupe témoin |

## 4. Les objectifs chiffrés

Ces cibles sont fixées **avant de voir les données**, pour ne pas les ajuster après coup.
Ce sont nos choix : elles ne viennent d'aucune norme. Une cible manquée sera écrite
dans le README.

| Brique | Cible | Vérification |
|---|---|---|
| Masquage | **0** nom, e-mail, téléphone ou numéro de dossier d'usager visible dans les 200 commentaires relus | relecture complète (étape 7) |
| Classement | F1 moyen **≥ 0,70**, et meilleur que les mots-clés | 200 commentaires étiquetés après lecture (étape 7) |
| Alerte | sonne **au moins 14 jours avant le pic** (médiane), avec **au plus 1 fausse alerte sur 3** | test sur le passé (étape 8) |
| Preuves de l'agent | **100 %** des citations existent mot pour mot et **100 %** des chiffres sont retrouvés en SQL | contrôle automatique (étape 9) |
| Qualité des enquêtes | **au moins 80 %** des preuves jugées justes | 20 enquêtes notées une par une (étape 11) |
| Arrêt sans preuve | **5 sur 5** : l'agent s'arrête et dit ce qui manque | 5 cas pièges sans preuve (étape 11) |
| Mesure d'impact | un effet donné **en fourchette**, avec groupe témoin | étape 10 |
| Power BI | **15 sur 15** chiffres identiques au SQL | étape 11 |
| Démo | de l'alerte à la fiche A3 remplie **en 90 secondes** | vidéo (étape 11) |

> **Mise à jour (étape 7) :** les 200 commentaires n'ont finalement **pas** été classés ni relus
> par une personne. La référence est automatique : voir [07_classement.md](07_classement.md).
>
> **Mise à jour (étape 8) :** les deux cibles de l'alerte sont manquées : voir [08_alerte.md](08_alerte.md).

**F1** : une note de 0 à 1 qui combine la *précision* (quand l'outil annonce un irritant,
a-t-il raison ?) et le *rappel* (trouve-t-il tous les commentaires concernés ?).

Aucune cible du type « 20 % de plaintes en moins » : l'outil mesure un effet, il ne peut
pas le promettre.

## 5. Ce que l'outil ne dit pas

- **Il ne parle pas de tous les usagers.** On écrit « X % des commentaires publiés »,
  jamais « X % des usagers ».
- **Il ne prouve pas une cause.** Il propose une cause probable ; seul le terrain
  (Gemba) la confirme.
- **Il ne décide pas.** La fiche A3 est un brouillon, validé par une personne.
- **Il ne parle pas de salariés.** Les données viennent d'usagers de services publics,
  utilisées comme équivalent public d'une enquête IT.

## 6. Les risques déjà connus

- **200 commentaires pour 8 à 12 irritants, c'est peu** : environ 20 par irritant, moins
  pour les plus rares. La note par irritant sera donc donnée avec sa marge d'incertitude.
- **Une hausse peut venir de la collecte** : plus d'avis publiés au total, ou une
  nouvelle structure qui rejoint le programme. L'alerte devra suivre la part des
  commentaires, pas seulement leur nombre.
- **On peut ne trouver aucun vrai changement daté et public** pour mesurer un impact.
  Dans ce cas, on le dira et on montrera seulement la méthode.
