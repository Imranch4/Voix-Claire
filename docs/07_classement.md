# Étape 7 : classer les commentaires

Chaque commentaire reçoit une catégorie : un des 10 irritants, « autre numérique » ou
« hors numérique ».

## À lire d'abord : la référence est automatique

Il était prévu qu'une personne classe 200 commentaires à la main. **Cela n'a pas été fait** :
les 200 étiquettes viennent d'un remplissage automatique, sans lecture humaine.

- Les notes ci-dessous mesurent un **accord entre méthodes automatiques**, pas une exactitude.
- La cible de l'étape 1 (F1 ≥ 0,70) est donc **non vérifiée**, même quand un chiffre la dépasse.
- Pour la vérifier, il faudrait une vraie relecture. La page locale
  [`etiqueter.py`](../src/etiqueter.py) est prête pour cela.

## Les trois méthodes

| Méthode | Principe | Classe tout ? |
|---|---|---|
| Mots-clés | des listes de mots écrites à la main | oui |
| Modèle classique | apprend les mots et groupes de lettres (TF-IDF + régression logistique) | oui, en 2 à 3 minutes |
| IA générative | `gpt-oss-120b` chez Groq, offre gratuite, textes masqués | non : environ 85 jours avec 100 appels par jour |

Les mots-clés et la consigne de l'IA ont été écrits **avant** les étiquettes. Le modèle
classique apprend sur **730 autres commentaires étiquetés par l'IA générative** ; aucun ne
fait partie des 200.

## Résultats sur les 200 commentaires

| Méthode | F1 moyen (intervalle à 95 %) | Même catégorie | Kappa |
|---|---|---|---|
| Mots-clés | 0,45 (0,37 à 0,53) | 52,5 % | 0,44 |
| Modèle classique | 0,50 (0,42 à 0,56) | 67,0 % | 0,61 |
| IA générative | 0,75 (0,66 à 0,81) | 75,5 % | 0,72 |

**Kappa** : l'accord, une fois retiré ce que le hasard donnerait (0 = hasard, 1 = parfait).

F1 par irritant (« pièces jointes » n'a que 3 exemples : trop rare pour être jugé) :

| Irritant | Exemples | Mots-clés | Modèle classique | IA générative |
|---|---|---|---|---|
| Connexion | 27 | 0,65 | 0,82 | 0,90 |
| FranceConnect | 22 | 0,74 | 0,80 | 0,93 |
| Site indisponible | 16 | 0,50 | 0,74 | 0,80 |
| Rendez-vous | 8 | 0,52 | 0,71 | 0,94 |
| Démarche bloquée | 40 | 0,50 | 0,63 | 0,69 |
| Compte | 10 | 0,67 | 0,50 | 0,59 |
| Ergonomie | 15 | 0,24 | 0,32 | 0,67 |
| Suivi | 9 | 0,00 | 0,00 | 0,44 |
| Appareil | 7 | 0,25 | 0,00 | 0,77 |

## Le choix

L'IA générative est la plus proche de la référence, mais son quota gratuit l'empêche de
classer 84 972 commentaires. **Elle sert de professeur, et le modèle classique classe tout.**

Ses réglages ont été choisis par validation croisée sur les 730 commentaires, sans regarder
les 200. Ajouter les vecteurs de sens faisait passer le F1 de 0,535 à 0,557 : un gain trop
petit pour ajouter plusieurs heures de calcul. Tous les essais :
[07_reglages.json](resultats/07_reglages.json).

## Les 84 972 commentaires classés

| Catégorie | Commentaires | Part des commentaires |
|---|---|---|
| Hors numérique | 33 521 | 39,4 % |
| Démarche bloquée | 17 767 | 20,9 % |
| Ergonomie | 7 456 | 8,8 % |
| FranceConnect | 5 960 | 7,0 % |
| Connexion | 4 726 | 5,6 % |
| Rendez-vous | 4 697 | 5,5 % |
| Site indisponible | 4 541 | 5,3 % |
| Pièces jointes | 1 911 | 2,2 % |
| Suivi | 1 775 | 2,1 % |
| Compte | 1 629 | 1,9 % |
| Autre numérique | 644 | 0,8 % |
| Appareil | 345 | 0,4 % |

« Autre numérique » pèse 1,3 % des commentaires numériques, sous le seuil de 10 % fixé à
l'étape 3 : la liste des irritants est gardée.

## Les limites

- **Ces volumes sont des estimations.** Changer un seul réglage du modèle les fait bouger,
  surtout pour les petites catégories (« suivi » est passé de 761 à 1 775).
- **« Suivi », « appareil » et « ergonomie » sont mal reconnus.** L'alerte de l'étape 8 ne
  doit pas s'appuyer dessus. « Compte » est fragile aussi.
- Le modèle copie les erreurs de l'IA qui l'a entraîné.
- Un commentaire n'a qu'une catégorie, même s'il parle de deux problèmes.
- L'IA locale (Ollama) n'a pas été comparée : trop lente sur ce PC.

## Refaire le calcul

```
python src/comparer_methodes.py   # les notes
python src/classer_tout.py        # toute la base, dans analyses.classement
python src/regler_modele.py       # les réglages (demande les vecteurs)
```
