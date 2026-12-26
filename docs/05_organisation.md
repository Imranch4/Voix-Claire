# Étape 5 : l'organisation

## 1. Comment le travail est suivi

Chaque tâche est une **issue** GitHub : une fiche avec un titre, une description et un
état (ouverte ou fermée). Les issues sont rangées dans un tableau **GitHub Projects**
nommé « Voix Claire » (privé pour l'instant), avec trois colonnes : **Todo** (à faire),
**In Progress** (en cours) et **Done** (terminé).

Chaque issue porte l'étiquette de son étape. Sa description cite la fonction du
[cahier des charges](03_cahier_des_charges.md) concernée (F1 à F7) et, quand il y en a
une, la cible à atteindre. On sait donc quand elle est vraiment finie.

## 2. La liste des tâches

**41 tâches**, dont 6 terminées. La liste complète est dans
[outils/taches.py](../outils/taches.py).

| Étape | Issues | Contenu |
|---|---|---|
| 0 à 5 | #5 à #10 | préparation, besoin, faisabilité, cahier des charges, architecture, organisation : **faites** |
| 6. Données | #11 à #16 | PostgreSQL, chargement, masquage, compte en lecture seule, tests |
| 7. Classement | #17 à #23 | tirage et classement des 200, 3 méthodes, comparaison, vecteurs |
| 8. Alerte | #24 à #26 | comptages par semaine, règle, test sur le passé |
| 9. Agent enquêteur | #27 à #32 | outils de lecture, 5 pourquoi, contrôle des preuves, Langfuse, fiche A3, ordres cachés |
| 10. Mesure d'impact | #33 à #35 | changement daté, groupe témoin, effet en fourchette |
| 11. Évaluation et mise en ligne | #36 à #44 | 20 enquêtes notées, 5 cas pièges, coût, Power BI, vidéo, README, passage en public |
| Plus tard | #45 | version 2 : d'autres thèmes que le numérique |

Les numéros commencent à 5, car GitHub numérote ensemble les issues et les pull requests
(les 4 premières étapes ont pris les numéros 1 à 4).

## 3. Les tâches qui demandent une personne

| Tâche | Pourquoi une machine ne peut pas la faire |
|---|---|
| #18 Classer 200 commentaires à la main (**non fait**, voir [étape 7](07_classement.md)) | c'est la référence qui sert à noter les modèles |
| #36 Noter 20 enquêtes | une IA ne doit pas se noter elle-même |
| #44 Rendre le dépôt public | la décision engage son auteur |

## 4. Les habitudes de travail

- **Une branche et une pull request par étape.** Elle est fusionnée quand les tests
  automatiques passent (à partir de l'étape 6).
- **Fermer une tâche** : `Closes #12` dans la description de la pull request ferme la
  tâche n° 12 au moment de la fusion.
- **Une tâche est terminée** quand le code fonctionne et que sa cible est vérifiée. Une
  cible manquée est écrite, puis la tâche est fermée.

## 5. Recréer les tâches (si besoin)

```
python outils\creer_taches_github.py --simulation
python outils\creer_taches_github.py
```

Il faut être connecté avec `gh auth login --scopes project`. Le script ne recrée pas une
tâche qui existe déjà, et un verrou l'empêche de tourner deux fois en même temps.
