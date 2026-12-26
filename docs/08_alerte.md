# Étape 8 : l'alerte

## En bref

**L'alerte détecte les pics la semaine où ils arrivent. Elle ne les prévoit pas.** Les deux
cibles de l'étape 1 sont manquées.

| Cible fixée à l'étape 1 | Résultat sur 2025-2026 | Atteinte ? |
|---|---|---|
| Sonner au moins 14 jours avant le pic (médiane) | 0 jour | **non** |
| Au plus 1 fausse alerte sur 3 (33,3 %) | 22 sur 63 (34,9 %) | **non, de peu** |

## 1. Les comptages

La table `analyses.volume_semaine` compte les commentaires par service, irritant et semaine,
à la **date de publication**. 141 commentaires sans service ne sont pas comptés.

L'alerte suit 5 irritants : connexion, FranceConnect, site indisponible, rendez-vous et
démarche bloquée. Ce sont ceux que le modèle reconnaît le mieux (F1 d'au moins 0,60 à
[l'étape 7](07_classement.md), sur une référence automatique).

## 2. La règle

> Une alerte sonne quand un service reçoit, en une semaine, **au moins 10 commentaires** sur
> un irritant et **au moins 2 fois sa moyenne** des 8 semaines précédentes.

Ensuite, silence de 8 semaines pour ce service et cet irritant.

Si la moitié des avis au moins vient d'un bouton d'avis arrivé depuis moins de 8 semaines,
l'alerte porte la mention « nouveau bouton » : la hausse vient peut-être de la collecte, pas
d'un problème. C'est le cas de 8 alertes sur 117.

## 3. Le test sur le passé

30 règles ont été essayées sur 2023-2024. On a gardé celle qui respecte « 1 fausse sur 3 »
et annonce le plus de pics. Elle a ensuite été notée sur 2025-2026, jamais regardés avant.

| | 2023-2024 (choix) | 2025-2026 (test) |
|---|---|---|
| Pics | 38 | 41 |
| Vus la semaine même | 36 | 39 |
| Annoncés avant | 2 | 2 |
| Manqués | 0 | 0 |
| Alertes jugées | 51 | 63 |
| Fausses alertes | 13 (25,5 %) | 22 (34,9 %) |

Trois précisions pour bien lire ce tableau :

- **« 0 manqué » n'est pas un exploit** : la règle (10 commentaires, 2 fois la moyenne)
  ressemble beaucoup à la définition du pic (10 commentaires, 3 fois la médiane).
- **Une alerte la semaine du pic n'est pas comptée comme fausse.** L'étape 3 disait « un pic
  dans les 8 semaines qui suivent ». Lue au sens strict, cette phrase rendrait fausses 61
  alertes sur 63.
- **Contre le hasard** : autant d'alertes placées au hasard dans les mêmes séries seraient
  fausses à 79,7 %, contre 34,9 % ici. Mais 8,9 % tomberaient avant un pic, contre 3,2 %
  ici : la règle ne sait donc pas anticiper.

## 4. Pourquoi on ne peut pas prévoir

La plupart des pics sont des **pannes soudaines**. Exemple : l'Insee passe de 3 à 34
commentaires « connexion » en une semaine, en janvier 2024. Rien ne l'annonçait.

Une règle plus sensible (4 commentaires, 1,5 fois la moyenne) annonce 24 pics sur 41, avec
7 jours d'avance médiane. Mais **85,8 % de ses alertes sont fausses**. Personne ne suivrait
un outil qui se trompe 6 fois sur 7.

On garde donc la règle stricte. Son utilité : dire chaque lundi, parmi 660 séries, les
quelques-unes à regarder.

## 5. Les limites

- L'alerte dépend du classement de l'étape 7 : ses erreurs se retrouvent ici.
- Les petits services n'atteignent presque jamais 10 commentaires par semaine.
- Un même incident peut déclencher plusieurs alertes (un service, trois irritants).
- Piste pour la suite : calculer chaque jour sur 7 jours glissants, pour gagner quelques jours.

## Refaire le calcul

```
python src/alerte.py            # tables et notes
python src/alerte.py --regler   # les 30 essais
```

Tous les chiffres : [08_alerte.json](resultats/08_alerte.json).
