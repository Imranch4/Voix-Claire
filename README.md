# Voix Claire : l'agent enquêteur de la satisfaction

> 🚧 Projet en construction.

**But :** passer de milliers de commentaires à une cause probable, une action, puis une preuve que l'action a marché ou non.

Trois briques prévues :

1. **Agent enquêteur** : un agent IA mène les « 5 pourquoi ». À chaque « pourquoi », il doit apporter une preuve (une requête SQL ou des commentaires cités). Sans preuve, il s'arrête et dit ce qui manque.
2. **Alerte sur les irritants naissants** : un problème qui monte vite est signalé avant de devenir le premier sujet de plainte.
3. **Mesure d'impact** : comparer avant et après une action, mais aussi avec des services semblables qui n'ont pas changé.

L'agent propose une cause **probable**. Seul le terrain (Gemba) peut la confirmer.

## Données

« Liste des expériences partagées par les usagers », du programme Services Publics+, sur data.gouv.fr. La licence, les colonnes et les dates seront décrites ici après leur vérification (étape 2).

Deux limites à garder en tête :

- Ce sont des **usagers de services publics**, pas des salariés qui jugent leur informatique. Ces données servent d'équivalent public d'une enquête de satisfaction IT.
- Les personnes qui publient un avis **ne représentent pas tous les usagers**. Les résultats se lisent donc « X % des commentaires publiés », jamais « X % des usagers ».

## Documentation

- [Étape 1 : le besoin](docs/01_besoin.md)

## Lien avec Flux Clair

Voix Claire est le deuxième volet de [Flux Clair](https://github.com/Imranch4/Flux-Clair) : Flux Clair mesure le processus, Voix Claire mesure le ressenti. Seule la méthode est commune : les données ne viennent ni des mêmes services ni des mêmes personnes.

## Avertissement

Projet personnel d'apprentissage, réalisé pour un portfolio. Il n'a **aucun lien officiel** avec Framatome ni avec Services Publics+. Les noms de marques appartiennent à leurs propriétaires.
