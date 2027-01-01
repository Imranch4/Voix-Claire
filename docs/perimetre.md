# Périmètre et suite

Ce que le projet couvre, comment lire ses résultats, et ce qui vient ensuite.

## Ce que le projet couvre

- **Les commentaires publiés sur Services Publics+**, de mars 2019 à décembre 2026. Les personnes qui publient un avis ne représentent pas tous les usagers.
- **Une cause probable, proposée avec ses preuves.** Seul le terrain peut la confirmer, et une personne décide.
- **Aucun classement des administrations** : plus d'avis ne veut pas dire moins bon service.

## Comment lire les résultats

| Sujet | À savoir |
|---|---|
| Étiquettes de comparaison | Les 200 étiquettes viennent d'un outil automatique. La cible de F1 ≥ 0,70 reste à vérifier avec une lecture humaine. |
| Volumes par catégorie | Ce sont des estimations : « suivi » est passé de 761 à 1 775 avec un seul réglage différent. « Suivi », « appareil », « ergonomie » et « compte » sont les catégories les moins sûres. |
| Modèle de classement | Il reprend les erreurs de l'IA qui l'a entraîné. Un commentaire n'a qu'une catégorie, même s'il parle de deux problèmes. |
| Masquage | Un prénom rare, un nom en minuscules ou un nom seul peut encore passer. Un cas a été trouvé et une règle ajoutée. Les 200 commentaires n'ont pas été relus en entier : l'absence totale de donnée personnelle n'est donc pas prouvée. Un mot peut aussi être masqué à tort. |
| Alerte | Elle dépend du classement. Les petits services atteignent rarement 10 commentaires par semaine, et un même incident peut déclencher plusieurs alertes. |
| Citations de l'agent | Toutes celles qui sont affichées existent, grâce au tri du programme : aux essais, avant ce tri, 52 sur 61 étaient exactes. Une citation vraie peut être mal choisie. |
| Relecteur de l'agent | Avec Ollama, c'est le même modèle que l'enquêteur. Aucune enquête complète n'a été lancée avec Ollama. |
| Impact à la CAF | Environ 2 commentaires par semaine et trois petits services témoins. Les fausses dates se chevauchent : ce ne sont pas 13 essais indépendants. Ces chiffres ne disent rien de l'utilité du code pour la sécurité. |
| Quota gratuit | 100 appels par jour, ce qui limite le nombre d'enquêtes. |

## La suite

1. Faire relire les 200 étiquettes, avec la page [`etiqueter.py`](../src/etiqueter.py).
2. Calculer l'alerte chaque jour sur 7 jours glissants, pour gagner quelques jours.
3. Comparer l'IA locale (Ollama) sur un PC plus rapide.
